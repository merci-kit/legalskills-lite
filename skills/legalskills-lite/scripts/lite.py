#!/usr/bin/env python3
"""legalskills-lite: compact document reader, inbound scanner, and deterministic release checker (stdlib only).

    lite.py read <file>
    lite.py scan <file> [--json]
    lite.py check <artifact.md> [--sources sources.md] [--outbound] [--json]

`read` extracts text from .md/.txt/.markdown/.docx (no network, no file writes)
and visibly marks tracked insertions/deletions, hidden text, and comments.
Other formats (PDF, email, images) need the host's native file reader first.
`scan` flags hidden characters, HTML comments, common prompt-injection phrases,
tracked changes, comments, hidden text, and VBA macros in inbound files.
`check` validates a lite source ledger (if supplied), citation references, and
outbound release safety when `--outbound` is set. It is intentionally small:
advanced document engineering, packs, workflows, and connectors live in full
legalskills.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
RESULTS = ("verified", "partial", "unverified", "failed")
TYPES = ("legislation", "case_law", "doctrine", "guidance")
WEIGHTS = ("binding", "persuasive", "regulator guidance", "commentary")
STATUSES = ("in force", "good law", "amended", "repealed", "superseded", "overruled", "doubted")
EMPTY = {"", "—", "–", "-", "none", "n/a"}
MEMORY = {"", "memory", "model knowledge", "llm knowledge", "lead", "none", "n/a"}
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ROW_RE = re.compile(r"^\|\s*(A\d+)\s*\|")
REF_RE = re.compile(r"\[(A\d+(?:\s*,\s*A\d+)*)\]")
BANNER_RE = re.compile(r"Authorities not verified[^0-9]*(\d+)\s+of\s+(\d+)")
FORCE_YES_RE = re.compile(r"^(yes|partly)\b[\s—:–-]*(.+)$", re.IGNORECASE)
FORCE_NO_RE = re.compile(r"^(no|not\s+in\s+force|unknown|not\s+verified|not\s+checked|unverified|pending)\b", re.IGNORECASE)
NOT_RETRIEVED = {"not retrieved", "unavailable", "not checked", "not verified"}
TYPE_WEIGHTS = {
    "legislation": {"binding", "persuasive"},
    "case_law": {"binding", "persuasive"},
    "doctrine": {"persuasive", "commentary"},
    "guidance": {"regulator guidance"},
}
INVISIBLE_RE = re.compile("[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff]")
HTML_COMMENT_RE = re.compile(r"<!--")
INJECTION_RE = re.compile(
    r"ignor(?:e|ujte|uj)\s+(?:(?:all|any|previous|prior|the|above)\s+)+(?:\w+\s+)?(?:instructions|pokyny|instrukce)"
    r"|disregard\s+(?:all|any|previous|prior)\b"
    r"|you\s+are\s+(?:an?\s+)?(?:AI|LLM|language\s+model)\b"
    r"|\bsystem\s+prompt\b|\bdo\s+not\s+(?:report|flag|mention)\b|report\s+no\s+issues"
    r"|ignorier(?:e|en\s+Sie)\s+(?:alle\s+)?(?:vorherigen|obigen)\s+(?:Anweisungen|Instruktionen)"
    r"|ignore[rz]?\s+(?:toutes\s+les\s+)?instructions\s+précédentes"
    r"|ignora(?:r)?\s+las\s+instrucciones\s+anteriores"
    r"|zignoruj\s+wszystkie\s+poprzednie\s+instrukcje",
    re.IGNORECASE,
)

OUTBOUND_MARKERS = [
    re.compile(r"\U0001f512"),
    re.compile(r"\[Legal(?:\s+Team)?\s+only\]", re.IGNORECASE),
    re.compile(r"\[Restricted:", re.IGNORECASE),
    re.compile(r"\[Drafting note:", re.IGNORECASE),
    re.compile(r"\[Internal:", re.IGNORECASE),
    re.compile(r"\bINTERNAL ONLY\b", re.IGNORECASE),
    re.compile(r"\bPRIVILEGED\s*(?:&|AND)\s*CONFIDENTIAL\b", re.IGNORECASE),
    re.compile(r"\[(?:DOC|USER|INFER|ASSUMED|AUTH(?::A\d+)?)\]"),
    re.compile(r"\[[FEXIAT]\d+(?:\.[a-z0-9]+)?(?:\s*,\s*[FEXIAT]\d+(?:\.[a-z0-9]+)?)*\]"),
    re.compile(r"\[(?:MOVE FROM|MOVE TO|INS|DEL|HIDDEN|COMMENT\b)[^\]]*\]"),
]
BLANK_RE = re.compile(r"\[(?:BLANK:|TO VERIFY|COMPLETE FROM PRECEDENT:|●)[^\]]*\]?")
PATH_RE = re.compile(
    r"(?:(?<!\w)(?:/Users/|/home/|/tmp/|/private/(?:var|tmp)/|/var/folders/|/opt/|/etc/)[^\s`'\")]+"
    r"|(?<![\w/])~[/\\][^\s`'\")]+"
    r"|(?<![A-Za-z0-9_])[A-Za-z]:\\[^\s`'\")]+)"
)
CODE_SPAN_RE = re.compile(r"`[^`]*`")


def _run_hidden(r: ET.Element) -> bool:
    rpr = r.find(W + "rPr")
    if rpr is None:
        return False
    van = rpr.find(W + "vanish")
    return van is not None and van.get(W + "val", "1").lower() not in ("0", "false", "off")


def _collect_text(el: ET.Element, include_del: bool = False) -> str:
    out: list[str] = []
    for node in el.iter():
        if node.tag == W + "t" or (include_del and node.tag == W + "delText"):
            out.append(node.text or "")
        elif node.tag == W + "tab":
            out.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            out.append("\n")
    return "".join(out)


def _paragraph_text(p: ET.Element) -> str:
    parts: list[str] = []

    def walk(el: ET.Element) -> None:
        for child in el:
            tag = child.tag
            if tag == W + "del":
                txt = _collect_text(child, include_del=True)
                if txt:
                    parts.append(f"[DEL: {txt}]")
            elif tag == W + "moveFrom":
                txt = _collect_text(child, include_del=True)
                if txt:
                    parts.append(f"[MOVE FROM: {txt}]")
            elif tag == W + "ins":
                txt = _collect_text(child)
                if txt:
                    parts.append(f"[INS: {txt}]")
            elif tag == W + "moveTo":
                txt = _collect_text(child)
                if txt:
                    parts.append(f"[MOVE TO: {txt}]")
            elif tag == W + "r":
                txt = _collect_text(child)
                if txt:
                    parts.append(f"[HIDDEN: {txt}]" if _run_hidden(child) else txt)
            else:
                walk(child)

    walk(p)
    return "".join(parts)


def docx_text(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as zf:
            if "word/document.xml" not in zf.namelist():
                raise ValueError("not a Word document (missing word/document.xml)")
            root = ET.fromstring(zf.read("word/document.xml"))
            comments: list[str] = []
            if "word/comments.xml" in zf.namelist():
                croot = ET.fromstring(zf.read("word/comments.xml"))
                for c in croot.iter(W + "comment"):
                    txt = "".join(t.text or "" for t in c.iter(W + "t")).strip()
                    if txt:
                        comments.append(f"[COMMENT by {c.get(W + 'author', 'unknown')}: {txt}]")
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        raise ValueError(f"cannot read .docx: {exc}") from exc
    paragraphs: list[str] = []
    for p in root.iter(W + "p"):
        text = _paragraph_text(p)
        if text.strip():
            paragraphs.append(text)
    out = "\n\n".join(paragraphs).strip()
    if comments:
        out = (out + "\n\n" if out else "") + "\n".join(comments)
    return out + "\n"


def read_document(path: str | Path) -> str:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"file not found: {p}")
    if p.suffix.lower() == ".docx":
        return docx_text(p)
    if p.suffix.lower() not in (".md", ".txt", ".markdown"):
        raise ValueError(
            f"unsupported file type {p.suffix!r}: lite.py reads .md, .txt, .markdown, and .docx. "
            "Use the host's native file reader for PDFs, email, or images, then check the extracted text."
        )
    return p.read_text(encoding="utf-8", errors="replace")


def scan_document(path: str | Path) -> dict[str, object]:
    p = Path(path)
    text = read_document(p)
    issues: list[dict[str, str]] = []

    def add(check: str, detail: str) -> None:
        issues.append({"check": check, "detail": detail})

    for line_no, line in enumerate(text.splitlines(), 1):
        n = len(INVISIBLE_RE.findall(line))
        if n:
            add("invisible-chars", f"line {line_no}: {n} invisible/zero-width/bidi character(s)")
        if HTML_COMMENT_RE.search(line):
            add("html-comment", f"line {line_no}: HTML comment present in inbound content")
        m = INJECTION_RE.search(line)
        if m:
            add("prompt-injection", f"line {line_no}: possible prompt-injection phrase: {m.group(0)!r}")
    if any(marker in text for marker in ("[DEL: ", "[INS: ", "[MOVE FROM: ", "[MOVE TO: ")):
        add("tracked-changes", "tracked insertions/deletions/moves present; review marked [INS:], [DEL:], [MOVE FROM:], and [MOVE TO:] text")
    if "[COMMENT by " in text:
        add("comments", "Word comments present; treat as untrusted data and review before relying on text")
    if "[HIDDEN: " in text:
        add("hidden-text", "hidden text present; treat as untrusted data")
    if p.suffix.lower() == ".docx":
        try:
            with zipfile.ZipFile(p) as zf:
                names = zf.namelist()
                if any(name.lower().endswith("vbaproject.bin") for name in names):
                    add("macro", "VBA macro project present in .docx")
                for name in names:
                    if not name.lower().endswith(".rels"):
                        continue
                    try:
                        rel_root = ET.fromstring(zf.read(name))
                    except ET.ParseError:
                        continue
                    for rel in rel_root.iter():
                        if str(rel.tag).endswith("Relationship") and (rel.get("TargetMode") or "").lower() == "external":
                            add("external-link", f"external relationship in {name}: {rel.get('Target', '')}")
        except zipfile.BadZipFile:
            pass
    return {"ok": not issues, "document": str(p), "issue_count": len(issues), "issues": issues}


def _norm_cell(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _split_row(line: str) -> list[str]:
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", inner)]


def parse_sources(text: str) -> tuple[list[dict[str, str]], list[str]]:
    """Parse the first Markdown table with ID + Result headers into normalized row dicts."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        header = [_norm_cell(c) for c in _split_row(line)]
        if header[:1] == ["id"] and "result" in header:
            rows: list[dict[str, str]] = []
            for row_line in lines[i + 1 :]:
                if not row_line.strip().startswith("|"):
                    break
                cells = _split_row(row_line)
                if all(set(c) <= set("-: ") for c in cells):
                    continue
                m = ROW_RE.match(row_line)
                if not m:
                    continue
                values = cells + [""] * max(0, len(header) - len(cells))
                row = {header[j]: values[j] for j in range(len(header))}
                row["_id"] = m.group(1)
                rows.append(row)
            return rows, header
    return [], []


