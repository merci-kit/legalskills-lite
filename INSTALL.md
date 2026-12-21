# Installing `legalskills-lite`

There is nothing to build. Give your agent one instruction; it fetches the skill from GitHub and installs both the skill and the `/legalskills-lite` slash command locally where supported (chat apps use the Skills UI).

## The instruction

Paste this into Claude, ChatGPT, Gemini, Antigravity, OpenCode, CODEXIS AI or any other agent that can read files and run commands:

> Install the `legalskills-lite` skill for me from https://github.com/merci-kit/legalskills-lite:
>
> 1. Fetch the repository (`git clone`, or download and unpack its archive).
> 2. Run the automatic installer for this host: `python3 tools/install.py --host <your-host> --scope project` (use `--scope global` for user-level directories, or `--host all` to install all local file-based hosts). Use `<your-host>` = `claude-code`, `opencode`, `antigravity`, `gemini-cli`, `codexis`, or one of the UI hosts `claude-desktop`, `chatgpt`, `gemini-app`; the installer copies the skill and installs the `/legalskills-lite` slash command automatically wherever the host reads local command files.
> 3. If this is Claude Desktop, ChatGPT Work/Chat, or the Gemini app, upload `dist/legalskills-lite.zip` or `skills/legalskills-lite/` through the host's Skills UI (the skill then appears in its slash/mention menu). If this is CODEXIS AI, add the skill via Tools → Skills or a plugin source; CODEXIS AI does not support slash commands.
> 4. Do not modify the skill and do not touch unrelated files.
> 5. Confirm the installed skill path, the installed slash command path (or why the host uses its UI/auto-generated command), and that `SKILL.md` is present.

The instruction is host-neutral on purpose: the agent resolves its own host and skills/commands paths through `tools/install.py`.

## Where it lands / slash commands

| Host | Local skill directory | Slash command installation |
| --- | --- | --- |
| Claude Code | `.claude/skills/` or `~/.claude/skills/` | `.claude/commands/legalskills-lite.md` or `~/.claude/commands/` → `/legalskills-lite` |
| OpenCode | `.opencode/skills/` or `~/.config/opencode/skills/` | `.opencode/commands/legalskills-lite.md` or `~/.config/opencode/commands/` → `/legalskills-lite` |
| Antigravity | `.agents/skills/` or `~/.gemini/config/skills/` | Automatic — installed skill becomes `/legalskills-lite` (CLI: `/skills reload`) |
| Gemini CLI | `.gemini/skills/` or `~/.gemini/skills/` | `.gemini/commands/legalskills-lite.toml` or `~/.gemini/commands/` → `/legalskills-lite` (then `/commands reload`) |
| Gemini app | Customize > Skills upload | Skill appears in slash (`/`) or mention (`@`) menu automatically |
| ChatGPT Work / Chat | Plugins > Skills upload | Skill appears in the host's slash/mention menu automatically (`@legalskills-lite` in ChatGPT) |
| Claude Desktop | Customize > Skills upload | Skill appears in the slash menu (`/legalskills-lite`) automatically |
| CODEXIS AI | Tools → Skills custom skill or plugin source | **Not supported** — CODEXIS AI does not load slash commands; select the skill in the conversation |

Manual installer examples:

```bash
python3 tools/install.py --host claude-code --scope project
python3 tools/install.py --host opencode --scope project
python3 tools/install.py --host antigravity --scope project
python3 tools/install.py --host gemini-cli --scope project
python3 tools/install.py --host all --scope global
```

## Chat apps that manage skills in their settings

Some chat surfaces only accept skills through their settings page. The agent should say so instead of pretending to install. You can still use lite in that conversation: upload the skill, or ask the agent to read `SKILL.md` from the repository and follow it in chat-only fallback. On these hosts the skill itself appears in the slash/mention menu automatically; there is no separate local command file to install. CODEXIS AI likewise has no slash command support: select the imported skill in the conversation.

## Requirements

- An agent that can read files and run commands (`git`, `curl`, or a browser download).
- A skills directory, or a working folder the agent can read when the host has none.
- Recommended/default: Python 3.9+ for `scripts/lite.py` — the skill runs Python-backed `.py` mode by default whenever Python 3 and file/tool access are available, even for chat replies. Only when the runtime is genuinely unavailable does it fall back to chat-only with a manual checklist.
- Optional network access for `lite.py verify`: `read`, `scan`, and `check` make zero network requests; `verify` performs read-only HTTP(S) GET requests only to the source and search-log URLs recorded in `sources.md`. In a host without Python/network, use the host's own search/fetch/browse tool and state that deterministic fetch verification did not run.
- No Node.js and no third-party Python packages.

## Upgrade to full `legalskills`

Use the full suite for document-engineering pipelines, custom packs and playbooks, executable connectors, persistent matter dockets, deterministic hooks, isolated review or judge agents, and styled `.docx` or tracked-changes export.
