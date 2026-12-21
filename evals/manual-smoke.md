# Manual cross-harness smoke tests (run when accounts/UI are available)

Run `python3 tools/install.py --host <host> --scope project` for local hosts, or upload `dist/legalskills-lite.zip` in Skills UI for chat hosts. Use the same three prompts from `QUICKSTART.md` (and try `/legalskills-lite` where installed) on every surface. Record date, account plan, UI path, script execution behaviour, and result below.

| Surface | Date | Plan / account | UI path or installer target | Skill loaded? | Slash command works? | Script/lite.py ran? | Chat-only disclosure correct? | Output quality notes | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Desktop | not run | | Customize > Skills > Upload skill | | `/legalskills-lite` from skill menu | | | | |
| Claude Code | not run | | `tools/install.py --host claude-code` | | `.claude/commands/legalskills-lite.md` | | | | |
| ChatGPT Work/Chat | not run | | Plugins > Skills > Add > Upload | | host skill menu (`@legalskills-lite`/slash) | | | | |
| Gemini app (web/Mac) | not run | | Customize > Skills > Create > Upload | | host slash/`@` menu | | | | |
| Gemini CLI | not run | | `tools/install.py --host gemini-cli` | | `.gemini/commands/legalskills-lite.toml` after `/commands reload` | | | | |
| Antigravity (App/CLI/IDE) | not run | | `tools/install.py --host antigravity` | | auto `/legalskills-lite` from skill | | | | |
| OpenCode | not run | | `tools/install.py --host opencode` | | `.opencode/commands/legalskills-lite.md` | | | | |
| CODEXIS AI | not run | | Tools > Skills or plugin source | | Not supported (skills only) | | | | |

Check for each run:
- Skill triggers from a natural-language legal prompt (not only explicit naming), and routes full-only requests to full `legalskills`.
- Where installed, `/legalskills-lite` invokes the skill in default Python-backed `.py` mode (not chat-only just because the answer is in chat).
- In hosts where scripts cannot run (e.g. Gemini app if restricted), the output says `Deterministic lite.py check: not run (...)` and never claims a deterministic pass.
- In hosts where scripts run, `python3 scripts/lite.py ...` resolves relative to the skill folder and the result matches the output.
- ZIP upload contains one top-level `legalskills-lite/` folder with `SKILL.md` at its root; no hidden/cache files; upload succeeds without security-review rejection.
- Output includes the mandatory startup notice (author, GitHub, Apache 2.0, as-is/no guarantee, full-version contact), is answer-first, jurisdiction-neutral, includes `⚠ Authorities not verified: <n of m>` where applicable, and preserves redline terms in case 08 of `evals/evals.json`.
