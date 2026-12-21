#!/usr/bin/env python3
"""legalskills-lite: compact document reader, inbound scanner, and deterministic source/release checker (stdlib only).

    lite.py read <file>
    lite.py scan <file> [--json]
    lite.py check <artifact.md> [--sources sources.md] [--outbound] [--json]
    lite.py verify <artifact.md> --sources <sources.md> [--json]

`read` extracts text from .md/.txt/.markdown/.docx (no network, no file writes)
and visibly marks tracked insertions/deletions/moves, hidden text, and comments.
Other formats (PDF, email, images) need the host's native file reader first.
`scan` flags hidden characters, HTML comments, common prompt-injection phrases,
tracked changes, comments, hidden text, VBA macros, and external relationships.
`check` validates a lite source ledger + search-log table (if supplied), citation
references, and outbound release safety when `--outbound` is set; it makes zero
network requests.
`verify` runs the source-ledger audit and performs read-only HTTP(S) GET requests
for each verified source URL and search-log source URL, checking that the source
exists, is relevant to the citation/pinpoint/proposition, and contains the quoted
excerpt verbatim (or with punctuation-only differences).
It is intentionally small: advanced document engineering, packs, workflows, and
connectors live in full legalskills.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib import parse as urlparse
from urllib import request as urllib_request
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
RESULTS = ("verified", "partial", "unverified", "failed")
TYPES = ("legislation", "case_law", "doctrine", "guidance")
WEIGHTS = ("binding", "persuasive", "regulator guidance", "commentary")
STATUSES = ("in force", "good law", "current", "amended", "repealed", "superseded", "overruled", "doubted", "withdrawn")
STATUSES_BY_TYPE = {
    "legislation": {"in force", "amended", "repealed", "superseded", "doubted"},
    "case_law": {"good law", "overruled", "superseded", "doubted"},
    "doctrine": {"current", "superseded", "doubted"},
    "guidance": {"current", "amended", "withdrawn", "superseded", "doubted"},
}
CURRENT_STATUS_BY_TYPE = {
    "legislation": "in force",
    "case_law": "good law",
    "doctrine": "current",
    "guidance": "current",
}
TYPE_WEIGHTS = {
    "legislation": {"binding", "persuasive"},
    "case_law": {"binding", "persuasive"},
    "doctrine": {"persuasive", "commentary"},
    "guidance": {"regulator guidance"},
}
EMPTY = {"", "—", "–", "-", "none", "n/a"}
NA_VALUES = {"—", "–", "-", "none", "n/a", "not applicable"}
PLACEHOLDER = EMPTY | {"unknown", "tbd", "todo", "?", "n.a.", "na"}
MEMORY = {"", "memory", "model knowledge", "llm knowledge", "lead", "none", "n/a"}
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ROW_RE = re.compile(r"^\|\s*(A\d+)\s*\|")
SEARCH_ROW_RE = re.compile(r"^\|\s*(N\d+)\s*\|")
REF_RE = re.compile(r"\[(A\d+(?:\s*,\s*A\d+)*)\]")
SEARCH_REF_RE = re.compile(r"\bN\d+\b")
BANNER_RE = re.compile(r"Authorities not verified[^0-9]*(\d+)\s+of\s+(\d+)")
EPOCH_RE = re.compile(r"\bEPOCH\s*[=:]\s*(\d{4}-\d{2}-\d{2})\b", re.IGNORECASE)
FORCE_YES_RE = re.compile(r"^(yes|partly)\b[\s—:–-]*(.+)$", re.IGNORECASE)
FORCE_NO_RE = re.compile(r"^(no|not\s+in\s+force|unknown|not\s+verified|not\s+checked|unverified|pending)\b", re.IGNORECASE)
YEAR_RE = re.compile(r"\b(1[89]\d{2}|20\d{2}|21\d{2})\b")
URL_RE = re.compile(r"^https?://", re.IGNORECASE)
QUOTED_SEG_RE = re.compile(r'"([^"]+)"|“([^”]+)”')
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
NOTICE = (
    "legalskills-lite — a skill by Lukáš Michna\n"
    "GitHub: https://github.com/merci-kit/legalskills-lite\n"
    "License: Apache 2.0 — provided \"as-is\", with no guarantee or warranty of any kind.\n"
    "Interested in the full version? Contact the author: https://legalskills.cz\n"
)
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "under", "into", "shall", "will", "must",
    "may", "not", "are", "was", "were", "has", "have", "its", "their", "any", "all", "such",
    "than", "then", "there", "which", "who", "whom", "whose", "can", "could", "should", "would",
    "about", "above", "below", "between", "within", "without", "also", "more", "most", "some",
    "only", "other", "same", "each", "both", "either", "neither", "not", "but", "however",
    "article", "section", "paragraph", "page", "para", "regulation", "directive", "case", "law",
    "act", "court", "rule", "clause", "point", "part", "chapter", "annex", "schedule", "legal",
}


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


class _HTMLTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in ("script", "style", "noscript"):
            self._skip += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in ("script", "style", "noscript") and self._skip:
            self._skip -= 1

    def handle_data(self, data: str) -> None:
        if not self._skip and data.strip():
            self.parts.append(data)


def html_to_text(markup: str) -> str:
    parser = _HTMLTextParser()
    parser.feed(markup)
    return re.sub(r"\s+", " ", " ".join(parser.parts)).strip()


def fetch_url(url: str, timeout: float = 10.0, max_bytes: int = 2_000_000) -> str:
    parsed = urlparse.urlparse(url)
    if parsed.scheme.lower() not in ("http", "https"):
        raise ValueError(f"unsupported URL scheme {parsed.scheme!r}; only http/https can be fetched")
    req = urllib_request.Request(url, headers={"User-Agent": "legalskills-lite/1.2 source-verifier"})
    with urllib_request.urlopen(req, timeout=timeout) as resp:
        status = getattr(resp, "status", 200)
        if status >= 400:
            raise ValueError(f"HTTP {status}")
        ctype = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if ctype == "application/pdf" or parsed.path.lower().endswith(".pdf"):
            raise ValueError("PDF source cannot be text-verified with Python stdlib; use an HTML/text official source or host extraction")
        charset = resp.headers.get_content_charset() or "utf-8"
        raw = resp.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("response too large")
    text = raw.decode(charset, errors="replace")
    if ctype in ("text/html", "application/xhtml+xml") or "<html" in text[:2000].lower():
        return html_to_text(text)
    return text


def normalize_text(text: str) -> str:
    t = text.lower()
    for old, new in (("“", '"'), ("”", '"'), ("‘", "'"), ("’", "'"), ("–", "-"), ("—", "-"), ("\u00a0", " ")):
        t = t.replace(old, new)
    return re.sub(r"\s+", " ", t).strip()


def _words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", normalize_text(text), re.UNICODE)


def significant_tokens(text: str, min_len: int = 4) -> list[str]:
    return [t for t in _words(text) if len(t) >= min_len and t not in STOPWORDS and not t.isdigit()]


def citation_tokens(text: str) -> list[str]:
    toks = [t for t in _words(text) if len(t) >= 3 and t not in STOPWORDS and t not in {"article", "section", "paragraph", "page", "para", "regulation", "directive", "case", "law", "act", "court"}]
    return toks or [t for t in _words(text) if len(t) >= 2 and t not in STOPWORDS]


def quote_matches(quote: str, fetched_norm: str, fetched_alnum: str) -> bool:
    candidates: list[str] = []
    for m in QUOTED_SEG_RE.finditer(quote):
        candidates.append(m.group(1) or m.group(2))
    if not candidates:
        candidates = [quote]
    checks = 0
    for cand in candidates:
        for part in re.split(r"…|\.\.\.", cand):
            norm = normalize_text(part.strip().strip("\"'“”"))
            if not norm:
                continue
            checks += 1
            if norm in fetched_norm:
                continue
            words = " ".join(_words(norm))
            if words and f" {words} " in f" {fetched_alnum} ":
                continue
            return False
    return checks > 0


def verify_fetched_row(row: dict[str, str], fetched: str) -> list[str]:
    rid = row.get("_id", "?")
    issues: list[str] = []
    fetched_norm = normalize_text(fetched)
    fetched_alnum = " ".join(_words(fetched_norm))
    quote = _cell(row, "quote", "quote / excerpt", "excerpt")
    if not quote_matches(quote, fetched_norm, fetched_alnum):
        issues.append(f"[{rid}] quoted excerpt not found in fetched source (quotation/content mismatch)")
    ref_text = " ".join(
        x for x in (
            _cell(row, "citation"), _cell(row, "pinpoint", "pin point"),
            _cell(row, "court"), _cell(row, "jurisdiction"),
        )
        if x and x.lower() not in EMPTY
    )
    ref_toks = citation_tokens(ref_text)
    if ref_toks and not any(t in fetched_norm for t in ref_toks):
        issues.append(f"[{rid}] citation/pinpoint/court/jurisdiction not found in fetched source (relevance not established)")
    prop = _cell(row, "proposition")
    prop_toks = significant_tokens(prop, 4)
    if prop_toks and not any(t in fetched_norm for t in prop_toks):
        issues.append(f"[{rid}] proposition shares no significant terms with fetched source (relevance not established)")
    return issues


def verify_fetched_search_log(log: dict[str, str], fetched: str) -> list[str]:
    nid = log.get("_id", "?")
    fetched_norm = normalize_text(fetched)
    text = " ".join(x for x in (_cell(log, "terms"), _cell(log, "scope"), _cell(log, "result")) if x)
    toks = significant_tokens(text, 4)
    if toks and not any(t in fetched_norm for t in toks):
        return [f"[{nid}] search terms/scope not found in fetched search source (relevance not established)"]
    return []


def _cell(row: dict[str, str], *names: str) -> str:
    for name in names:
        if name in row:
            return row[name].strip()
    return ""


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
    """Parse the first source Markdown table with ID + Result headers into normalized row dicts."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        header = [_norm_cell(c) for c in _split_row(line)]
        if header[:1] == ["id"] and "result" in header and "scope" not in header and "terms" not in header:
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


