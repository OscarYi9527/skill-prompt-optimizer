# Repository Instructions

When creating or updating any Skill in this repository:

1. Read `standards/skill-authoring-standard.md` before editing.
2. Keep one user intent per Skill.
3. Treat examples as required artifacts, not optional documentation:
   - one positive and one boundary-negative example in `SKILL.md`
   - at least two full examples in `references/examples.md`
   - at least 20 trigger cases in `references/trigger-evals.json`, with positives and
     negatives each representing at least 20%
4. Include near-miss negatives for adjacent Skills and ordinary executable requests.
5. Keep development and held-out trigger cases separate; do not tune descriptions against
   held-out failures. Keep substantial-change held-out sets 40%-60% positive.
6. Compare substantial revisions with the previous version or a no-Skill baseline in fresh
   sessions.
7. Run `python scripts/validate_skills.py` before reporting completion.
8. Do not modify an official/system `skill-creator`; enforce repository standards through
   this file, the standard, and the validator.
9. Make every invocation user-visible: `SKILL.md` must declare an exact first user-facing
   line containing the skill name, including implicit activation. Either the Unicode form
   `🧩 已启用 Skill：<skill-name> — <current action>。` or an independently tested stable
   plain-text form such as `[Skill: <skill-name>] 已启用，<current action>。` is allowed.
10. Do not rewrite behavior-sensitive Skill files merely to satisfy lint. Preserve hashes
    for lint-only changes; rerun trigger and behavior evaluations after behavior changes.
