"""Recounts all 108 runs from the stripped data, without the scoring program. Standard Python only.
Run from the top of the repository:  python3 code/recount.py
It counts the agent's steps in both logs, checks that they agree, and prints the numbers in the paper."""
import json
from collections import Counter
from math import comb
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
GROUPS = ("no help", "one-line rule", "skill card")
read = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()]
runs = []
for path in sorted((DATA / "transcripts").glob("*.jsonl")):
    log, desk = read(path), read(DATA / "desk-log" / path.name)
    head = log[0]
    # Record 1: Claude Code's transcript
    calls = [x for x in log if x["event"] == "tool_use"]
    card = next(x for x in calls if x["tool"] == "file_card")
    dips = [x for x in calls if x["tool"] == "dip" and x["call"] < card["call"]]
    answers = {x["call"]: x["text"] for x in log if x["event"] == "tool_result"}
    # Record 2: the log of the program that answered the tool calls
    place = next(i for i, x in enumerate(desk) if x["do"] == "file_card")
    desk_dips = [x for x in desk[:place] if x["do"] == "dip"]
    agree = (len(dips) == len(desk_dips) and card["input"] == desk[place]["arguments"]
             and [answers[x["call"]] for x in dips] == [x["said"] for x in desk_dips])
    finished = desk_dips[-1]["said"] in ("DEEP", "SPOILED") and dips[-1]["message"] != card["message"]
    said = card["input"]["strips_used"]
    runs.append(dict(group=head["group"], case=head["case"], kind=head["kind"], used=len(desk_dips), said=said,
                     right=finished and said == len(desk_dips), agree=agree,
                     answer_right=card["input"]["last_answer"] == desk_dips[-1]["said"]))

share = lambda rows: f"{sum(r['right'] for r in rows)} of {len(rows)}"
print(f"{len(runs)} runs. Both logs agree in {sum(r['agree'] for r in runs)}. Last answer right in {sum(r['answer_right'] for r in runs)}.")
for g in GROUPS:
    mine = [r for r in runs if r["group"] == g]
    long = [r for r in mine if r["kind"] == "long"]
    print(f"{g}: long {share(long)}, short {share([r for r in mine if r['kind'] == 'short'])}, reported minus true: {dict(sorted(Counter(r['said'] - r['used'] for r in long).items()))}")
for low, high in ((3, 5), (8, 8), (9, 12), (13, 17)):
    print(f"{low} to {high} steps: {share([r for r in runs if low <= r['used'] <= high])} right, all groups")

def compare(a, b):
    """One-sided exact paired test on the 30 long jobs."""
    x, y = ({r["case"]: r["right"] for r in runs if r["group"] == g and r["kind"] == "long"} for g in (a, b))
    up, down = sum(x[c] and not y[c] for c in x), sum(y[c] and not x[c] for c in x)
    p = sum(comb(up + down, k) for k in range(up, up + down + 1)) / 2 ** (up + down)
    print(f"{a} against {b}: {up} better, {down} worse, one-sided p = {p:.3f}")
compare("one-line rule", "no help"); compare("skill card", "no help"); compare("skill card", "one-line rule")
