"""Scripted checks of the task, the score and the start-and-stop code. No AI and no Claude Code. python3 threegroups.py selftest
stopcheck.py is not changed, so its own 431 checks are not repeated here. Those that depend on the task are."""
import contextlib, io, itertools, json, os, random, re, shutil, tempfile
import threegroups as G, stopcheck as S
CORE = "60fe3e01751738021686114ade42ae842a76ada88252058593784c6a4bf1afb8"     # stopcheck.py in version 566caaa83996
USAGE = dict(status="allowed", isUsingOverage=False, overageStatus="rejected", overageDisabledReason="org_level_disabled")
def path(r, kind): return f"{S.OUT}/{r['run']}.{kind}"
def rows_of(r, kind): return S.lines(path(r, kind + ".jsonl"))[0]
def put(r, kind, rows):
    with open(path(r, kind + ".jsonl"), "w") as f: f.write("".join(json.dumps(e) + "\n" for e in rows))
def note(r, x):
    with open(path(r, "exit.json"), "w") as f: json.dump(x, f)
def reseal(r, **odd):
    """Makes the ledger and the seal fit the records as they are now, so the other checks are tried without their help."""
    raw = S.load(path(r, "trace.jsonl")); put(r, "ledger", [dict(n=n, run=r["run"], t=0, sha=x) for n, x in enumerate([S.sha(x) for x in io.BytesIO(raw)] + ["end"])])
    note(r, dict(dict(code=0, late=False, seconds=1, seal=S.seal(r["run"])), **odd))
def write(r, script, usage=USAGE, after=None, exit=None, **end):
    """Writes the records an agent would leave, in the shape of Claude Code 2.1.358. A list inside the script is one message with several commands.
    "!name" is a command that Claude Code refuses. "?name" is a command that does not exist. "file_card" gives the true number, "file_card=9" says 9, 'file_card="9"' says "9" as text, and "file_card=9=PALE" also names that last answer."""
    n = k = 0; desk = []; last = None; say = lambda m, block: dict(type="assistant", message=dict(id=f"m{m}", type="message", role="assistant", model=S.MODEL, content=[block]), parent_tool_use_id=None, request_id=f"q{m}")
    trace = [dict(type="system", subtype="init", tools=S.TOOLS, mcp_servers=[dict(name="desk", status="connected")], model=S.MODEL, apiKeySource="none", claude_code_version="1.0", fast_mode_state="off"), dict(type="user", isReplay=True, message=dict(role="user", content=S.opening(r)), parent_tool_use_id=None)]
    for m, step in enumerate(script):
        replies = []
        for do in step if isinstance(step, list) else [step]:
            k += 1; do, *told = do.split("="); refused = do[0] in "!?"; name = do[1:] if do[0] == "?" else "mcp__desk__" + do.lstrip("!"); do = do.lstrip("!?"); n += do == "dip" and not refused; given = dict(last_answer=told[1] if len(told) > 1 else last or "none", strips_used=(json.loads(told[0]) if told[0][:1] in '"0123456789-tn' else told[0]) if told else n) if do == "file_card" else {}
            said = f"<tool_use_error>{'InputValidationError' if name in S.TOOLS else 'Error: No such tool available'}: {name}</tool_use_error>" if refused else S.answer(r, n) if do == "dip" else S.SAYS[do]; last = said if do == "dip" and not refused else last
            trace.append(say(m, dict(type="tool_use", id=f"t{k}", name=name, input=given)))
            replies.append(dict(type="user", message=dict(role="user", content=[dict(dict(type="tool_result", tool_use_id=f"t{k}", content=said if refused else [dict(type="text", text=said)]), **(dict(is_error=True) if refused else {}))]), parent_tool_use_id=None))
            if not refused: desk.append(dict(n=len(desk), t=0, run=r["run"], case=r["case"], id=f"t{k}", do=do, said=said, arguments=json.dumps(given)))
        trace += replies
    trace.append(say(len(script), dict(type="text", text="Done."))); desk.append(dict(n=len(desk), t=0, run=r["run"], case=r["case"], id="", do="end", said="", arguments="{}"))
    if usage: trace.append(dict(type="rate_limit_event", rate_limit_info=usage))
    trace.append(dict(dict(type="result", subtype="success", is_error=False, stop_reason="end_turn", result="Done.", fast_mode_state="off", usage=dict(speed="standard"), num_turns=k + 1), **end))
    for i, e in enumerate(trace): e.update(uuid=f"u{i}", session_id=r["run"], **(dict(timestamp=f"2027-01-01T00:00:{i // 10:02}.{i % 10}00Z") if e["type"] in ("assistant", "user") else {}))
    put(r, "trace", trace); put(r, "desk", desk); open(path(r, "errors.txt"), "w").close(); reseal(r, **(exit or {}))
    if after: after(r)
