#!/usr/bin/env python3
"""Build and verify legalskills-lite upload archives (stdlib only).

    python3 tools/build_skill_zip.py [--root .] [--out dist]

Builds:
  dist/legalskills-lite.zip         standalone skill ZIP (single top-level folder)
  dist/legalskills-lite-plugin.zip  optional Claude plugin ZIP (when .claude-plugin/plugin.json exists)

Validates frontmatter, file references, archive shape, exclusions, and runs the
extracted lite.py self-check. No network access, no third-party packages.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SKILL_NAME = "legalskills-lite"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REF_RE = re.compile(r"(?:scripts|references|assets)/[A-Za-z0-9_./-]+")
EXCLUDED_PARTS = {".DS_Store", "Thumbs.db", "desktop.ini", "__pycache__", ".git"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}
MAX_FILES = 200
MAX_UNCOMPRESSED = 30 * 1024 * 1024
FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def should_skip(path: Path) -> bool:
    return any(part in EXCLUDED_PARTS or part.startswith(".") for part in path.parts) or path.suffix.lower() in EXCLUDED_SUFFIXES


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md missing YAML frontmatter")
    fm = text.split("---", 2)[1]
    out: dict[str, str] = {}
    for line in fm.splitlines():
        if not line.strip() or line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                value = value[1:-1]
        elif len(value) >= 2 and value[0] == value[-1] == "'":
            value = value[1:-1]
        out[key.strip()] = value
    return out


def validate_skill_dir(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"missing {skill_md}"]
    text = skill_md.read_text(encoding="utf-8")
    try:
        fm = parse_frontmatter(text)
    except ValueError as exc:
        return [str(exc)]
    name = fm.get("name", "")
    desc = fm.get("description", "")
    compat = fm.get("compatibility", "")
    if name != SKILL_NAME:
        errors.append(f"frontmatter name must be {SKILL_NAME!r}, got {name!r}")
    if not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"invalid skill name: {name!r}")
    if not desc or len(desc) > 1024:
        errors.append("description must be 1-1024 characters")
    if "use when" not in desc.lower() or "do not use" not in desc.lower():
        errors.append("description must include 'Use when' and 'Do NOT use' triggers")
    if compat and len(compat) > 500:
        errors.append(f"compatibility must be <=500 characters, got {len(compat)}")
    if len(text.splitlines()) > 500:
        errors.append("SKILL.md exceeds 500 lines")
    for ref in sorted(set(REF_RE.findall(text))):
        if not (skill_dir / ref).exists():
            errors.append(f"SKILL.md references missing path: {ref}")
    if not (skill_dir / "scripts" / "lite.py").is_file():
        errors.append("missing scripts/lite.py inside skill folder")
    return errors


def write_deterministic(zf: zipfile.ZipFile, src: Path, arcname: str) -> None:
    info = zipfile.ZipInfo(arcname, date_time=FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (0o100644 & 0xFFFF) << 16
    zf.writestr(info, src.read_bytes())


def add_tree(zf: zipfile.ZipFile, src: Path, arc_prefix: str) -> None:
    for f in sorted(src.rglob("*")):
        if f.is_file():
            rel = f.relative_to(src)
            if should_skip(rel):
                continue
            write_deterministic(zf, f, f"{arc_prefix}/{rel.as_posix()}")


def add_single(zf: zipfile.ZipFile, src: Path, arcname: str) -> None:
    if src.is_file():
        write_deterministic(zf, src, arcname)


def build_standalone(root: Path, out_dir: Path) -> Path:
    skill_dir = root / "skills" / SKILL_NAME
    errors = validate_skill_dir(skill_dir)
    if errors:
        raise ValueError("; ".join(errors))
    dest = out_dir / f"{SKILL_NAME}.zip"
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        add_tree(zf, skill_dir, SKILL_NAME)
        add_single(zf, root / "LICENSE", f"{SKILL_NAME}/LICENSE")
        add_single(zf, root / "NOTICE", f"{SKILL_NAME}/NOTICE")
    return dest


def build_plugin(root: Path, out_dir: Path) -> Path | None:
    manifest = root / ".claude-plugin" / "plugin.json"
    if not manifest.is_file():
        return None
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("name") != SKILL_NAME:
        raise ValueError(f"plugin manifest name must be {SKILL_NAME}")
    dest = out_dir / f"{SKILL_NAME}-plugin.zip"
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        add_single(zf, manifest, f"{SKILL_NAME}/.claude-plugin/plugin.json")
        add_tree(zf, root / "skills" / SKILL_NAME, f"{SKILL_NAME}/skills/{SKILL_NAME}")
        for name in ("LICENSE", "NOTICE", "README.md"):
            add_single(zf, root / name, f"{SKILL_NAME}/{name}")
    return dest


def verify_zip(path: Path, expected_root: str, skill_script: str, forbidden_prefixes: tuple[str, ...] = ()) -> list[str]:
    errors: list[str] = []
    with zipfile.ZipFile(path) as zf:
        infos = zf.infolist()
        names = [i.filename for i in infos]
        if len(names) > MAX_FILES:
            errors.append(f"{path.name}: {len(names)} files exceeds {MAX_FILES}")
        if sum(i.file_size for i in infos) > MAX_UNCOMPRESSED:
            errors.append(f"{path.name}: uncompressed size exceeds limit")
        if not names or any(not n.startswith(expected_root + "/") for n in names):
            errors.append(f"{path.name}: archive must contain one top-level folder {expected_root}/")
        for n in names:
            parts = n.split("/")
            if any(p in EXCLUDED_PARTS or p.startswith(".") and p not in (".claude-plugin",) for p in parts):
                errors.append(f"{path.name}: excluded artifact in archive: {n}")
            if any(p in ("__pycache__",) for p in parts) or n.endswith((".pyc", ".pyo")):
                errors.append(f"{path.name}: cache artifact in archive: {n}")
            if forbidden_prefixes and n.startswith(forbidden_prefixes):
                errors.append(f"{path.name}: forbidden path in archive: {n}")
        for required in ("SKILL.md", "scripts/lite.py"):
            if f"{expected_root}/{required}" not in names and f"{expected_root}/skills/{SKILL_NAME}/{required}" not in names:
                errors.append(f"{path.name}: missing required {required}")
        if errors:
            return errors
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            zf.extractall(tmp_dir)
            script = tmp_dir / skill_script
            clean = tmp_dir / "clean.md"
            clean.write_text("# Memo\n\nClean answer.\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(script), "check", str(clean), "--outbound", "--json"],
                capture_output=True, text=True,
            )
            if proc.returncode != 0 or not json.loads(proc.stdout).get("ok"):
                errors.append(f"{path.name}: extracted lite.py self-check failed: {proc.stdout} {proc.stderr}")
            scan = subprocess.run(
                [sys.executable, str(script), "scan", str(clean), "--json"],
                capture_output=True, text=True,
            )
            if scan.returncode != 0 or not json.loads(scan.stdout).get("ok"):
                errors.append(f"{path.name}: extracted lite.py scan self-check failed: {scan.stdout} {scan.stderr}")
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    out_dir = Path(args.out).resolve() if args.out else root / "dist"
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        standalone = build_standalone(root, out_dir)
        plugin = build_plugin(root, out_dir)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    errors = verify_zip(standalone, SKILL_NAME, f"{SKILL_NAME}/scripts/lite.py")
    if plugin:
        errors += verify_zip(
            plugin, SKILL_NAME, f"{SKILL_NAME}/skills/{SKILL_NAME}/scripts/lite.py",
            forbidden_prefixes=(f"{SKILL_NAME}/hooks/", f"{SKILL_NAME}/bin/", f"{SKILL_NAME}/commands/"),
        )
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print(f"Built & verified skill ZIP: {standalone} ({standalone.stat().st_size:,} bytes)")
    if plugin:
        print(f"Built & verified plugin ZIP: {plugin} ({plugin.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
