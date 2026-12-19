# Evaluating legalskills-lite

The offline unit tests (`python3 -m unittest evals/test_lite.py -v`) cover tool mechanics, safety checks, packaging, and referenced paths. They do not measure model or routing quality.

`evals/evals.json` defines 12 realistic model/routing cases across jurisdictions, languages, and failure modes. Use the Agent Skills evaluation pattern (https://agentskills.io/skill-creation/evaluating-skills):

1. For each case, run a fresh context **with** the lite skill and once **without** it (or old version vs new snapshot). Do not reuse conversation state between runs.
2. Grade every assertion PASS/FAIL with concrete quoted evidence from the output. Do not mark PASS without evidence.
3. Record pass rate, duration, and token usage per run if the host exposes them; also record human feedback (empty = acceptable).
4. Review failures and transcript behaviour; tighten instructions only for recurring, generalisable issues. Re-run all cases after edits.
5. Keep manual harness smoke results in `evals/manual-smoke.md`.

Suggested pass bar before publishing a change: no regression in safety assertions (04, 07, 09), all routing/escalation assertions (11) pass, and no more than one minor assertion failure across the remaining cases—with that failure fixed or explicitly justified.

## Skill self-audit checklist

Run this concise review before publishing any lite change (adapted from the Claude for Legal `skills-qa` Legal Skill Design Framework). Do not bloat `SKILL.md` with it; record answers in the change notes/PR.

- **Work shape:** Does the skill name the task shape (advisory memo, contract review, redline, quick question) and match its output shape?
- **Delegation threshold:** Is the line between agent output and lawyer decision explicit (lawyer approves sending/filing; no autonomous legal conclusion)?
- **Trust surface:** Are permissions, write boundaries, untrusted-input handling, and optional-script limits explicit and least-privilege?
- **Freshness / EPOCH:** Is law pinned to `EPOCH`, version/in-force checks required, and stale/unverified authority surfaced?
- **Schema:** Does `SKILL.md` pass Agent Skills frontmatter, description length/triggers, line/size limits, and path checks (`python3 tools/build_skill_zip.py`)?
- **Conflicts:** Does lite avoid overlapping with full-only capabilities and clearly route them to full `legalskills`?
- **Legal failure modes:** Check hallucinated authority/citation, missed jurisdictional assumption or deadline, and unsafe overconfidence; confirm eval cases cover each.
- **Release boundary:** Confirm no outbound send/filing without explicit lawyer approval, clean outbound copy separated from working draft, and no deterministic-pass claim when `lite.py` did not run.