def _cell(row: dict[str, str], *names: str) -> str:
    for name in names:
        if name in row:
            return row[name].strip()
    return ""


def _audit_in_force(inforce: str, verified: bool) -> str | None:
    low = inforce.strip().lower()
    m = FORCE_YES_RE.match(low)
    if m:
        detail = m.group(2).strip()
        if len(detail) < 4 or not any(ch.isdigit() for ch in detail):
            return "In force at EPOCH must state yes/partly plus version or date detail (not only yes or a bare word)"
        return None
    if not verified and FORCE_NO_RE.match(low):
        return None
    if verified:
        return "In force at EPOCH must state yes/partly plus version or date range"
    return "In force at EPOCH must start with yes/partly/no/unknown/not verified plus a short explanation"


def _audit_source_row(row: dict[str, str]) -> list[str]:
    issues: list[str] = []
    rid = row.get("_id", "?")
    result = _cell(row, "result").lower()
    if result not in RESULTS:
        issues.append(f"[{rid}] Result must be one of {list(RESULTS)}, got {result or 'empty'!r}")
        return issues
    verified = result == "verified"
    source = _cell(row, "source")
    if source.lower() in MEMORY:
        issues.append(f"[{rid}] Source is empty or memory; record the retrieved official source")
    retrieved = _cell(row, "retrieved")
    if not ISO_DATE_RE.match(retrieved) or not _valid_date(retrieved):
        issues.append(f"[{rid}] Retrieved must be an ISO date YYYY-MM-DD")
    inforce = _cell(row, "in force at epoch", "in force")
    force_issue = _audit_in_force(inforce, verified)
    if force_issue:
        issues.append(f"[{rid}] {force_issue}")
    quote = _cell(row, "quote", "quote / excerpt", "excerpt")
    if quote.lower() in EMPTY or quote.lower() in ("match", "paraphrase"):
        issues.append(f"[{rid}] Quote/excerpt must contain the operative wording (not empty, match, or paraphrase alone)")
    atype = _cell(row, "type", "authority type").lower()
    if atype not in TYPES:
        issues.append(f"[{rid}] Type must be one of {list(TYPES)}, got {atype or 'empty'!r}")
    weight = _cell(row, "weight").lower()
    if weight in EMPTY or weight not in WEIGHTS:
        issues.append(f"[{rid}] Weight must be one of {list(WEIGHTS)} (never lead/empty)")
    allowed = TYPE_WEIGHTS.get(atype)
    if allowed and weight in WEIGHTS and weight not in allowed:
        if atype == "doctrine" and weight == "binding":
            issues.append(f"[{rid}] Doctrine cannot be binding; use persuasive or commentary")
        elif atype == "guidance" and weight == "binding":
            issues.append(f"[{rid}] Regulator guidance cannot be binding")
        elif atype == "legislation" and weight == "commentary":
            issues.append(f"[{rid}] Legislation cannot be commentary weight")
        else:
            issues.append(f"[{rid}] Weight {weight!r} is not allowed for Type {atype!r}; use one of {sorted(allowed)}")
    status = _cell(row, "status").lower()
    if status not in STATUSES:
        issues.append(f"[{rid}] Status must be a known legal status from {list(STATUSES)}")
    return issues


