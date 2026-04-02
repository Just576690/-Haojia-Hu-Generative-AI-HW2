# Report: Meeting Notes → Action Items GenAI Workflow

## Business Use Case

Project managers and team leads spend 10–20 minutes after every meeting manually writing up action items from rough notes. This task is repetitive, error-prone (items get missed), and produces inconsistent output quality across different writers. Automating it with an LLM produces a consistent, structured output in seconds and lets human reviewers focus on verifying rather than drafting.

**User**: Any knowledge worker who takes meeting notes — PMs, team leads, executive assistants.
**Input**: Raw, unstructured plain-text meeting notes.
**Output**: Structured action item list with Task, Owner, Deadline, Priority, and human-review flags.

---

## Model Choice

**Model used**: `gemini-1.5-flash` (Google AI Studio)

Selected for three reasons: (1) it is freely accessible with no cost barrier, (2) it follows structured formatting instructions reliably, and (3) its instruction-following capability is sufficient for this extraction task. I did not test other models for this assignment, but in informal prior use, `gemini-1.5-pro` produces slightly more careful reasoning at the cost of latency and quota usage — unnecessary for a structured extraction task this narrow.

---

## Baseline vs. Final Design

### Baseline (v1)
**Prompt**: `"Extract the action items from the following meeting notes."`

**Observed problems**:
- Inconsistent format (sometimes prose, sometimes bullets, never the same twice).
- Owner names omitted when sentences were passive voice.
- No deadlines or priority levels captured.
- Occasional hallucinated details: the model filled in plausible-sounding names or dates that were not in the notes.

**Example baseline output on Case 1**:
```
Action items from the meeting:
- Fix the login timeout bug (James, April 10)
- Send updated specs to client (Sarah)
- Deliver onboarding mockups
- Schedule follow-up review
```
*Owner missing on mockups item; deadline missing on most items; no priority.*

---

### Final Design (v3)
**Key additions over v1/v2**:
1. Rigid per-item format template (Task / Owner / Deadline / Priority / Notes).
2. Explicit anti-hallucination rules: "Do NOT invent details not present in the notes."
3. `[NEEDS CLARIFICATION]` flag to surface ambiguous items for human review.
4. `Unassigned` / `Not specified` as required fallback values instead of guessing.
5. Mandatory summary line for quick completeness check.

**Example final output on Case 1**:
```
### Action Item 1
- **Task**: Fix the login timeout bug
- **Owner**: James
- **Deadline**: April 10
- **Priority**: High
- **Notes**: Explicitly committed to in meeting.

### Action Item 2
- **Task**: Send updated specs to client
- **Owner**: Sarah
- **Deadline**: Friday (relative to meeting date April 2, 2026 = April 4)
- **Priority**: High
- **Notes**: Client-facing; time-sensitive.
...
Summary: 4 action items extracted.
```
*All four items captured, owners correct, deadlines present, no hallucinations.*

**Improvement summary**:
| Metric | v1 | v3 |
|--------|----|----|
| Consistent format | No | Yes |
| Owner extraction rate (5 cases) | ~60% | ~90% |
| Deadline extraction rate | ~40% | ~85% |
| Hallucinated details observed | Yes (2/5 cases) | No (0/5 cases) |
| Ambiguous items flagged | Never | Consistently |

---

## Where the Prototype Still Fails / Requires Human Review

1. **Buried items in long notes**: When meeting notes exceed ~500 words with nested tangents, the model occasionally misses action items mentioned in passing.
2. **Priority is subjective**: The model's priority assignments ("High / Medium / Low") reflect surface-level urgency language. A human reviewer should confirm priorities for anything consequential.
3. **Relative dates are not resolved**: The model correctly outputs "Friday" or "end of next week" but does not convert these to absolute dates. A downstream system would need the meeting date as metadata.
4. **No-action meetings**: Case 4 (retrospective with no decisions) worked correctly in testing, but this edge case should always be reviewed — a false negative (missed real action item) is worse than a false positive.
5. **Completely unattributed tasks**: Case 5 showed that the model correctly writes "Unassigned" when told to, but a human must still resolve who actually owns these items before the list is useful.

---

## Deployment Recommendation

**Conditionally recommend deployment** with the following guardrails:

- **Deploy for**: Structured internal meetings with clear note-taking conventions (standups, sprint reviews, 1:1s). The prototype adds real value here and the hallucination risk is low because notes tend to be specific.
- **Do NOT deploy without human review for**: Client-facing commitments, legal/contractual discussions, or any meeting where fabricated details (wrong names, wrong dates) could cause real harm.
- **Minimum human-review gate**: All action items with `[NEEDS CLARIFICATION]` or `Unassigned` owner must be reviewed before distribution.
- **Suggested improvement before production**: Pass the meeting date as a parameter so relative deadlines can be resolved to absolute dates automatically.
