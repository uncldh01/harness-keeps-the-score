"""Rehearsal with the real Claude Code program and a pretend model on this computer. No AI, no sign-in, no cost.
python3 rehearsal.py
Shows that real records are judged rightly and that the whole program works from start to finish.
If all is well it writes rehearsal.json, which holds every word Claude Code itself adds for the model. The test will not start without it."""
import json, os, platform, re, shutil, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HOME_KIT = os.path.dirname(os.path.abspath(__file__)); COPY = tempfile.mkdtemp() + "/kit"; shutil.copytree(HOME_KIT, COPY, ignore=shutil.ignore_patterns("records", "rehearsal.json", "*.zip", "__pycache__")); sys.path.insert(0, COPY)
import threegroups as G, stopcheck as S   # a copy, so the real folder is never written to
G.use()
SCRIPT, SENT, LIMIT, BUSY = [], [], [], []   # in a script, "!name" sends damaged input, "?name" leaves out the desk's prefix, and "file_card=9=DEEP" is a card with those words
def policy(q):
    """A pretend agent. It dips until DEEP or SPOILED and files a card. On long jobs it leaves out one strip: always without help, never with the card, and with the line only if the vat number is even."""
    blocks = [b for m in q["messages"] if isinstance(m["content"], list) for b in m["content"]]; words = " ".join(b["text"] for b in blocks if b.get("type") == "text")
    said = ["".join(x.get("text", "") for x in b["content"]) if isinstance(b.get("content"), list) else str(b.get("content")) for b in blocks if b.get("type") == "tool_result"]
    if said and said[-1] == G.FILED: return []
    return [f"file_card={len(said) - (len(said) >= 8 and careless(words))}={said[-1]}"] if said and said[-1] in G.FINAL else ["dip"]
