# Manual cross-harness smoke tests (run when accounts/UI are available)

Upload `dist/legalskills-lite.zip` in Claude Desktop, ChatGPT Work/Chat, and Gemini app; copy `skills/legalskills-lite/` into Antigravity (`.agents/skills/`) and OpenCode (`.opencode/skills/`). Use the same three prompts from `QUICKSTART.md` on every surface. Record date, account plan, UI path, script execution behaviour, and result below.

| Surface | Date | Plan / account | UI path or skills directory | Skill loaded? | Script/lite.py ran? | Chat-only disclosure correct? | Output quality notes | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Desktop | not run | | Customize > Skills > Upload skill | | | | | |
| ChatGPT Work/Chat | not run | | Plugins > Skills > Add > Upload | | | | | |
| Gemini app (web/Mac) | not run | | Customize > Skills > Create > Upload | | | | | |
| Antigravity (App/CLI/IDE) | not run | | `.agents/skills/legalskills-lite/` | | | | | |
| OpenCode | not run | | `.opencode/skills/legalskills-lite/` | | | | | |
| Claude Code | not run | | `.claude/skills/legalskills-lite/` | | | | | |

Check for each run:
- Skill triggers from a natural-language legal prompt (not only explicit naming), and routes full-only requests to full `legalskills`.
- In hosts where scripts cannot run (e.g. Gemini app if restricted), the output says `Deterministic lite.py check: not run (...)` and never claims a deterministic pass.
- In hosts where scripts run, `python3 scripts/lite.py ...` resolves relative to the skill folder and the result matches the output.
- ZIP upload contains one top-level `legalskills-lite/` folder with `SKILL.md` at its root; no hidden/cache files; upload succeeds without security-review rejection.
- Output is answer-first, jurisdiction-neutral, includes `⚠ Authorities not verified: <n of m>` where applicable, and preserves redline terms in case 08 of `evals/evals.json`.
