#!/usr/bin/env python3
"""Install legalskills-lite skill and slash command(s) for supported agents (stdlib only).

    python3 tools/install.py --host <host> [--scope project|global] [--project PATH]

Hosts with local skill/command installation:
  claude-code, opencode, antigravity, gemini-cli
Hosts where installation happens in the app UI (script prints exact steps):
  claude-desktop, chatgpt, gemini-app
  codexis (skills only; CODEXIS AI does not load slash commands)

Use --host all to install all local file-based hosts and print UI steps for the
chat/commercial-app hosts.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

SKILL_NAME = "legalskills-lite"
ROOT = Path(__file__).resolve().parent.parent
SKILL_SRC = ROOT / "skills" / SKILL_NAME
COMMAND_MD = ROOT / "commands" / "legalskills-lite.md"
COMMAND_TOML = ROOT / "commands" / "legalskills-lite.toml"
IGNORE = shutil.ignore_patterns(".DS_Store", "__pycache__", "*.pyc", "*.pyo", ".git")

# (skill parent dir for project, skill parent dir for global, command rel path project, command rel path global)
HOSTS = {
    "claude-code": {
        "skill": (".claude/skills", "~/.claude/skills"),
        "command": (".claude/commands/legalskills-lite.md", "~/.claude/commands/legalskills-lite.md"),
        "template": COMMAND_MD,
        "slash": "/legalskills-lite",
    },
    "opencode": {
        "skill": (".opencode/skills", "~/.config/opencode/skills"),
        "command": (".opencode/commands/legalskills-lite.md", "~/.config/opencode/commands/legalskills-lite.md"),
        "template": COMMAND_MD,
        "slash": "/legalskills-lite",
    },
    "antigravity": {
        "skill": (".agents/skills", "~/.gemini/config/skills"),
        "command": None,
        "template": None,
        "slash": "/legalskills-lite (generated automatically from the skill)",
    },
    "gemini-cli": {
        "skill": (".gemini/skills", "~/.gemini/skills"),
        "command": (".gemini/commands/legalskills-lite.toml", "~/.gemini/commands/legalskills-lite.toml"),
        "template": COMMAND_TOML,
        "slash": "/legalskills-lite",
    },
    "codexis": {
        "skill": None,
        "command": None,
        "template": None,
        "slash": None,
        "note": "CODEXIS AI supports skills but does not support slash commands. Create/import the skill via Tools > Skills (custom skill) or add a plugin source; select the skill in the conversation. No local slash command file is installed (CODEXIS does not load commands/).",
    },
    "claude-desktop": {
        "skill": None,
        "command": None,
        "template": None,
        "slash": "/legalskills-lite (from the installed skill)",
        "note": "Upload dist/legalskills-lite.zip in Customize > Skills > Add > Upload skill; the skill appears in Claude's slash menu. Enable Code execution for .py mode.",
    },
    "chatgpt": {
        "skill": None,
        "command": None,
        "template": None,
        "slash": "@legalskills-lite in ChatGPT / slash menu where shown",
        "note": "Upload dist/legalskills-lite.zip in Plugins > Skills > Add > Upload from your computer (where workspace skills are enabled); the skill appears in the host's skill slash/mention menu automatically.",
    },
    "gemini-app": {
        "skill": None,
        "command": None,
        "template": None,
        "slash": "/legalskills-lite or @legalskills-lite",
        "note": "In the Gemini app (web/Mac) open Customize > Skills > Create > Upload and upload dist/legalskills-lite.zip or the skill folder; the skill appears in the slash/mention menu automatically.",
    },
}
LOCAL_HOSTS = ("claude-code", "opencode", "antigravity", "gemini-cli")
UI_HOSTS = ("claude-desktop", "chatgpt", "gemini-app", "codexis")


def _expand(value: str, project: Path) -> Path:
    p = Path(value).expanduser()
    return p if p.is_absolute() else project / p


def detect_host(project: Path) -> str | None:
    env = os.environ
    if env.get("CLAUDECODE") or env.get("CLAUDE_CODE_ENTRYPOINT") or (project / ".claude").exists():
        return "claude-code"
    if env.get("OPENCODE") or env.get("OPENCODE_SESSION_ID") or (project / ".opencode").exists():
        return "opencode"
    if env.get("ANTIGRAVITY") or (project / ".agents").exists():
        return "antigravity"
    if env.get("GEMINI_CLI") or (project / ".gemini").exists():
        return "gemini-cli"
    if env.get("CODEXIS_USER_TOKEN") or any(k.startswith("CODEXIS_") for k in env):
        return "codexis"
    return None


def copy_skill(project: Path, scope: str, host: str) -> Path:
    cfg = HOSTS[host]
    if not cfg["skill"]:
        raise ValueError(f"{host} has no local skill directory; use the app UI instructions")
    rel = cfg["skill"][0 if scope == "project" else 1]
    dest = _expand(rel, project) / SKILL_NAME
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL_SRC, dest, ignore=IGNORE)
    return dest


def install_command(project: Path, scope: str, host: str) -> Path | None:
    cfg = HOSTS[host]
    if not cfg["command"]:
        return None
    rel = cfg["command"][0 if scope == "project" else 1]
    dest = _expand(rel, project)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(cfg["template"], dest)
    return dest


def install_host(host: str, project: Path, scope: str) -> list[str]:
    if host in UI_HOSTS:
        return [f"{host}: {HOSTS[host]['note']}"]
    messages: list[str] = []
    skill_dest = copy_skill(project, scope, host)
    messages.append(f"{host}: installed skill -> {skill_dest}")
    cmd_dest = install_command(project, scope, host)
    if cmd_dest:
        messages.append(f"{host}: installed slash command -> {cmd_dest} (invoke {HOSTS[host]['slash']})")
    else:
        messages.append(f"{host}: slash command requires no separate file ({HOSTS[host]['slash']})")
    return messages


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--host", default="auto", choices=["auto", "all"] + list(HOSTS))
    ap.add_argument("--scope", default="project", choices=["project", "global"])
    ap.add_argument("--project", default=".")
    args = ap.parse_args(argv)
    project = Path(args.project).resolve()
    if not project.exists():
        print(f"error: project directory does not exist: {project}", file=sys.stderr)
        return 2
    if not SKILL_SRC.joinpath("SKILL.md").is_file():
        print(f"error: missing skill source: {SKILL_SRC}", file=sys.stderr)
        return 2
    host = detect_host(project) if args.host == "auto" else args.host
    if args.host == "auto" and host is None:
        print("error: could not detect the host. Pass --host one of: " + ", ".join(LOCAL_HOSTS + UI_HOSTS), file=sys.stderr)
        return 2
    try:
        if host == "all":
            messages: list[str] = []
            for h in LOCAL_HOSTS:
                messages.extend(install_host(h, project, args.scope))
            for h in UI_HOSTS:
                messages.append(f"{h}: {HOSTS[h]['note']}")
        else:
            messages = install_host(host, project, args.scope)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for line in messages:
        print(line)
    if host == "gemini-cli":
        print("Run /commands reload in Gemini CLI (or restart) to load /legalskills-lite.")
    if host == "antigravity":
        print("Restart Antigravity or run /skills reload in the CLI to load /legalskills-lite.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
