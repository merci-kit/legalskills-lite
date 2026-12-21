# legalskills-lite — Quick start

1. Ask your agent to install it (full details in `INSTALL.md`):

   > Install the `legalskills-lite` skill for me from https://github.com/merci-kit/legalskills-lite. Fetch the repo, run `python3 tools/install.py --host <your-host> --scope project` to install the skill and `/legalskills-lite` slash command where supported, and confirm the paths.

   Hosts: Claude Code, OpenCode, Gemini CLI, and Antigravity support local installation (`--host all` installs all local file-based hosts); Claude Desktop, ChatGPT Work/Chat, and Gemini app use the Skills UI upload (`dist/legalskills-lite.zip`); CODEXIS AI uses Tools → Skills or plugin and does not support slash commands.

2. Try `/legalskills-lite` if your host installed the slash command, or these three prompts:
   - *"Use legalskills-lite to review this NDA from the customer's side and list the top risks with citations."*
   - *"Use legalskills-lite to answer whether a notice clause in [jurisdiction] permits email notice at EPOCH 2026-12-19. Verify primary sources; mark anything unverified."*
   - *"Use legalskills-lite to redline this clause: preserve numbers, dates, and modality; add [BLANK] for anything I must decide."*

3. Check the output:
   - It should open with the `legalskills-lite` notice (author Lukáš Michna, GitHub link, Apache 2.0, "as-is"/no guarantee, full-version contact).
   - It should run in **Python-backed `.py` mode** by default (`Mode: Python-backed (.py mode)`) whenever Python 3 and file/tool access are available, even for a chat answer, and report `scan`/`read`/`verify`/`check` outcomes.
   - It should show `JURISDICTION`, `EPOCH`, `SIDE`, `AUDIENCE`, `LANGUAGE`, assumptions, and scope read/not read.
   - Any unverified authority must trigger `⚠ Authorities not verified: <n of m>`.
   - Only if the runtime is genuinely unavailable may it use chat-only fallback, stating the reason and `Deterministic lite.py check: not run (chat-only fallback: ...)`; it must never claim fetch verification without fetching.
   - Optional local scripts:
     ```bash
     python3 skills/legalskills-lite/scripts/lite.py scan received.docx --json
     python3 skills/legalskills-lite/scripts/lite.py verify draft.md --sources sources.md --json
     python3 skills/legalskills-lite/scripts/lite.py check final.md --outbound --json
     ```
