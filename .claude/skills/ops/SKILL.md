---
name: ops
description: Stage 09 operations and continuous improvement. Monitoring and alerts, incident handling and postmortems, feedback into the backlog, and the milestone retrospective, including the prompt-pattern review of exported conversations to improve skills and rules. Use for "/ops", "incident", "postmortem", "/ops retro".
---
# /ops: stage 09

**Output:** `docs/09-operations/`
- `monitoring.md`: what is watched, its thresholds, and who gets alerted.
- `incidents/INC-nnn.md`
- `retros/<milestone>.md`

## Incident
1. **Stabilise first:** rollback or feature flag, following the runbook.
2. **Record:** timeline, impact, root cause (5 whys), what detected it, what would have detected it sooner.
3. **Follow-ups:**
   - a `fix/` story with a regression test;
   - a monitoring gap, if detection was late;
   - a runbook update.
4. **Blameless:** fix the system, not the person.

## Retrospective (`/ops retro`, after each milestone)
1. **Delivery:** planned vs delivered stories, estimate accuracy, rework (CRs, reopened stories), escaped defects.
2. **Prompt-pattern review of `conversations/`** since the last retro:
   - Which prompts took many turns or caused rework?
   - Which questions did Claude ask that a skill should have answered?
   - Which steps did the user do by hand that a skill or hook could do?
   - Which hook blocks were false alarms?
3. **Improvements:**
   - concrete edits to `.claude/skills`, `.claude/rules`, the hooks or the playbook;
   - each as a small PR `chore(process): …`, with a version row in the playbook.
4. **Feedback to the backlog:** user and client feedback becomes CRs or next-phase backlog items.
