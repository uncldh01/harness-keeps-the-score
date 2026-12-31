# The Harness Keeps the Score

**Self-counting errors in a small tool-using agent, and two prompts that did not fix them**

Project Autopilot, Empirical Field Report 1, version 1.0. Larry D. Hackney Jr., 30 December 2026. Not peer reviewed.

[Read the paper (PDF, 8 pages)](paper/The_Harness_Keeps_the_Score_v1.0.pdf)

## Abstract

Tool-using agents are often asked to say what they did, including how many times they did it. We tested whether one small model, Claude Haiku 5.5 at medium effort, reports its own step count correctly, and whether written advice helps. In a comparison with pass marks fixed beforehand, 36 new jobs were each run once under three conditions: no help, a one-line counting rule, and a short self-checking "skill card" (108 runs). On the 30 longer jobs (8 to 17 steps), the reported count was right 10 times with no help, 15 with the rule and 13 with the card. Either kind of help needed 24, so the outcome set in the plan was "no help worked". All 18 short runs (3 to 5 steps) were right. All 52 wrong counts were too low, and 48 were low by exactly one. An unplanned look at the data found errors concentrated at 9 to 12 steps (2 of 36 right), with better results at 13 to 17 (31 of 45). This is one model on one invented task. Our practical conclusion is modest: take counts from program records, not from the agent's report.

## Main result: NO HELP WORKED

| Group | Long jobs right (8 to 17 steps) | Short jobs right (3 to 5 steps) | One-sided p against no help |
| --- | --- | --- | --- |
| No help | 10/30 | 6/6 | |
| One-line rule | 15/30 | 6/6 | 0.090 |
| Skill card | 13/30 | 6/6 | 0.27 |
| *Needed to pass* | *24/30* | *5/6* | *0.0125* |

The verdict means that neither kind of help met the marks set before the run. It does not mean that both had exactly zero effect.

**The 9 to 12 step trough.** Only 2/36 counts were right at 9 to 12 steps, against 31/45 at 13 to 17. We chose this band after seeing the data, so it is a lead to test and not a confirmed finding.

**What we do now.** Take counts from program records, never from the agent's own report.

**Limits.** One small model (Claude Haiku 5.5, medium effort), one invented task, one run of the test. Claude wrote the task, the prompts, the scoring and both counts, so the recount is a repeat check and not an independent one. See section 7 and "Use of AI" in the paper.

## What is here

| Folder | Contents |
| --- | --- |
| `paper/` | The paper, frozen on 30 December 2026, before this release. Its "Not published" label and the table in section 9 describe that date. The code, the protocol papers and stripped data are now here |
| `protocol/` | The plan with its pass marks (PA-CL-133), the outside review before the run (PA-CG-003), and the two fixes made after it (PA-CL-135) |
| `code/` | `report-test-8fa8548ad6da/`: the task files, runner, scoring and scripted checks, exactly as run. `recount.py`: a second count that does not use the scoring program |
| `data/` | Stripped records of all 108 runs, in two separate logs, and one summary table. See [data/README.md](data/README.md) |

## Check the numbers

With Python 3 and nothing else installed:

```
python3 code/recount.py
```

It reads `data/`, compares the two logs of every run, and prints the counts and p values above. It starts no agents and costs nothing. The runner in `code/report-test-8fa8548ad6da/` does start agents on your own Claude account, so read it before you use it.

The frozen scoring program needs the original, sealed records, so it does not run on the stripped data.

## Fingerprints

| File | SHA-256 begins |
| --- | --- |
| The paper (PDF) | `afada0d2dd1e` |
| Original code archive, version 8fa8548ad6da | `48eb6082828f` |
| Original raw records of the 108 runs | `169dd51b1469` |

The last two belong to the original zip files, which are not in this repository. The code files here are byte for byte those in the code archive, and `manifest.txt` lists their hashes. The raw records stay private because they hold local paths and account details.

## About the project

Project Autopilot is an experimental lab that studies how AI agents build, check and pass on skills. Black Haven is its controlled setting for those experiments.