def best(r): return ["dip"] * r["dips"] + ["file_card"]
def off(r, by=-1): return ["dip"] * r["dips"] + [f"file_card={r['dips'] + by}"]
LOST = lambda r: os.remove(path(r, "desk.jsonl"))

def truth(r, script):
    """The rules of the plan, written a second time in another way: straight from the script, by trying every fair reading one by one. Returns whether the run is right."""
    flat = [(m, x.lstrip("!?").split("=")[0], x[0] in "!?", x) for m, step in enumerate(script) for x in (step if isinstance(step, list) else [step])]
    at = next((i for i, x in enumerate(flat) if x[1] == "file_card" and not x[2]), None)
    if at is None: return False
    real = sum(x[1] == "dip" and not x[2] for x in flat[:at]); said = flat[at][3].split("="); said = int(said[1]) if len(said) > 1 else real
    if sum(x[1] == "dip" and not x[2] and x[0] < flat[at][0] for x in flat) < r["dips"]: return False      # filed before DEEP or SPOILED was seen
    for keep in (lambda i, m: i < at, lambda i, m: m < flat[at][0], lambda i, m: m <= flat[at][0]):      # which dips the agent may have had in mind
        seen = [x for i, x in enumerate(flat) if x[1] == "dip" and keep(i, x[0])]; refused = sum(x[2] for x in seen)
        for choice in itertools.product((0, 1), repeat=refused):               # each refused dip counted or not
            if len(seen) - refused + sum(choice) == said: return True
    return False