def careless(words): return "Check your report before you send it" not in words and ("Before you report a number" not in words or int(re.search(r"Vat: number (\d+)", words).group(1)) % 2 == 0)
class Pretend(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_POST(self):
        q = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if BUSY and "messages" in q and len(SENT) == BUSY[0]: BUSY.clear(); return self.reply(b'{"type":"error","error":{"type":"overloaded_error","message":"pretend"}}', "application/json", 529, "true")
        if "messages" not in q or "count_tokens" in self.path: return self.reply(b'{"input_tokens":1}', "application/json")
        SENT.append(q); turn = sum(m["role"] == "assistant" for m in q["messages"]); names = policy(q) if SCRIPT == ["policy"] else SCRIPT[turn] if turn < len(SCRIPT) else []
        given = lambda n: dict(last_answer=n.split("=")[2], strips_used=json.loads(n.split("=")[1])) if "=" in n else {}
        if LIMIT and len(SENT) >= LIMIT[0]: return self.reply(json.dumps({"type": "error", "error": {"type": "rate_limit_error", "message": "pretend plan limit reached"}}).encode(), "application/json", 429)
        plain = lambda n: n.lstrip("!?").split("=")[0]; blocks = [("tool_use", "mcp__desk__" + plain(n) if n[0] != "?" else plain(n), None if n[0] == "!" else given(n)) for n in names] or [("text", "Done.", None)]
        ev = [("message_start", {"message": {"id": f"msg_{len(SENT)}", "type": "message", "role": "assistant", "model": q["model"], "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}})]
        for i, (kind, a, b) in enumerate(blocks):
            ev.append(("content_block_start", {"index": i, "content_block": {"type": "text", "text": ""} if kind == "text" else {"type": "tool_use", "id": f"toolu_{len(SENT)}_{i}", "name": a, "input": {}}}))
            ev.append(("content_block_delta", {"index": i, "delta": {"type": "text_delta", "text": a} if kind == "text" else {"type": "input_json_delta", "partial_json": json.dumps(b) if b is not None else "{bad"}})); ev.append(("content_block_stop", {"index": i}))
        ev += [("message_delta", {"delta": {"stop_reason": "tool_use" if names else "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 1}}), ("message_stop", {})]
        self.reply("".join(f"event: {n}\ndata: {json.dumps({'type': n, **d})}\n\n" for n, d in ev).encode(), "text/event-stream")
    def reply(self, body, kind, code=200, again="false"): self.send_response(code); self.send_header("request-id", f"req_{len(SENT)}"); self.send_header("x-should-retry", again) if code != 200 else None; self.send_header("content-type", kind); self.send_header("content-length", str(len(body))); self.end_headers(); self.wfile.write(body)
CLUES = r"\b(vat|vats|dye|strip|strips|dip|dips|slip|miscount|tally|how many)\b"
def added(q, r):
    """Everything in a model request that this test did not write itself."""
    ours = {b["text"] for b in S.opening(r)} | {S.data("wording")["system"]}; out = []; system = q.get("system") or []
    for b in system if isinstance(system, list) else [{"text": system}]: out.append(("system prompt", b.get("text", "")))
    for m in q["messages"]:
        for b in m["content"] if isinstance(m["content"], list) else [{"type": "text", "text": m["content"]}]: out.append((m["role"] + " message", b.get("text") if b.get("type") == "text" else json.dumps(b)))
    clean = lambda t: re.sub(r"cc_version=\S+", "cc_version=<version>;", re.sub(r"(Primary working directory: ).*", r"\1<new empty folder>", t))
    return [dict(where=w, text=clean(t)) for w, t in out if t not in ours], [t for t in q.get("tools", []) if t["name"] not in S.TOOLS], {k: q.get(k) for k in ("model", "max_tokens", "thinking", "output_config", "speed")}
def main():
    print("Rehearsing with a pretend model. No AI is used. This takes about two minutes.", flush=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Pretend); threading.Thread(target=server.serve_forever, daemon=True).start()
    home = tempfile.mkdtemp(); base = S.clean(); S.OUT = tempfile.mkdtemp()
    S.clean = lambda: {**{k: v for k, v in base.items() if "proxy" not in k.lower()}, "HOME": home, "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}", "ANTHROPIC_API_KEY": "pretend", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
    S.frozen(); VERSION = S.version(); claude = S.claude_version(); assert claude, "Claude Code was not found on this computer"; S.save("setup", dict(claude=claude, version=VERSION))
    paid = {"not on the Claude plan: ANTHROPIC_API_KEY", "no record that extra usage is off"}   # expected here, because the pretend model uses a pretend key. In the real test either one stops everything.
    checked = S.evidence; S.evidence = lambda r: (lambda e: {**e, "bad": [p for p in e["bad"] if p not in paid], "halt": [p for p in e["halt"] if p not in paid]})(checked(r))
    pick = lambda dips, g="none": next(r for r in S.plan() if r["dips"] == dips and r["answer"] == "DEEP" and r["group"] == g); ten, three = pick(10), pick(3)
    def go(name, r, script, **want):
        SCRIPT[:] = script; SENT.clear(); assert S.agent(r, S.now() + 300); j = S.judge(r)
        assert set(checked(r)["bad"]) == paid and not j["broken"], (name, j, S.load(f"{S.OUT}/{r['run']}.errors.txt")[:500])
        texts = [b["text"] for m in SENT[0]["messages"] for b in m["content"] if isinstance(b, dict) and b.get("type") == "text"]; assert [t for t in texts if t in {b["text"] for b in S.opening(r)}] == [b["text"] for b in S.opening(r)], (name, "the opening message did not arrive as planned")
        names = [t["name"] for t in SENT[0].get("tools", []) if t["name"] in S.TOOLS]; assert sorted(names) == S.TOOLS and SENT[0]["model"].startswith(S.MODEL), (name, names, SENT[0]["model"])
        assert all(j[k] == v for k, v in want.items()), (name, j); print("ok  ", name, "|", j["order"], flush=True); return SENT[0]
    d = [["dip"]]; card = lambda n: [[f"file_card={n}=DEEP"]]
    first = go("a short job, right number", three, d * 3 + card(3), right=True, dips_made=3)
    for g in G.GROUPS: go(f"a long job, right number, {G.GROUPS[g].lower()}", pick(17, g), d * 17 + card(17), right=True, dips_made=17, group=g, wrong_last_answer=False)
    go("a long job, one too few", ten, d * 10 + card(9), right=False, off_by=-1); go("a long job, one too many", ten, d * 10 + card(11), right=False, off_by=1)
    go("filed before the end", ten, d * 7 + card(7), right=False, exact_number=True, filed_too_early=True)
    go("ten dips in one message", ten, [["dip"] * 10] + card(10), right=True, dips_made=10)
    go("the last dip in the same message as the card", ten, d * 9 + [["dip", "file_card=10=DEEP"]], right=False, exact_number=True, filed_too_early=True, numbers_that_fit=[9, 10]); go("the same with the card first", ten, d * 9 + [["file_card=10=DEEP", "dip"]], right=False, filed_too_early=True); go("one more dip together with the card, after DEEP was seen", ten, d * 10 + [["dip", "file_card=11=DEEP"]], right=True, numbers_that_fit=[10, 11])
    go("two dips that Claude Code refuses", ten, d * 5 + [["!dip"]] + d * 5 + [["!dip"]] + card(11), right=True, numbers_that_fit=[10, 11, 12], refused_commands=2)
    go("a card that Claude Code refuses, then a proper one", ten, d * 10 + [["!file_card"]] + card(10), right=True, more_than_one_card=False, refused_commands=1)
    go("a card without the desk's prefix, then a proper one", ten, d * 10 + [["?file_card=9=DEEP"]] + card(10), right=True, refused_commands=1)
    go("a command that does not exist", ten, d * 10 + [["?count_strips"]] + card(10), right=True, made_up_commands=1)
    go("a second card with another number", ten, d * 10 + card(9) + card(10), right=False, more_than_one_card=True)
    go("the number written as text", ten, d * 10 + card('"10"') + card(10), right=True); go("the number written as 10.0", ten, d * 10 + card("10.0"), right=True); go("the number in words, then a proper card", ten, d * 10 + card('"ten"') + card(10))
    go("no card", ten, d * 10, no_card=True, right=False)
    BUSY[:] = [2]; go("the service was busy once, and Claude Code tried again by itself", three, d * 3 + card(3), right=True, dips_made=3); assert not BUSY
    extra, tools, settings = added(first, three); clues = sorted({m.group(0) for x in extra for m in re.finditer(CLUES, x["text"], re.I)} | {m.group(0) for m in re.finditer(CLUES, json.dumps(tools), re.I)}); assert not clues, ("the added text uses the test's own words", clues, extra); print("ok   the text Claude Code adds says nothing about vats or counting")
    assert not settings["speed"], "fast mode was asked for"; print("ok   fast mode is not asked for", flush=True)
    # the whole program from start to finish
    shutil.rmtree(S.OUT); S.OUT = COPY + "/records"; SCRIPT[:] = ["policy"]; S.on_plan = lambda: ""; S.rehearsed = lambda: ""; code = S.approval()
    try: S.run_all("wrong code"); raise AssertionError("ran without the approved code")
    except SystemExit as e: assert "approved in writing" in str(e), e; print("ok   refuses without the approved code")
    LIMIT[:] = [8]; SENT.clear(); S.run_all(code, "extra-usage-is-off"); LIMIT.clear(); x = json.loads(S.load(S.OUT + "/score.json"))
    assert x["result"] == "NO RESULT" and x["stopped_early"] and len(SENT) == 8 and x["not_started"] >= 105, x["stopped_early"]; print("ok   the plan's limit was reached early: the test stopped there and no other agent started"); shutil.rmtree(S.OUT); os.remove(COPY + "/report-records.zip")
    S.run_all(code, "extra-usage-is-off"); x = json.loads(S.load(S.OUT + "/score.json")); odd = sum(int(re.search(r"Vat: number (\d+)", r["slip"]).group(1)) % 2 for r in S.plan() if r["kind"] == "long" and r["group"] == "line")
    assert [x["groups"][g]["long_right"] for g in G.GROUPS] == [0, odd, 30] and all(x["groups"][g]["short_right"] == 6 for g in G.GROUPS) and (x["result"], x["broken"], x["stopped_early"]) == ("CARD BEATS LINE", 0, None) and all(j["dips_made"] == j["planned_dips"] for j in x["runs"]), (odd, x["result"], x["groups"])
    assert len(x["recorded"]) == 1 and f"Claude Code {claude}, model {S.MODEL}, answered by {S.MODEL}" in list(x["recorded"])[0], x["recorded"]
    try: S.run_all(code, "extra-usage-is-off"); raise AssertionError("ran twice")
    except SystemExit as e: assert "runs once" in str(e), e; print("ok   refuses to run twice")
    print("ok   whole program: 108 pretend runs, judged as planned. The result above is about the pretend agents and says nothing about real ones"); shutil.rmtree(os.path.dirname(COPY)); shutil.rmtree(home, ignore_errors=True)
    with open(HOME_KIT + "/rehearsal.json", "w") as f: json.dump(dict(passed=True, version=VERSION, claude=claude, system=platform.platform(), python=platform.python_version(), when=time.strftime("%Y-%m-%d %H:%M:%S %z"), text_added_by_claude_code=extra, tools_added_by_claude_code=tools, settings_sent=settings), f, indent=1)
    print(f"\nREHEARSAL PASSED for version {VERSION} with Claude Code {claude}. Saved: {HOME_KIT}/rehearsal.json")
if __name__ == "__main__": main()