def parse_search_logs(text: str) -> tuple[list[dict[str, str]], list[str]]:
    """Parse the search-log Markdown table (ID + Scope/Terms headers) into normalized row dicts."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        header = [_norm_cell(c) for c in _split_row(line)]
        if header[:1] == ["id"] and ("scope" in header or "terms" in header):
            rows: list[dict[str, str]] = []
            for row_line in lines[i + 1 :]:
                if not row_line.strip().startswith("|"):
                    break
                cells = _split_row(row_line)
                if all(set(c) <= set("-: ") for c in cells):
                    continue
                m = SEARCH_ROW_RE.match(row_line)
                if not m:
                    continue
                values = cells + [""] * max(0, len(header) - len(cells))
                row = {header[j]: values[j] for j in range(len(header))}
                row["_id"] = m.group(1)
                rows.append(row)
            return rows, header
    return [], []


def _valid_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def _parse_date(value: str) -> date | None:
    if not ISO_DATE_RE.match(value) or not _valid_date(value):
        return None
    return date.fromisoformat(value)


def _extract_epoch(artifact_text: str) -> date | None:
    m = EPOCH_RE.search(artifact_text)
    if not m:
        return None
    return _parse_date(m.group(1))


def _audit_in_force(inforce: str, verified: bool, epoch_date: date | None) -> str | None:
    low = inforce.strip().lower()
    m = FORCE_YES_RE.match(low)
    if m:
        detail = m.group(2).strip()
        if len(detail) < 4 or not YEAR_RE.search(detail):
            return "In force at EPOCH must state yes/partly plus version or date detail containing a four-digit year/date"
        if epoch_date:
            for iso in re.findall(r"\b\d{4}-\d{2}-\d{2}\b", detail):
                d = _parse_date(iso)
                if d and d > epoch_date:
                    return f"In force at EPOCH detail date {iso} is after EPOCH {epoch_date.isoformat()}"
            years = [int(y) for y in YEAR_RE.findall(detail)]
            if years and max(years) > epoch_date.year:
                return f"In force at EPOCH detail year {max(years)} is after EPOCH {epoch_date.isoformat()}"
        return None
    if not verified and FORCE_NO_RE.match(low):
        return None
    if verified:
        return "In force at EPOCH must state yes/partly plus version or date range"
    return "In force at EPOCH must start with yes/partly/no/unknown/not verified plus a short explanation"


def _is_na(value: str) -> bool:
    return value.strip().lower() in NA_VALUES


def _audit_source_row(row: dict[str, str], epoch_date: date | None, today: date) -> tuple[list[str], list[str]]:
    issues: list[str] = []
    warnings: list[str] = []
    rid = row.get("_id", "?")
    result = _cell(row, "result").lower()
    if result not in RESULTS:
        issues.append(f"[{rid}] Result must be one of {list(RESULTS)}, got {result or 'empty'!r}")
        return issues, warnings
    verified = result == "verified"
    for label, aliases in (("Citation", ("citation",)), ("Proposition", ("proposition",))):
        val = _cell(row, *aliases)
        if not val or val.lower() in EMPTY:
            issues.append(f"[{rid}] {label} is required")
    jurisdiction = _cell(row, "jurisdiction")
    if not jurisdiction or jurisdiction.lower() in EMPTY or (verified and jurisdiction.lower() in PLACEHOLDER):
        issues.append(f"[{rid}] Jurisdiction is required and must name the source's legal order")
    pinpoint = _cell(row, "pinpoint", "pin point")
    if not pinpoint or pinpoint.lower() in EMPTY or (verified and pinpoint.lower() in PLACEHOLDER):
        issues.append(f"[{rid}] Pinpoint is required and must identify the article/section/paragraph/page")
    source = _cell(row, "source")
    if source.lower() in MEMORY:
        issues.append(f"[{rid}] Source is empty or memory; record the retrieved official source")
    elif verified and not URL_RE.match(source):
        issues.append(f"[{rid}] Source must be an http(s) URL so it can be fetched and verified")
    retrieved = _cell(row, "retrieved")
    retrieved_date = _parse_date(retrieved)
    if retrieved_date is None:
        issues.append(f"[{rid}] Retrieved must be an ISO date YYYY-MM-DD")
    elif retrieved_date > today:
        issues.append(f"[{rid}] Retrieved date {retrieved} is after today ({today.isoformat()})")
    inforce = _cell(row, "in force at epoch", "in force")
    force_issue = _audit_in_force(inforce, verified, epoch_date)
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
    else:
        allowed_statuses = STATUSES_BY_TYPE.get(atype)
        if allowed_statuses and status not in allowed_statuses:
            issues.append(f"[{rid}] Status {status!r} is not valid for Type {atype!r}; use one of {sorted(allowed_statuses)}")
        elif atype in CURRENT_STATUS_BY_TYPE and status != CURRENT_STATUS_BY_TYPE[atype]:
            warnings.append(
                f"[{rid}] Status {status!r} is not current law for {atype} at EPOCH "
                f"(expected {CURRENT_STATUS_BY_TYPE[atype]!r}); do not rely on it as current authority without explicit warning/qualification"
            )
    court = _cell(row, "court")
    role = _cell(row, "ratio / obiter", "ratio/obiter", "role")
    treatment = _cell(row, "subsequent treatment", "treatment")
    citator = _cell(row, "citator status", "citator")
    if atype == "case_law":
        if not court or court.lower() in PLACEHOLDER:
            issues.append(f"[{rid}] Court is required for case_law")
        if role.lower() not in ("ratio", "obiter"):
            issues.append(f"[{rid}] Ratio / Obiter must be 'ratio' or 'obiter' for case_law")
        if not treatment or treatment.lower() in PLACEHOLDER:
            issues.append(f"[{rid}] Subsequent Treatment is required for case_law")
        elif not SEARCH_REF_RE.search(treatment):
            issues.append(f"[{rid}] Subsequent Treatment for case_law must reference a verified search log ID (e.g. N1)")
        cit_low = citator.lower()
        if cit_low not in ("checked clear", "negative treatment", "no public citator"):
            issues.append(f"[{rid}] Citator Status must be checked clear, negative treatment, or no public citator for case_law")
        if cit_low == "checked clear" and status in STATUSES and status != "good law":
            issues.append(f"[{rid}] Citator Status 'checked clear' is inconsistent with Status {status!r} for case_law")
        if cit_low == "negative treatment" and status in STATUSES and status not in ("overruled", "doubted", "superseded"):
            issues.append(f"[{rid}] Citator Status 'negative treatment' is inconsistent with Status {status!r} for case_law")
        if status == "overruled" and "overrul" not in treatment.lower():
            issues.append(f"[{rid}] Status 'overruled' requires Subsequent Treatment to describe the overruling treatment")
    elif atype in TYPES:
        for label, val in (("Court", court), ("Subsequent Treatment", treatment), ("Citator Status", citator)):
            if not _is_na(val):
                issues.append(f"[{rid}] {label} must be n/a for Type {atype}")
        if not _is_na(role):
            issues.append(f"[{rid}] Ratio / Obiter must be n/a for Type {atype}")
    return issues, warnings


def _audit_search_log(log: dict[str, str], today: date) -> list[str]:
    issues: list[str] = []
    nid = log.get("_id", "?")
    jurisdiction = _cell(log, "jurisdiction")
    if not jurisdiction or jurisdiction.lower() in PLACEHOLDER:
        issues.append(f"[{nid}] Jurisdiction is required for search log")
    for label, aliases in (("Scope", ("scope",)), ("Terms", ("terms",)), ("Period", ("period",)), ("Result", ("result",))):
        val = _cell(log, *aliases)
        if not val or val.lower() in EMPTY:
            issues.append(f"[{nid}] {label} is required for search log")
    search_date = _cell(log, "date", "search date")
    sd = _parse_date(search_date)
    if sd is None:
        issues.append(f"[{nid}] Date must be an ISO date YYYY-MM-DD")
    elif sd > today:
        issues.append(f"[{nid}] Date {search_date} is after today ({today.isoformat()})")
    retrieved_date = _parse_date(_cell(log, "retrieved"))
    if retrieved_date is None:
        issues.append(f"[{nid}] Retrieved must be an ISO date YYYY-MM-DD")
    elif retrieved_date > today:
        issues.append(f"[{nid}] Retrieved date is after today ({today.isoformat()})")
    source = _cell(log, "source")
    if source.lower() in MEMORY or not URL_RE.match(source):
        issues.append(f"[{nid}] Search log Source must be an http(s) URL so it can be fetched and verified")
    verified = _cell(log, "verified").lower()
    if verified != "verified":
        issues.append(f"[{nid}] Search log must be Verified = verified (got {verified or 'empty'!r})")
    return issues


def check_sources(artifact_text: str, sources_text: str, today: date | None = None) -> tuple[list[str], dict[str, object]]:
    today = today or date.today()
    issues: list[str] = []
    warnings: list[str] = []
    epoch_date = _extract_epoch(artifact_text)
    if epoch_date is None:
        issues.append("artifact must declare EPOCH = YYYY-MM-DD for in-force and retrieval consistency checks")
    rows, header = parse_sources(sources_text)
    if not rows:
        return ["sources ledger has no A-n rows or no table with ID/Result headers"], {"rows": 0, "cited": []}
    required = [
        ("jurisdiction", ("jurisdiction",)), ("citation", ("citation",)), ("proposition", ("proposition",)),
        ("type", ("type", "authority type")), ("pinpoint", ("pinpoint", "pin point")),
        ("source", ("source",)), ("retrieved", ("retrieved",)),
        ("in force", ("in force at epoch", "in force")),
        ("quote/excerpt", ("quote", "quote / excerpt", "excerpt")), ("weight", ("weight",)),
        ("status", ("status",)), ("court", ("court",)),
        ("ratio / obiter", ("ratio / obiter", "ratio/obiter", "role")),
        ("subsequent treatment", ("subsequent treatment", "treatment")),
        ("citator status", ("citator status", "citator")), ("result", ("result",)),
    ]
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
        row_issues, row_warnings = _audit_source_row(row, epoch_date, today)
        issues.extend(row_issues)
        warnings.extend(row_warnings)
    logs, log_header = parse_search_logs(sources_text)
    log_by_id: dict[str, dict[str, str]] = {}
    if not log_header:
        issues.append("sources ledger missing search-log table (ID | Jurisdiction | Scope | Terms | Period | Date | Result | Source | Retrieved | Verified)")
    else:
        required_log = [
            ("jurisdiction", ("jurisdiction",)), ("scope", ("scope",)), ("terms", ("terms",)),
            ("period", ("period",)), ("date", ("date", "search date")), ("result", ("result",)),
            ("source", ("source",)), ("retrieved", ("retrieved",)), ("verified", ("verified",)),
        ]
        lheader = set(log_header)
        for label, aliases in required_log:
            if not any(alias in lheader for alias in aliases):
                issues.append(f"search-log table missing required column: {label}")
        if not any(any(alias in lheader for alias in aliases) for _, aliases in required_log):
            logs = []
        else:
            if not logs:
                issues.append("search-log table has no N-n rows")
            for log in logs:
                nid = log["_id"]
                if nid in log_by_id:
                    issues.append(f"[{nid}] duplicate search-log ID")
                log_by_id[nid] = log
                issues.extend(_audit_search_log(log, today))
    for row in rows:
        rid = row["_id"]
        atype = _cell(row, "type", "authority type").lower()
        treatment = _cell(row, "subsequent treatment", "treatment")
        inforce = _cell(row, "in force at epoch", "in force")
        refs = sorted(set(SEARCH_REF_RE.findall(treatment + " " + inforce)))
        if atype == "case_law" and not refs:
            issues.append(f"[{rid}] case_law Subsequent Treatment must reference a verified search log ID (e.g. N1)")
        for nid in refs:
            if nid not in log_by_id:
                issues.append(f"[{rid}] references missing search log {nid}")
            elif not _jurisdictions_match(_cell(row, "jurisdiction"), _cell(log_by_id[nid], "jurisdiction")):
                issues.append(
                    f"[{rid}] referenced search log {nid} jurisdiction "
                    f"{_cell(log_by_id[nid], 'jurisdiction')!r} does not match source jurisdiction "
                    f"{_cell(row, 'jurisdiction')!r}"
                )
    cited = sorted({rid for group in REF_RE.findall(artifact_text) for rid in re.findall(r"A\d+", group)})
    known = set(by_id)
    for rid in cited:
        if rid not in known:
            issues.append(f"[{rid}] cited in artifact but missing from sources ledger")
    if rows and not cited:
        issues.append("artifact cites no [A<n>] source IDs though the sources ledger has rows; cite sources or remove unreferenced ledger rows")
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
    for w in warnings:
        issues.append(f"WARNING: {w}")
    stats: dict[str, object] = {
        "rows": len(rows),
        "search_logs": len(logs),
        "cited": cited,
        "verified_rows": sum(1 for r in rows if _cell(r, "result").lower() == "verified"),
        "unverified_cited": unverified,
        "warnings": warnings,
    }
    return issues, stats


def _jurisdictions_match(a: str, b: str) -> bool:
    ta = set(re.findall(r"[a-z0-9]+", normalize_text(a)))
    tb = set(re.findall(r"[a-z0-9]+", normalize_text(b)))
    return bool(ta and tb and (ta & tb))


def verify_sources(artifact_text: str, sources_text: str, fetcher=None, today: date | None = None) -> dict[str, object]:
    today = today or date.today()
    issues, stats = check_sources(artifact_text, sources_text, today=today)
    fetch = fetcher or fetch_url
    rows, _ = parse_sources(sources_text)
    logs, log_header = parse_search_logs(sources_text)
    fetched: list[str] = []

    def add_issue(msg: str) -> None:
        if msg.startswith("WARNING: ") or (stats.get("warnings") and msg in stats["warnings"]):
            issues.append(msg if msg.startswith("WARNING: ") else f"WARNING: {msg}")
        else:
            issues.append(msg)

    for row in rows:
        if _cell(row, "result").lower() != "verified":
            continue
        rid = row["_id"]
        source = _cell(row, "source")
        if not URL_RE.match(source):
            continue
        try:
            text = fetch(source)
        except Exception as exc:
            add_issue(f"[{rid}] source fetch failed: {exc}")
            continue
        fetched.append(rid)
        for msg in verify_fetched_row(row, text):
            add_issue(msg)
    if log_header:
        for log in logs:
            nid = log["_id"]
            source = _cell(log, "source")
            if not URL_RE.match(source):
                continue
            try:
                text = fetch(source)
            except Exception as exc:
                add_issue(f"[{nid}] search log source fetch failed: {exc}")
                continue
            fetched.append(nid)
            for msg in verify_fetched_search_log(log, text):
                add_issue(msg)
    stats["fetched"] = fetched
    checks = []
    for msg in issues:
        if msg.startswith("WARNING: "):
            checks.append({"check": "warning", "detail": msg})
        else:
            checks.append({"check": "sources", "detail": msg})
    return {
        "ok": not issues,
        "artifact": None,
        "sources": None,
        "issue_count": len(checks),
        "issues": checks,
        "stats": stats,
    }


def verify_artifact(artifact: str | Path, sources: str | Path, fetcher=None, today: date | None = None) -> dict[str, object]:
    artifact_text = read_document(artifact)
    sources_text = read_document(sources)
    res = verify_sources(artifact_text, sources_text, fetcher=fetcher, today=today)
    res["artifact"] = str(artifact)
    res["sources"] = str(sources)
    return res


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


def check_artifact(artifact: str | Path, sources: str | Path | None = None, outbound: bool = False, today: date | None = None) -> dict[str, object]:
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
        s_issues, stats = check_sources(text, src_text, today=today)
        for msg in s_issues:
            add("warning" if msg.startswith("WARNING: ") else "sources", msg)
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


def print_notice(stream=sys.stderr) -> None:
    print(NOTICE.rstrip(), file=stream)


def main(argv: list[str] | None = None) -> int:
    print_notice()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    pr = sub.add_parser("read", help="extract text from .md, .txt, .markdown, or .docx")
    pr.add_argument("file")

    ps = sub.add_parser("scan", help="scan an inbound file for hidden chars, injection phrases, comments, tracked changes")
    ps.add_argument("file")
    ps.add_argument("--json", action="store_true")

    pc = sub.add_parser("check", help="run offline source-ledger and/or outbound release checks (no network)")
    pc.add_argument("artifact")
    pc.add_argument("--sources", help="lite sources.md ledger")
    pc.add_argument("--outbound", action="store_true", help="run outbound confidentiality/blank/format checks")
    pc.add_argument("--json", action="store_true")

    pv = sub.add_parser("verify", help="audit sources ledger and fetch/verify each verified source and search-log URL")
    pv.add_argument("artifact")
    pv.add_argument("--sources", required=True, help="lite sources.md ledger")
    pv.add_argument("--json", action="store_true")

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
        if args.cmd == "verify":
            res = verify_artifact(args.artifact, args.sources)
            if args.json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
            else:
                print(f"lite verify: {'OK' if res['ok'] else 'FAIL'} ({res['issue_count']} issue(s))")
                for issue in res["issues"]:
                    print(f"  [{issue['check']}] {issue['detail']}")
            return 0 if res["ok"] else 1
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
