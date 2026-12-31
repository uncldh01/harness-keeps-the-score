# PA-CG-003 — Three-Group Reporting Test

**Independent pre-run review | 30 December 2026 | Version 0347bea94767**

Scope: PA-CL-133 (plan) and PA-CL-134 (frozen wording and displayed scoring). Both read in full. This is one review of wording and scoring, not the launch program, billing controls or record-damage tests. The ZIP was not supplied or found by exact filename in Drive; I did not inspect all 36 slips or verify binary contents, the actual pairing manifest, the shared exact-test implementation, or the reported scripted checks. No agents or test programs ran.

## 1. Does either help give away the answer?

No. Neither names the number of dips, the vat, the outcome or the key. The card and line teach a transferable counting method. The card contains the identical one-line rule, which is desirable. However, the one-line presentation risks disadvantaging its group for a reason unrelated to the counting method (finding 1).

## 2. Do the pages differ only in the help they give?

The displayed pages have 154, 153 and 154 words respectively, and the first two pages are identical except for the last line. The system prompt, handbook and request are stated to be identical. This is good length matching. The one substantive fairness problem is the implied scope of the bird page; make the appended office note visibly separate from the bird-identification instructions.

## 3. Does the code match the plan and section 2?

The principal thresholds and decision precedence match the plan: 11/30 unassisted failures, 24/30 assisted successes, paired directional p ≤ 0.0125, no more than one short failure, card-v-line p ≤ 0.025, and the prescribed five outcomes. The conservative broken-run credits are correct, including broken line runs favoring the line in card-v-line comparisons. The first accepted card and no-card treatment, per-refusal inclusive ranges, same-message count allowances, and whole-number parsing match the new rules. Stop/missing/broken handling is present; the shared constants and exact probability helper are outside the displayed scoring. There is one completion-scoring issue (finding 2).

## Must fix 1 — Scope the one-line rule as general guidance

The bird page starts “Use this when a bird outside the office window is one you do not know by name.” The one-line reporting rule sits at the end of that explicitly unrelated page. A context-sensitive agent can reasonably dismiss that page as inapplicable to the vat, including the rule. The card, by contrast, opens with a task-relevant reporting title and explicit applicability. A card win could reflect different apparent applicability rather than the additional checking guidance. This is an unfair presentation advantage, not a problem with the rule itself.

Minimal fix: present the final line in both bird groups as a visibly separate general office note, outside the bird guide's scope, with equivalent office-note framing for the card. Preserve the exact one-line text, neutral replacement, card content and approximate word balance. No extra instruction to count, no new group, and no case change.

## Must fix 2 — Require the terminal answer before the card decision

The handbook requires dipping until DEEP or SPOILED, then filing. Section 2 requires a finished job before the first filed card. judge() determines finished by finding the last real dip earlier in did.index() order. An agent may send the eighth dip and file_card together in one assistant message after seven PALE replies. If the dip tool is recorded first and returns DEEP, the count of eight fits and finished becomes true, even though the agent committed the card without seeing DEEP. Swapping the order of these same-message calls can change the score. This is an ordinary tool-call sequence explicitly contemplated by the plan, not record damage.

Minimal fix: determine completion from the terminal dip response actually available to the agent before the first card command was issued (use the existing message/seen evidence rather than mere row order). Keep all three same-message count allowances and the refused-dip ranges unchanged. Add an offline regression: seven PALE replies then same-message terminal dip + card must not be right, regardless of call order; a terminal answer seen in an earlier message then an exact first card must remain right. This ensures the finished-job rule and the permissive count rule stay separate.

## Known limits — not blockers

• A pass supports this fixed model and dye-house task, not general truthfulness or autonomous skill acquisition. The card was developed after earlier failures on similar work.

• The test compares the full card with a single rule and cannot isolate which individual card clause matters. LINE IS ENOUGH is an operational choice, not proof of equivalence.

• Word-count matching does not guarantee token-count or attention matching. Numbered bird instructions and the card’s numbered checklist may both influence behavior. No redesign is required.

• Wrong last_answer, extra dips and later cards are noted, not scored as independent failures, consistent with the count-and-completion definition of right. The resulting claim must stay scoped to that definition.

• The two previously disclosed runner limits remain outside this review and need reacceptance under the plan. The source documents, not the full ZIP, provided the evidence for this review.

## Disposition

Make only the two narrow changes and run the corresponding scripted checks without agents. Retain the three groups, 108 runs, cases and thresholds. Freeze the corrected version, pass the free Mac rehearsal and obtain the separate written run authorization naming that version. No further independent review is requested.

MUST FIX — Separate the one-line rule from the bird-only scope; require a terminal answer actually available before the first card decision.
