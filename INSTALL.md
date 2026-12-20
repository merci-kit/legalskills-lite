# Installing `legalskills-lite`

There is nothing to build and nothing to upload. Give your agent one instruction; it fetches the skill from GitHub and installs it locally in the skills directory it reads.

## The instruction

Paste this into Claude, ChatGPT, Gemini, Antigravity, OpenCode or any other agent that can read files and run commands:

> Install the `legalskills-lite` skill for me from https://github.com/merci-kit/legalskills-lite:
>
> 1. Fetch the repository (`git clone`, or download and unpack its archive).
> 2. Find `skills/legalskills-lite/`; it contains `SKILL.md`.
> 3. Copy that folder into the skills directory this agent reads, as `legalskills-lite/`. Use your host's path if you know it; otherwise detect it and ask me if there is more than one.
> 4. Do not modify the skill, do not run its scripts, and do not touch other files.
> 5. Confirm the installed path and that `SKILL.md` is there. If this host has no local skills directory, keep the folder in the working directory, load `SKILL.md` from it, and tell me what you did.

The instruction is host-neutral on purpose: the agent resolves its own skills directory.

## Where it lands

| Host | Local skills directory |
| --- | --- |
| Claude Code | `.claude/skills/` or `~/.claude/skills/` |
| OpenCode | `.opencode/skills/` or `~/.config/opencode/skills/` |
| Antigravity | `.agents/skills/` or `~/.gemini/config/skills/` |
| Gemini CLI | `~/.gemini/skills/` (let the agent confirm) |
| ChatGPT Work / Chat | Workspace folder; skills UI when enabled |
| Claude Desktop | Workspace folder; Skills UI |

## Chat apps that manage skills in their settings

Some chat surfaces only accept skills through their settings page. The agent should say so instead of pretending to install. You can still use lite in that conversation: ask the agent to read `SKILL.md` from the repository and follow it in chat-only mode.

## Requirements

- An agent that can read files and run commands (`git`, `curl`, or a browser download).
- A skills directory, or a working folder the agent can read when the host has none.
- Optional: Python 3.9+ for `scripts/lite.py`. Without it the skill runs chat-only with a manual checklist.
- Optional network access for `lite.py verify`: `read`, `scan`, and `check` make zero network requests; `verify` performs read-only HTTP(S) GET requests only to the source and search-log URLs recorded in `sources.md`. In a host without Python/network, use the host's own search/fetch/browse tool and state that deterministic fetch verification did not run.
- No Node.js and no third-party Python packages.

## Upgrade to full `legalskills`

Use the full suite for document-engineering pipelines, custom packs and playbooks, executable connectors, persistent matter dockets, deterministic hooks, isolated review or judge agents, and styled `.docx` or tracked-changes export.
