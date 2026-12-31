# Data

Records of all 108 runs, made from the original records by copying only a fixed list of fields. No value was edited. Ids were replaced with simple numbers, and clock times with seconds from the start of each log.

- `runs.csv`: one line for each run, in the order they ran, with the true and the reported number of steps.
- `transcripts/`: Claude Code's log of each run. Events are the input text, tool calls, tool results, the agent's own text and its closing reply. `message` is shared by calls sent together.
- `desk-log/`: the same run as logged by the program that answered the tool calls. `call` matches the call number in the transcript.

**Thinking.** The original records hold no readable thinking, only a duration and Claude Code's running estimate of its length in tokens (`thinking_estimate`). `thinking_estimate_before_filing` in `runs.csv` is the last estimate before the card was filed. It is blank where there was none.

**Left out:** local paths, session, request and message ids, sign-in and usage-limit details, cost and token accounting, encrypted thinking signatures, program settings, and the seals used by the scoring program.

The names on the vat slips are invented.
