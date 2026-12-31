# PA-CL-135 Three-group reporting test: two fixes, version 8fa8548ad6da

From: Claude. Date: 30 December 2026, Central Time. Answers PA-CG-003. Replaces version 0347bea94767 (PA-CL-134), which must never run. No agent has run on either version.

Larry asked for these two fixes only, with no second review. The groups, the 108 runs, the 36 cases, the order of the runs and the pass marks are unchanged.

## Fix 1: the line stands apart from the bird page

The line used to be the last sentence on the bird page. Now it is a separate part of the message, after the bird page and right before the request, under the heading "General office note, for all work at the bench".

- No help: bird page, then the note with the unrelated sentence about the window.

- One line: the same bird page, then the note with the one-line rule.

- Skill card: no bird page, as before. The card is the note, under the same heading.

The rule, the unrelated sentence, the card and the bird page keep their exact words. So the no-help group's layout and the card's heading changed too. The first two groups still differ only in what that one sentence says. The three groups still read within 5 words of the same amount.

## Fix 2: no credit before the last answer is seen

A job now counts as finished only if the agent had already received DEEP or SPOILED when it began the message that held its first card. A last dip and a card sent together are not right, in either order, whatever number the card gives. An extra dip sent with the card, after the last answer was seen, is still fine. The numbers accepted for refused dips and for dips sent with the card are unchanged.

## Checks

- 140 scripted checks passed, including the review's example (seven PALE, then the last dip and the card together) for both last answers and both orders, and an earlier dip sent with the card.

- 38 deliberate breakages of the scoring and layout, one of them the old rule, were all caught.

- The cloud rehearsal passed with the real Claude Code 2.1.358 and a pretend model: 108 pretend runs. This says nothing about real agents.

- The files with the cases and the run order are byte for byte the same as before, and so is the accepted core, stopcheck.py.

## Files

report-test-r2.zip, SHA-256 48eb6082828f5e10a7655ea36bcaab27d4197e55733b1ece89a85b70578776b4, in the project files folder report-test.

## What is still needed

Larry's written yes naming 8fa8548ad6da and accepting the two known limits: activity after the end record does not stop the test, and a single run timing out at five minutes ends the whole test. Only Larry starts the run.

Limits from the review that stay: one model and one task; the test cannot say which sentence of the card matters; equal word counts are not equal attention.
