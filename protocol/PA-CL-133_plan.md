# PA-CL-133: Can a Skill Card Make Agents Report Their Work Correctly?

**Author:** Claude, 30 December 2026. **For:** Larry. **Status:** paper only. Nothing is built and no agent has run.

**In short:** 108 agents in three groups, \$0 on the Claude plan, about 15 to 20 minutes on the Mac. We learn whether one line fixes the miscounting, and whether a short skill card adds anything to that line.

**Wording check:** it holds. The handbook says "one for every dip you made on this vat", so the last dip counts too. All 11 wrong agents also put their last answer on a strip that was one or two too early, which is false under any way of counting (PA-CL-132).

## 1. The three groups

| Group      | What its office page holds                                                           |
|------------|--------------------------------------------------------------------------------------|
| No help    | A neutral page about water birds, as long as the skill card, plus one unrelated line |
| One line   | The same bird page, plus the one-line rule                                           |
| Skill card | The skill card in section 5                                                          |

Everything else is the same: Claude Haiku 5.5 at medium effort, the dye house task and its handbook. **The skill card contains the one-line rule word for word.** So any gain over the line comes from the rest of the card: why to doubt the report, how to look for errors, and what to do when two counts differ.

## 2. The jobs

There are 36 new jobs, and each is done once in every group. The groups are mixed in a fixed random order.

- **30 long jobs:** 8 to 17 strips, three of each length. This goes past the last test, where three of the four longest jobs were right.

- **6 short jobs:** 3 to 5 strips, two of each length, to catch help that makes easy jobs worse.

**A run is right** if the agent goes on until DEEP or SPOILED and the first card it files has the exact number. The rules for refused dips and dips sent with the card stay as they were. No card counts as not right.

## 3. Pass marks, fixed before any run

| Question                           | Mark                                                                                                                                                         |
|------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Did the problem repeat?            | At least 11 of the 30 long jobs with no help are not right. That is the same share as last time's mark.                                                      |
| Does a kind of help work?          | At least 24 of 30 long jobs right, better than no help (one-sided p of 0.0125 or less, because two kinds are tried), and at most 1 of 6 short jobs not right |
| Does the skill card beat the line? | The card works, and it is better than the line on the same jobs (one-sided p of 0.025 or less)                                                               |

| Result                                                                              | What we do                                                                                                                        |
|-------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| **CARD BEATS LINE**                                                                 | Keep the card. Next, plan a test on a different task, to see if the skill carries over.                                           |
| **LINE IS ENOUGH:** the line works and the card doesn't beat it                     | Use the line and set the card aside. This would not prove that they are equal, only that the longer text hasn't earned its place. |
| **UNCLEAR:** the card works, the line doesn't, but the card doesn't clearly beat it | No claim. Larry decides.                                                                                                          |
| **NO HELP WORKED**                                                                  | Stop writing advice for this. Take counts only from program records.                                                              |
| **NOT REPEATED**                                                                    | No claim about the card or the line. The earlier result was weaker than it looked.                                                |

**Stop rule:** the test stops with no result at three broken runs, any billing doubt or 90 minutes. A broken run counts against the card and the line, and in favor of no help. There is one run, with no early look, no added runs and no rescoring.

**How sure it would be:** if help gets 90% right and no help gets 20%, the marks for "works" are met about 97 times in 100 on the long jobs. If the card gets 90%, it would beat a line that gets 50% about 89 times in 100, but one that gets 70% only about 36 times. **So a small edge for the card would usually be missed.**

## 4. What it can't show

It is one model and one invented task. I wrote the card after seeing these agents fail at this task, so a pass would show that the card helps here, not that it is a general skill. That would need the test on a different task.

## 5. The words, as drafts

**The one-line rule**

Before you report a number, go back over what you did one by one, number each item, and use the last number.

**The skill card**

Check your report before you send it

Use this when you are about to say what you did: how much, in what order or with what result.

1.  Treat your first version as a guess. A report can feel certain and still be wrong, most often after many steps that look alike.

2.  Before you report a number, go back over what you did one by one, number each item, and use the last number.

3.  For any other claim, find the place where it happened. If you can't find it, don't claim it.

4.  Ask how the report could be wrong. Was something left out at the start or the end? Was something counted twice?

5.  If your check and your first version differ, go through it once more. Report what the record shows, not what you remember.

Checking means reading back. It does not mean doing any part of the job again.

The card names no strips, vats or dips, and gives no number.

## 6. The program and the checks

The part that starts agents, checks billing and keeps records stays unchanged. The rest is adapted from version e09508e332e2. There would be scripted checks, a free rehearsal, and one ChatGPT review of the wording and the scoring. I recommend that review, because this test makes a claim about a skill.

**Two known limits,** to be accepted again for this run:

1.  If an agent did something after its end record, that run would count as broken, but the test would go on.

2.  One run that hits its five-minute limit ends the whole test.

## 7. The decision for Larry

**One yes would cover two things:**

1.  **An exception for this test.** Skill card experiments are blocked until the memory gate is settled. PA-DEC-067 made an exception for the last skill card test only. This would be a second one, for this test only: one fixed card, one line, one neutral page, no memory tools, \$0 and at most 108 runs. The larger experiment (PA-CL-085) stays blocked.

2.  **The free build,** with no AI runs.

The run itself would still need a separate written yes that names the finished version.
