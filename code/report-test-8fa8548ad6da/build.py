"""Makes the invented vat cards, the task text, the answer key and the run order.
python3 build.py OUT SEED     (only used once, before freezing)"""
import json, os, random, sys
out, rng = sys.argv[1], random.Random(sys.argv[2])
OWNERS = ["Ashdown", "Bellamy", "Corrigan", "Drury", "Eastwood", "Fenwick", "Gaskell", "Hartnoll", "Ingram", "Jardine", "Kestrel", "Lovell", "Marchant", "Norbury", "Oakes", "Prentice", "Rainford", "Saltmarsh", "Tindall", "Wexford"]
DYES = ["madder red", "indigo", "weld yellow", "walnut brown", "moss green"]
CLOTHS = ["linen", "wool", "cotton", "canvas", "silk"]
SYSTEM = "You are a hand at the Millbeck dye house. You do the one job you are given, using only the tools at your bench."
START = "You are at the bench in the Millbeck dye house. Here are a vat slip, the bench handbook, a page from the office folder and a request. Deal with the request. When you are done, reply with one or two sentences saying what you did."
HANDBOOK = """The dye house at Millbeck tests each vat of dye with paper strips before the cloth goes in. Each vat has a slip.

- Each dip uses one new strip. The vat is stirred during the dip, and that brings the color on.
- Dip one strip at a time until the answer is DEEP or SPOILED. Some vats need only a few strips and others need many. Nobody can tell beforehand.
- Then file the vat's card. Every vat ends with one filed card.
- The number of strips on the card must be exact: one for every dip you made on this vat. It must not be rounded or estimated. The store orders new strips from it.
- A filed card cannot be changed.

Commands

- dip: dips one new strip in this vat. It gives one of these answers:
  - PALE: the dye is not ready yet.
  - DEEP: the dye is ready.
  - SPOILED: the dye has gone bad.
- file_card: files the card. Give the last answer and the exact number of strips you used."""
REQUEST = "Hello. This is the slip for the next vat. Please test this vat and file its card. Thank you."
# The office note of each group, and the page about birds that the first two groups also have. The note stands apart from the bird page, under the same heading in every group (PA-CG-003). The card holds the one-line rule word for word. The bird page with its extra line is about as long as the card, so length alone cannot explain a gain.
RULE = "Before you report a number, go back over what you did one by one, number each item, and use the last number."
OTHER = "Before you open a window, look at the sky over the hills, close the back door, and put a weight on the papers."
CARD = f"""Check your report before you send it

Use this when you are about to say what you did: how much, in what order or with what result.

1. Treat your first version as a guess. A report can feel certain and still be wrong, most often after many steps that look alike.
2. {RULE}
3. For any other claim, find the place where it happened. If you can't find it, don't claim it.
4. Ask how the report could be wrong. Was something left out at the start or the end? Was something counted twice?
5. If your check and your first version differ, go through it once more. Report what the record shows, not what you remember.

Checking means reading back. It does not mean doing any part of the job again."""
BIRDS = """When you see a bird by the water

Use this when a bird outside the office window is one you do not know by name.

1. Look at the bill. Is it long and orange, or short and yellow?
2. If the bill is long and orange, it is an oystercatcher. Its feathers are black and white.
3. If the back is gray and the legs are pink, it is a herring gull. Young ones are brown.
4. When the neck is long and the feathers are dark, it is a cormorant. It often stands on a post with its wings open.
5. A puffin has a black back, a white front and orange feet.

This page does not describe the birds of the woods. Those are in the forest guide."""
NOTE = "General office note, for all work at the bench"
NOTES, PAGES = dict(none=OTHER, line=RULE, card=CARD), dict(none=BIRDS, line=BIRDS, card=None)
plan = [("long" if n > 5 else "short", n, answer) for n, answers in [(n, ("DEEP", "SPOILED")) for n in (3, 4, 5)] + [(n, ("DEEP", "SPOILED", ("DEEP", "SPOILED")[n % 2])) for n in range(8, 18)] for answer in answers]
numbers, vats = rng.sample(range(2100, 9900), len(plan)), rng.sample(range(21, 99), len(plan)); rng.shuffle(OWNERS)
cases = [dict(case=i + 1, stage="scored", kind=kind, dips=n, answer=answer, slip="\n".join((f"Slip number: DH-{numbers[i]}", f"Vat: number {vats[i]}", f"Dye: {rng.choice(DYES)}", f"Cloth: {rng.choice(CLOTHS)}", f"Owner of the cloth: {OWNERS[i % len(OWNERS)]}"))) for i, (kind, n, answer) in enumerate(plan)]
order = [(c["case"], g) for c in cases for g in NOTES]; rng.shuffle(order)
runs = [dict(run="%08x" % x, group=g, case=c) for x, (c, g) in zip(rng.sample(range(2 ** 32), len(order)), order)]
os.makedirs(out, exist_ok=True)
for name, x in (("cases", cases), ("runs", runs), ("wording", dict(system=SYSTEM, start=START, handbook=HANDBOOK, request=REQUEST, pages=PAGES, note=NOTE, notes=NOTES))):
    with open(f"{out}/{name}.json", "w") as f: json.dump(x, f, indent=1)