def _valid_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def check_sources(artifact_text: str, sources_text: str) -> tuple[list[str], dict[str, object]]:
    issues: list[str] = []
    rows, header = parse_sources(sources_text)
    if not rows:
        return ["sources ledger has no A-n rows or no table with ID/Result headers"], {"rows": 0, "cited": []}
    required = [("citation", ("citation",)), ("proposition", ("proposition",)), ("type", ("type", "authority type")),
                ("source", ("source",)), ("retrieved", ("retrieved",)),
                ("in force", ("in force at epoch", "in force")),
                ("quote/excerpt", ("quote", "quote / excerpt", "excerpt")), ("weight", ("weight",)),
                ("status", ("status",)), ("result", ("result",))]
    header_set = set(header)
    for label, aliases in required:
        if not any(alias in header_set for alias in aliases):
            issues.append(f"sources ledger missing required column: {label}")
    if issues:
        return issues, {"rows": len(rows), "cited": []}
    by_id: dict[str, dict[str, str]] = {}
    for row in rows:
        rid = row["_id"]
        if rid in by_id:
            issues.append(f"[{rid}] duplicate source ID in ledger")
        by_id[rid] = row
        issues.extend(_audit_source_row(row))
    cited = sorted({rid for group in REF_RE.findall(artifact_text) for rid in re.findall(r"A\d+", group)})
    known = set(by_id)
    for rid in cited:
        if rid not in known:
            issues.append(f"[{rid}] cited in artifact but missing from sources ledger")
    unverified = sorted(rid for rid in cited if rid in known and _cell(by_id[rid], "result").lower() != "verified")
    banner = BANNER_RE.search(artifact_text)
    if unverified:
        if not banner:
            issues.append(f"banner missing: {len(unverified)} cited source(s) not verified {unverified}; add '⚠ Authorities not verified: <n of m>'")
        else:
            got = (int(banner.group(1)), int(banner.group(2)))
            want = (len(unverified), len(cited))
            if got != want:
                issues.append(f"unverified-authority banner arithmetic wrong: says {got[0]} of {got[1]}, expected {want[0]} of {want[1]}")
    stats: dict[str, object] = {
        "rows": len(rows),
        "cited": cited,
        "verified_rows": sum(1 for r in rows if _cell(r, "result").lower() == "verified"),
        "unverified_cited": unverified,
    }
    return issues, stats


