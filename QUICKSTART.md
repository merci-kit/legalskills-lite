# legalskills-lite — Quick start

1. Ask your agent to install it (full details in `INSTALL.md`):

   > Install the `legalskills-lite` skill for me from https://github.com/merci-kit/legalskills-lite. Fetch the repo, copy `skills/legalskills-lite/` into the skills directory you read, and confirm the path.

2. Try these three prompts:
   - *"Use legalskills-lite to review this NDA from the customer's side and list the top risks with citations."*
   - *"Use legalskills-lite to answer whether a notice clause in [jurisdiction] permits email notice at EPOCH 2026-12-19. Verify primary sources; mark anything unverified."*
   - *"Use legalskills-lite to redline this clause: preserve numbers, dates, and modality; add [BLANK] for anything I must decide."*

3. Check the output:
   - It should show `JURISDICTION`, `EPOCH`, `SIDE`, `AUDIENCE`, `LANGUAGE`, assumptions, and scope read/not read.
   - Any unverified authority must trigger `⚠ Authorities not verified: <n of m>`.
   - If Python/chat-only mode applies, it must say `Deterministic lite.py check: not run (...)`; if fetch verification did not run, it must not claim sources were fetched/verified.
   - Optional local scripts:
     ```bash
     python3 skills/legalskills-lite/scripts/lite.py scan received.docx --json
     python3 skills/legalskills-lite/scripts/lite.py verify draft.md --sources sources.md --json
     python3 skills/legalskills-lite/scripts/lite.py check final.md --outbound --json
     ```
