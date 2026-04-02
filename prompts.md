# Prompt Versions — Meeting Notes → Action Items

---

## Version 1 (Baseline)

```
Extract the action items from the following meeting notes.

Meeting notes:
{notes}
```

**What this version does**: A minimal zero-shot instruction with no formatting or role context.

**Observed problems**:
- Output format was inconsistent — sometimes a bulleted list, sometimes prose.
- Owner names were omitted when the sentence was passive ("it was decided that...").
- No deadlines or priorities captured.
- The model occasionally added background commentary unrelated to action items.

---

## Version 2 (Revision 1)

```
You are an executive assistant. Extract all action items from the meeting notes below.
For each action item, identify:
- Task description
- Owner (person responsible)
- Deadline (if mentioned)

Format as a numbered list.

Meeting notes:
{notes}
```

**What changed and why**:
Added a persona ("executive assistant"), required three specific fields, and enforced a numbered list format. The goal was to get consistent structured output and encourage the model to actively look for owners and deadlines.

**What improved**:
- Output became consistently structured as a numbered list.
- The model started extracting owner names more reliably.
- Deadlines were captured when explicitly stated.

**What stayed the same / got worse**:
- Still no priority field.
- When notes were vague, the model sometimes guessed owners or invented plausible-sounding deadlines (hallucination risk).
- No mechanism to flag ambiguous items for human review.

---

## Version 3 (Revision 2 — Final)

```
You are an executive assistant helping a team track every commitment made in a meeting.

Extract all action items from the meeting notes below.
For each action item output a block in exactly this format:

### Action Item N
- **Task**: <specific description of what needs to be done>
- **Owner**: <name of the person responsible, or "Unassigned" if unclear>
- **Deadline**: <date or relative time if mentioned, otherwise "Not specified">
- **Priority**: <High | Medium | Low — infer from urgency language or context>
- **Notes**: <any relevant context, OR flag with [NEEDS CLARIFICATION] if ambiguous>

Rules:
1. Only include items that were explicitly committed to in the notes.
2. Do NOT invent details (names, dates, numbers) not present in the notes.
3. If a deadline or owner is genuinely unclear, write "Not specified" or "Unassigned" — do not guess.
4. If an item is ambiguous or may require human judgment, add [NEEDS CLARIFICATION] in the Notes field.
5. End with a one-line **Summary** of the total count: e.g., "Summary: 4 action items extracted."

Meeting notes:
{notes}
```

**What changed and why**:
Added (1) a Priority field so the output is immediately actionable, (2) explicit anti-hallucination rules ("Do NOT invent details"), (3) a `[NEEDS CLARIFICATION]` flag to surface ambiguous items for human review rather than silently guessing, and (4) a mandatory Summary line to help the reader quickly verify completeness.

**What improved**:
- Hallucination dropped significantly — the model now writes "Unassigned" or "Not specified" rather than inventing plausible-sounding names or dates.
- Ambiguous items are explicitly flagged, shifting responsibility back to the human reviewer where appropriate.
- Priority field adds actionable value without requiring the model to invent data.
- The rigid format template makes output reliably machine-parseable if needed downstream.

**What stayed the same / got worse**:
- The model still occasionally misses items buried deep in long, poorly formatted notes.
- Priority inference is subjective; "Medium" is overused as a default.
- The [NEEDS CLARIFICATION] flag works well for missing owners/deadlines, but the model does not always apply it to truly ambiguous task descriptions.