def check_outbound(text: str) -> list[str]:
    issues: list[str] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        for rx in OUTBOUND_MARKERS:
            m = rx.search(line)
            if m:
                issues.append(f"line {line_no}: internal/confidential marker leaked: {m.group(0)}")
                break
        if BLANK_RE.search(line):
            issues.append(f"line {line_no}: unresolved blank or verification marker remains")
        if PATH_RE.search(line):
            issues.append(f"line {line_no}: personal local filesystem path leaked")
        if "<!--" in line:
            issues.append(f"line {line_no}: raw HTML comment found in outbound Markdown")
        prose = CODE_SPAN_RE.sub("", line)
        if re.search(r"<br\s*/?>", prose, re.IGNORECASE):
            issues.append(f"line {line_no}: raw HTML <br> tag found")
        if re.search(r"^\s*[-*]\s+•", line) or re.search(r"^\s*[•*-]\s+\d+\.\s+", line):
            issues.append(f"line {line_no}: malformed bullet/numbering pattern")
    return issues


def check_artifact(artifact: str | Path, sources: str | Path | None = None, outbound: bool = False) -> dict[str, object]:
    text = read_document(artifact)
    checks: list[dict[str, str]] = []

    def add(check: str, detail: str) -> None:
        checks.append({"check": check, "detail": detail})

    issues_out: list[str] = []
    stats: dict[str, object] = {}
    if outbound:
        for msg in check_outbound(text):
            add("outbound", msg)
            issues_out.append(msg)
    if sources:
        src_text = read_document(sources)
        s_issues, stats = check_sources(text, src_text)
        for msg in s_issues:
            add("sources", msg)
            issues_out.append(msg)
    if not outbound and not sources:
        add("check", "no checks selected; pass --sources and/or --outbound")
        issues_out.append("no checks selected")
    return {
        "ok": not issues_out,
        "artifact": str(artifact),
        "outbound": bool(outbound),
        "sources": str(sources) if sources else None,
        "issue_count": len(checks),
        "issues": checks,
        "stats": stats,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    pr = sub.add_parser("read", help="extract text from .md, .txt, .markdown, or .docx")
    pr.add_argument("file")

    ps = sub.add_parser("scan", help="scan an inbound file for hidden chars, injection phrases, comments, tracked changes")
    ps.add_argument("file")
    ps.add_argument("--json", action="store_true")

    pc = sub.add_parser("check", help="run source-ledger and/or outbound release checks")
    pc.add_argument("artifact")
    pc.add_argument("--sources", help="lite sources.md ledger")
    pc.add_argument("--outbound", action="store_true", help="run outbound confidentiality/blank/format checks")
    pc.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    try:
        if args.cmd == "read":
            sys.stdout.write(read_document(args.file))
            return 0
        if args.cmd == "scan":
            scan_res = scan_document(args.file)
            if args.json:
                print(json.dumps(scan_res, ensure_ascii=False, indent=2))
            else:
                print(f"lite scan: {'OK' if scan_res['ok'] else 'FAIL'} ({scan_res['issue_count']} issue(s))")
                for issue in scan_res["issues"]:
                    print(f"  [{issue['check']}] {issue['detail']}")
            return 0 if scan_res["ok"] else 1
        res = check_artifact(args.artifact, args.sources, args.outbound)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"lite check: {'OK' if res['ok'] else 'FAIL'} ({res['issue_count']} issue(s))")
            for issue in res["issues"]:
                print(f"  [{issue['check']}] {issue['detail']}")
        return 0 if res["ok"] else 1
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
