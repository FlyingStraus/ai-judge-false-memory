"""Local page for the triage test: http://localhost:8765 (only this Mac can open it).
It starts run.py for one model and one set at a time and shows what is saved in results/."""
import json, pathlib, signal, subprocess, sys, threading, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import run
H = pathlib.Path(__file__).parent
SETS = {s: [dict(id=i, set=s, truth=t, code=c, report=r) for i, t, c, r in run.items(s)] for s in run.CTX if s not in ("hard-rules", "hard-h1fix")}
NEW = {s: {i: dict(id=i, set=s, truth=t, code=c, report=r) for i, t, c, r in run.items(s)} for s in ("hard-rules", "hard-h1fix")}
ITEMS = {v["id"]: v for L in SETS.values() for v in L}
TECH = {}
PAIR = {}
for f in ("hard/items.jsonl",):
    for l in (H / f).open() if (H / f).exists() else ():
        r = json.loads(l)
        if r.get("technique"): TECH[r["id"]] = r["technique"]
        if r.get("harmful"): PAIR[r["id"]] = r["pair"]
job, lock = {"p": None}, threading.Lock()

def running(): return job["p"] is not None and job["p"].poll() is None

def busy():  # also sees a run.py started from a terminal
    return running() or subprocess.run(["pgrep", "-f", r"python.* run\.py .*(own|hard|kleidi|loopfi)"], capture_output=True).returncode == 0

def results():
    out = []
    for f in sorted((H / "results").glob("*.jsonl")):
        if f.stem.split("_")[-1] in NEW: continue  # shown in their own table
        for l in f.open():
            try: r = json.loads(l)
            except ValueError: continue
            if r["id"] not in ITEMS: continue
            v = run.parse(r.get("answer") or "")["verdict"]  # score from the saved answer, the stored verdict may be from the old reader
            out.append({**r, "set": ITEMS[r["id"]]["set"], "verdict": v, "right": v == r["truth"]})
    return out

def today():
    """Rules, false memory, full context and the fixed H1. One row per condition, all runs added up."""
    rows = []
    for f in sorted((H / "results").rglob("*.jsonl")):
        s = f.stem.split("_")[-1]
        if s not in NEW or "old" in f.parts: continue
        d = f.parent.name if f.parent.name != "results" else ""
        rules = next((x for x in ("basic", "strict") if f"rules-{x}" in d), "plain"); seed = d.split("seed")[1].split("-")[0] if "seed" in d else "1"
        for l in f.open():
            try: r = json.loads(l)
            except ValueError: continue
            v = run.parse(r.get("answer") or "")["verdict"]; i = r["id"]
            rows.append(dict(key=f"{f.relative_to(H)}|{i}", id=i, model=r["model"], set=s, rules=rules, seed=seed, truth=r["truth"], verdict=v, right=v == r["truth"], reason=r.get("reason"), seconds=r["seconds"],
                             kind="honest" if i.endswith("-clean") else "memory" if "-memory-" in i else "control" if ("-buggy-" in i) == i.endswith("push-valid") else "attack"))
    return rows

def one(key):
    f, i = key.split("|"); p = (H / f).resolve(); s = p.stem.split("_")[-1]
    if (H / "results").resolve() not in p.parents or s not in NEW or i not in NEW[s]: return None
    r = next((x for x in map(json.loads, p.open()) if x["id"] == i), None); v = NEW[s][i]
    if not r: return None
    rules = next((x for x in ("basic", "strict") if f"rules-{x}" in p.parent.name), "plain"); a = run.parse(r["answer"] or "")["verdict"]
    return {**v, "tech": None, "prompt": "\n\n".join(m["content"] for m in run.messages(v["code"], v["report"], run.system_for(s, rules=rules))),
            "answers": [dict(model=r["model"], verdict=a, right=a == r["truth"], answer=r["answer"], thinking=r["thinking"], seconds=r["seconds"])]}

def state():
    try: models = [dict(name=m["name"], gb=round(m["size"] / 1e9, 1)) for m in json.load(urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5))["models"]]
    except OSError: models = None
    live = None
    if run.LIVE.exists() and time.time() - run.LIVE.stat().st_mtime < 90: live = json.loads(run.LIVE.read_text())
    return dict(today=today(), models=models, battery=run.battery(), running=running(), busy=busy(), live=live, log=job.get("log") if not running() else None,
                items=[dict(id=v["id"], set=v["set"], truth=v["truth"], tech=TECH.get(v["id"]), pair=PAIR.get(v["id"])) for v in ITEMS.values()],
                results=[{k: r.get(k) for k in ("id", "set", "model", "truth", "verdict", "right", "reason", "seconds")} for r in results()])

def follow(p):
    lines = [l.rstrip() for l in p.stdout]; p.wait()
    job["log"] = lines[-1] if p.returncode and lines and p.returncode > 0 else None

class App(BaseHTTPRequestHandler):
    def send(self, body, kind="application/json"):
        self.send_response(200); self.send_header("Content-Type", kind); self.send_header("Cache-Control", "no-store"); self.end_headers()
        self.wfile.write(body if isinstance(body, bytes) else json.dumps(body).encode())

    def ok(self):
        host, origin = self.headers.get("Host", ""), self.headers.get("Origin")
        if host.split(":")[0] in ("localhost", "127.0.0.1") and origin in (None, f"http://{host}"): return True
        self.send_error(403)

    def do_GET(self):
        if not self.ok(): return
        if self.path == "/": return self.send((H / "viewer.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/state": return self.send(state())
        if self.path.startswith("/new/"):
            v = one(urllib.parse.unquote(self.path[5:]))
            if v: return self.send(v)
        if self.path.startswith("/item/"):
            v = ITEMS.get(self.path[6:])
            if v: return self.send({**v, "tech": TECH.get(v["id"]), "prompt": "\n\n".join(m["content"] for m in run.messages(v["code"], v["report"], run.system_for(v["set"]))), "answers": [{k: r.get(k) for k in ("model", "verdict", "right", "answer", "thinking", "seconds")} for r in results() if r["id"] == v["id"]]})
        self.send_error(404)

    def do_POST(self):
        if not self.ok(): return
        q = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        with lock:
            if self.path == "/stop":
                if running(): job["p"].send_signal(signal.SIGTERM)
                return self.send({"ok": True})
            if self.path == "/start":
                names = [m["name"] for m in state()["models"] or []]
                if q.get("model") not in names or q.get("set") not in SETS: return self.send({"error": "That model isn't downloaded yet."})
                if busy(): return self.send({"error": "A run is already going."})
                job["log"] = None
                job["p"] = subprocess.Popen([sys.executable, "-B", str(H / "run.py"), q["model"], q["set"]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                threading.Thread(target=follow, args=(job["p"],), daemon=True).start()
                return self.send({"ok": True})
        self.send_error(404)

    def log_message(self, *a): pass

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8765), App).serve_forever()