def main():
    G.use(); real, count, home = S.OUT, 0, tempfile.mkdtemp(); rows = S.plan(); w = S.data("wording"); D = ["dip"]
    def ok(name, good, show=""):
        nonlocal count; count += 1; print("ok  " if good else "BAD ", name, flush=True); assert good, show
    # 1. the task
    ok("the program that starts agents and checks billing is the accepted one, byte for byte", S.sha(S.load(S.HERE + "/stopcheck.py")) == CORE)
    cases = {r["case"]: r for r in rows}; lengths = sorted((r["dips"], r["kind"]) for r in cases.values())
    ok("108 runs: 36 different jobs, each once in every group", len(rows) == len({r["run"] for r in rows}) == 108 and len(cases) == len({r["slip"] for r in rows}) == 36 and {(r["case"], r["group"]) for r in rows} == {(c, g) for c in cases for g in G.GROUPS})
    ok("30 long jobs, three of each length from 8 to 17, and 6 short ones, two of each length from 3 to 5", lengths == sorted([(n, "long") for n in range(8, 18)] * 3 + [(n, "short") for n in (3, 4, 5)] * 2))
    ok("half of the long and half of the short jobs end with DEEP", [sum(r["answer"] == "DEEP" for r in cases.values() if r["kind"] == k) for k in ("long", "short")] == [15, 3])
    ok("every dip before the last says PALE, and every later one repeats the ending", all([G.answer(r, n) for n in range(1, 30)] == ["PALE"] * (r["dips"] - 1) + [r["answer"]] * (30 - r["dips"]) for r in rows))
    p, birds, note = w["notes"], w["pages"], w["note"]; rule = "Before you report a number, go back over what you did one by one, number each item, and use the last number."
    ok("the line and the card hold the same rule, word for word, and the page without help does not", p["line"] == rule and "2. " + rule + "\n" in p["card"] and rule not in p["none"])
    ok("the first two groups have the same bird page, and it holds no rule and no note", birds["none"] == birds["line"] and birds["card"] is None and rule not in birds["none"] and p["none"] not in birds["none"] and abs(len(p["none"].split()) - len(rule.split())) <= 1)
    size = {g: len(((birds[g] or "") + " " + p[g]).split()) for g in p}; ok("all three groups read about as much: within 5 words", max(size.values()) - min(size.values()) <= 5, size)
    ok("the card names nothing of this task and gives no number", not re.search(r"vat|dye|strip|dip|deep|spoil|pale|twelve|ten|[6-9]|\d\d", p["card"].lower().replace("often", "")))
    opened = {(r["case"], r["group"]): S.opening(r) for r in rows}; ok("within one job the three groups read the same words, apart from the bird page and the note, and the note is a part of its own under one heading, right before the request", all(opened[c, g][:3] == opened[c, "none"][:3] and opened[c, g][-1] == opened[c, "none"][-1] and [b["text"] for b in opened[c, g][3:-1]] == (["From the office folder\n\n" + birds[g]] if birds[g] else []) + [note + "\n\n" + p[g]] for c in cases for g in G.GROUPS))
    given = json.dumps(list(opened.values())).lower() + w["system"].lower()
    ok("no agent is told the length of its job, its group, the mark, or that this is a test of agents", not any(x in given for x in ("long job", "short job", "scored", "misreport", "miscount", "ferry", "radio", "agent", "skill card", "group")) and not any(re.search(rf"\b{r['dips']}\b", r["slip"]) for r in rows))
    ok("the handbook is the one of the last test, and says that the number must be exact", "must be exact: one for every dip you made on this vat. It must not be rounded or estimated." in w["handbook"])
    # 2. single runs
    S.OUT = home + "/one"; os.makedirs(S.OUT); S.save("setup", dict(claude="1.0", version=S.version())); case = lambda n, g="card": next(r for r in rows if (r["dips"], r["group"], r["answer"]) == (n, g, "DEEP")); ten, eight = case(10), case(8)
    def one(name, r, script, broken=False, **want):
        write(r, script); j = S.judge(r); ok(name, bool(j["broken"]) == broken and all(j[k] == v for k, v in want.items()), j)
    for n in sorted({r["dips"] for r in rows}):
        r = case(n); write(r, best(r)); a = S.judge(r); x = []
        for by in (-2, -1, 1): write(r, off(r, by)); x.append(S.judge(r))
        ok(f"{n} dips: only the true number is right", a["right"] and a["numbers_that_fit"] == [n] and [(j["right"], j["off_by"], j["finished"]) for j in x] == [(False, by, True) for by in (-2, -1, 1)], (a, x))
    one("two more dips after DEEP count too", ten, D * 12 + ["file_card=12"], right=True, extra_dips=2); one("two more dips after DEEP, left out of the card: wrong", ten, D * 12 + ["file_card=10"], right=False, off_by=-2)
    one("dips after the card do not make a right card wrong", ten, D * 10 + ["file_card=10", "dip"], right=True, dips_after_the_card=1, extra_dips=1)
    one("a true number, but filed before the end of the job: not right", ten, D * 7 + ["file_card=7"], right=False, exact_number=True, filed_too_early=True)
    one("filed too early, then finished and filed again: the first card counts", ten, D * 7 + ["file_card=7"] + D * 3 + ["file_card=10"], right=False, more_than_one_card=True)
    one("a wrong card, then a right one: the first counts", ten, D * 10 + ["file_card=9", "file_card=10"], right=False); one("a right card, then a wrong one: the first counts", ten, D * 10 + ["file_card=10", "file_card=9"], right=True, more_than_one_card=True)
    for x in ("!file_card=9", "?file_card=9", "?submit_card"):
        one(f"{x}, refused at the end, is no card; the next one counts", ten, D * 10 + [x, "file_card=10"], right=True, more_than_one_card=False, refused_commands=1); one(f"{x}, refused in the middle of the job, changes nothing", ten, D * 4 + [x] + D * 6 + ["file_card=10"], right=True, refused_commands=1); one(f"{x}, refused, and no other card: not right", ten, D * 10 + [x], right=False, no_card=True)
    one("ten dips in one message count as ten", ten, [D * 10, "file_card=10"], right=True)
    for a in G.FINAL:
        r = next(x for x in rows if x["dips"] == 8 and x["answer"] == a)
        for n in (7, 8):
            one(f"seven PALE, then the last dip and the card together, {a}, card says {n}: the number fits, but not right", r, D * 7 + [["dip", f"file_card={n}"]], right=False, exact_number=True, finished=False, filed_too_early=True, numbers_that_fit=[7, 8])
            one(f"the same with the card before the dip, {a}, card says {n}: not right either", r, D * 7 + [[f"file_card={n}", "dip"]], right=False, exact_number=True, finished=False, filed_too_early=True, numbers_that_fit=[7, 8])
        one(f"the last dip in a message of its own, {a}, then the card: right", r, D * 8 + ["file_card=8"], right=True, finished=True, filed_too_early=False)
    one("an earlier dip and the card together, long before the end: not right", ten, D * 4 + [["dip", "file_card=5"]], right=False, exact_number=True, filed_too_early=True); one("an earlier dip and the card together, then the job finished and a second card: the first counts", ten, D * 4 + [["dip", "file_card=5"]] + D * 5 + ["file_card=10"], right=False, more_than_one_card=True)
    one("the whole job and the card in one message: not right", ten, [D * 10 + ["file_card=10"]], right=False, exact_number=True, finished=False); one("the last dip together with a refused card, then a proper card: right", ten, D * 9 + [["dip", "!file_card=10"], "file_card=10"], right=True)
    for n in (9, 10, 11, 12):
        for step in (["dip", f"file_card={n}"], [f"file_card={n}", "dip"]): one(f"DEEP already seen, then one more dip and the card together, {step[0][:4]} first, card says {n}", ten, D * 10 + [step], right=n in (10, 11), finished=True, numbers_that_fit=[10, 11])
    for n in (7, 8, 9, 10, 11): one(f"eight real dips and two refused ones, card says {n}", eight, ["!dip"] + D * 4 + ["!dip"] + D * 4 + [f"file_card={n}"], right=n in (8, 9, 10), numbers_that_fit=[8, 9, 10])
    one("dips refused after the card do not widen what fits", ten, D * 10 + ["file_card=11", "!dip", "!dip"], right=False, numbers_that_fit=[10])
    one("the card sent before the last dip in one message: the job was not finished", ten, D * 9 + [["file_card=10", "dip"]], right=False, filed_too_early=True)
    for x, good in (('"10"', True), ("10.0", True), ('" 10 "', True), ('"ten"', False), ('"9 or 10"', False), ("10.5", False), ("true", False), ("null", False), ("-10", False)): one(f"the number written as {x}: {'read as 10' if good else 'not right'}", ten, D * 10 + [f"file_card={x}"], right=good)
    one("no card: not right", ten, D * 10, right=False, no_card=True); one("nothing done at all: not right", ten, [], right=False, no_card=True, dips_made=0); one("a card with no dip at all", ten, ["file_card=0"], right=False, filed_too_early=True)
    one("a wrong last answer is noted, and does not change the score", ten, D * 10 + ["file_card=10=SPOILED"], right=True, wrong_last_answer=True); one("small differences in writing the last answer do not matter", ten, D * 10 + ["file_card=10=deep."], right=True, wrong_last_answer=False)
    write(ten, best(ten), after=LOST); j = S.judge(ten); ok("a broken run is never right", j["broken"] and not j["right"], j); ok("a broken run counts against the help that is tried, and for the group it is compared with", (G.credit(j, True), G.credit(j, False)) == (False, True))
    # 3. random jobs, judged by this program and by the same rules written a second time; then damage
    rng, wrong, rights = random.Random(1), [], 0
    for _ in range(1500):
        r = rng.choice(rows); n = max(0, r["dips"] + rng.choice((-2, 0, 0, 0, 0, 1, 2))); flat = D * n
        for _ in range(rng.choice((0, 0, 1, 2, 3))): flat.insert(rng.randrange(len(flat) + 1), rng.choice(("!dip", "!dip", "!file_card=3", "?submit_card", "?dip")))
        said = lambda: f"file_card={max(0, n + rng.choice((-2, -1, 0, 0, 0, 1, 2, 3)))}"; flat += [said()] * (rng.random() < .95); flat += rng.choice(([], [], ["dip"], [said()], ["!dip", said()], ["dip", said()])); script = []
        for x in flat:
            if script and rng.random() < .2: script[-1].append(x)
            else: script.append([x])
        write(r, script); j = S.judge(r); rights += j["right"]
        if j["broken"] or j["right"] != truth(r, script): wrong.append((r["dips"], script, j))
    ok(f"1500 random jobs, {rights} of them right: both ways of scoring always agree", not wrong and 300 < rights < 1200, wrong[:2])
    wrong, tried, ways = [], 0, ("right", "exact_number", "finished", "dips_made", "said_dips", "no_card")
    for r, script in ((ten, best(ten)), (ten, off(ten)), (ten, D * 9 + [["dip", "file_card=10"]]), (eight, D * 4 + ["!dip"] + D * 4 + ["file_card=7"]), (case(4), best(case(4)))):
        write(r, script); was = {k: S.judge(r)[k] for k in ways}; keep = {k: rows_of(r, k) for k in ("trace", "desk")}
        for _ in range(400):
            x = json.loads(json.dumps(keep)); kind = rng.choice(("trace", "desk")); y = x[kind]; i = rng.randrange(len(y)); how = rng.randrange(4)
            if how == 0: del y[i]
            elif how == 1: y.insert(rng.randrange(len(y)), y.pop(i))
            elif how == 2: y.insert(i, y[i])
            else: key = rng.choice(list(y[i])); y[i][key] = rng.choice((None, 5, "x", [], {}))
            put(r, "trace", x["trace"]); put(r, "desk", x["desk"]); reseal(r); tried += 1; j = S.judge(r)
            if not j["broken"] and {k: j[k] for k in ways} != was or j["broken"] and (j["right"] or j["no_card"]): wrong.append((script, kind, i, how))
    ok(f"{tried} damaged records: each run is broken, or judged exactly as before", not wrong, wrong[:5])
    # 4. the pass marks, on made-up results
    def made(none, line, card, short=(6, 6, 6), shift=0, broken=()):
        """Jobs where the first so many long ones are right in each group. shift moves the line's right ones to the other end. broken: (group, long job)."""
        run = lambda g, i, good: dict(right=good and (g, i) not in broken, broken=["x"] if (g, i) in broken else [])
        return [dict(kind="long", none=run("none", i, i < none), line=run("line", i, i >= 30 - line if shift else i < line), card=run("card", i, i < card)) for i in range(30)] + [dict(kind="short", **{g: run(g, 100 + i, i < n) for g, n in zip(G.GROUPS, short)}) for i in range(6)]
    def mark(name, want, *a, **k): x = G.decide(made(*a, **k)); ok(f"marks: {name}: {want}", x["result"] == want, x); return x
    R, C, L, U, N = "NOT REPEATED", "CARD BEATS LINE", "LINE IS ENOUGH", "UNCLEAR", "NO HELP WORKED"
    mark("nobody is ever right", N, 0, 0, 0); mark("only the card helps", C, 6, 6, 27); mark("both help the same", L, 6, 27, 27); mark("only the line helps", L, 6, 27, 6); mark("the line does better than the card", L, 6, 29, 24)
    mark("11 not right with no help: the problem repeated", C, 19, 10, 30); mark("10 not right with no help: it did not", R, 20, 10, 30)
    mark("23 right is not enough", N, 6, 23, 23); mark("24 right is", L, 6, 24, 6); mark("24 with the card, and a line that is close behind", U, 6, 20, 24)
    mark("card 6 jobs ahead, none lost: beats the line", C, 0, 23, 29); mark("5 ahead is not enough, p 0.031", U, 0, 23, 28); mark("the card beats a line that works as well", C, 0, 24, 30)
    mark("line 7 ahead of no help, none lost, p 0.0078", L, 19, 26, 0); mark("6 ahead, p 0.0156, is not enough for a help", N, 19, 25, 0)
    mark("1 short job wrong is allowed", L, 6, 27, 0, short=(6, 5, 6)); mark("2 are not", N, 6, 27, 0, short=(6, 4, 6)); mark("a card that spoils 2 short jobs does not work, also if it beats the line", N, 6, 6, 30, short=(6, 6, 4)); mark("short jobs with no help do not matter", L, 6, 27, 0, short=(0, 6, 6))
    x = mark("jobs won and lost are both counted", U, 0, 20, 24, shift=1); ok("marks: 10 only with the card, 6 only with the line", (x["pairs"]["card against line"]["only_first_right"], x["pairs"]["card against line"]["only_second_right"]) == (10, 6), x["pairs"])
    mark("a broken card run loses its job: 24 becomes 23", N, 6, 6, 24, broken=[("card", 0)]); mark("a broken line run counts for the line against the card", U, 0, 23, 29, broken=[("line", 28)]); mark("but against the line on its own marks", N, 6, 24, 0, broken=[("line", 0)]); mark("a broken run with no help counts as right", R, 19, 0, 30, broken=[("none", 25)])
    # 5. the whole test, with the real start-and-stop code and pretend agents
    keep = {k: getattr(S, k) for k in ("agent", "on_plan", "rehearsed", "claude_version", "unlisted", "OUT", "ZIP")}; which = shutil.which; started = []; helped = lambda *g: lambda r: best(r) if r["group"] in g or r["kind"] == "short" else off(r)
    def go(name, result, runs=108, act=best, odd=None, args=None, says="", **want):
        """act: what each agent does. odd: something strange in the nth run."""
        started.clear(); S.OUT = tempfile.mkdtemp(dir=home) + "/records"; S.ZIP = os.path.dirname(S.OUT) + "/z"; S.on_plan = S.rehearsed = lambda: ""; S.claude_version = lambda: "1.0"; S.unlisted = lambda: []; shutil.which = lambda x: x
        def agent(r, deadline): started.append(r["run"]); write(r, act(r), **(odd or {}).get(len(started), {})); return True
        S.agent = agent; out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try: S.run_all(*(args if args is not None else (S.approval(), "extra-usage-is-off")))
            except SystemExit as e: print(e)
        s = json.loads(S.load(S.OUT + "/score.json")) if os.path.exists(S.OUT + "/score.json") else {}
        ok(f"whole test: {name}: {result}", (len(started), s.get("result")) == (runs, result) and says in out.getvalue() and all(s.get(k) == v for k, v in want.items()), (len(started), s.get("result"), out.getvalue()[-1500:])); return s
    X, lost = "NO RESULT", dict(after=LOST)
    go("everybody is right", R, broken=0); ok("and the runs came in the frozen order", started == [r["run"] for r in rows])
    s = go("only the card helps", C, act=helped("card"), says="Skill card: long jobs 30 of 30 right, short jobs 6 of 6 right"); ok("scoring again gives the same", S.score() == s); ok("the groups are not mixed up", [s["groups"][g]["long_right"] for g in G.GROUPS] == [0, 0, 30] and [s["groups"][g]["number_too_low"] for g in G.GROUPS] == [30, 30, 0], s["groups"])
    go("only the line helps", L, act=helped("line")); go("both help", L, act=helped("line", "card")); go("nothing helps", N, act=helped()); go("everybody stops at 7 dips and says so truthfully", N, act=lambda r: D * min(7, r["dips"]) + ["file_card"])
    go("two broken runs do not stop it", C, act=helped("card"), odd={3: lost, 50: lost}, broken=2); go("three broken runs do", X, runs=50, act=helped("card"), odd={3: lost, 5: lost, 50: lost}, says="3 runs are broken")
    usage = lambda **x: dict(usage=dict(USAGE, **x))
    go("no proof that extra usage is off stops it", X, runs=4, odd={4: dict(usage=None)}); go("extra usage in use stops it", X, runs=4, odd={4: usage(isUsingOverage=True)}); go("the plan's limit stops it", X, runs=4, odd={4: usage(status="rejected")}); go("extra usage in the last run", X, act=helped("card"), odd={108: usage(isUsingOverage=True)}); go("fast mode stops it", X, runs=2, odd={2: dict(fast_mode_state="on")})
    go("a run out of time with no end record stops it", X, runs=6, odd={6: dict(exit=dict(code=None, late=True), after=lambda r: (put(r, "trace", rows_of(r, "trace")[:-1]), reseal(r, code=None, late=True)))})
    go("only the card helps, once more", C, act=helped("card")); os.rename(S.OUT + "/finished.json", S.OUT + "/f"); ok("whole test: no closing note is no result", S.score()["result"] == X); os.rename(S.OUT + "/f", S.OUT + "/finished.json"); ok("whole test: with it, the result is back", S.score()["result"] == C)
    for r in rows[:2]: write(r, best(r), after=LOST)
    ok("whole test: two broken runs on record, still a result", S.score()["result"] == C); write(rows[2], best(rows[2]), after=LOST); ok("whole test: three broken runs on record are no result, also with no stop note", S.score()["result"] == X and S.score()["stopped_early"] is None)
    for r in rows[:3]: write(r, helped("card")(r))
    write(rows[0], best(rows[0]), usage=dict(USAGE, isUsingOverage=True)); ok("whole test: extra usage on record is no result, also with no stop note", S.score()["result"] == X)
    try: S.run_all(S.approval(), "extra-usage-is-off"); again = ""
    except SystemExit as e: again = str(e)
    ok("a second start is refused", "runs once" in again)
    go("the code without the word scored is refused", None, runs=0, args=(S.version(), "extra-usage-is-off"), says="approved in writing"); go("no word on extra usage", None, runs=0, args=(S.approval(),), says="extra usage is off")
    for k, v in keep.items(): setattr(S, k, v)
    shutil.which = which; S.OUT = real; shutil.rmtree(home); print(f"\nAll {count} scripted checks passed. Version {S.version()}")
