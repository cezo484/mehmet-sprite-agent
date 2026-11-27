import json, os, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs
from html import escape
from datetime import datetime, timezone

PORT = int(os.environ.get("PORT", "8080"))
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes.json")
_cache = {"at": 0, "data": None}
KIND_LABELS = {"note": "Note", "reminder": "Reminder", "question": "Question", "not": "Note", "hatırlatma": "Reminder", "soru": "Question"}

def load():
    try:
        with open(DATA, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"notes": [], "last_answer": ""}

def save(d):
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

def connector_data():
    if _cache["data"] is not None and time.time() - _cache["at"] < 60:
        return _cache["data"]
    out = {"count": 0, "provider": "", "user": "", "repos": "", "error": False}
    try:
        req = urllib.request.Request("https://api.sprites.dev/v1/gateway/list")
        with urllib.request.urlopen(req, timeout=4) as r:
            data = json.load(r)
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict):
            items = data.get("connections") or data.get("connectors") or data.get("items") or []
        else:
            items = []
        out["count"] = len(items)
        for c in items:
            if not isinstance(c, dict):
                continue
            prov = str(c.get("provider") or c.get("name") or "connector")
            out["provider"] = prov.capitalize()
            base = c.get("gateway_base_url") or c.get("gateway_url")
            if base and "github" in prov.lower():
                try:
                    with urllib.request.urlopen(base.rstrip("/") + "/user", timeout=4) as r2:
                        u = json.load(r2)
                    out["user"] = str(u.get("login", ""))
                    out["repos"] = str(u.get("public_repos", ""))
                except Exception:
                    pass
    except Exception:
        out["error"] = True
    _cache.update(at=time.time(), data=out)
    return out

def answer(text, d):
    t = text.lower()
    if "github" in t:
        return "The live GitHub connector status is shown in the connector card."
    if "how many" in t and ("note" in t or "record" in t):
        return "I have stored %d records so far." % len(d["notes"])
    if "remind" in t:
        return "Got it — saved as a reminder."
    return "Saved. Your records are stored on this Sprite."

def kind_label(kind):
    return KIND_LABELS.get(str(kind).lower(), str(kind).capitalize() or "Note")

CSS = """
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;background:#f3f5fb;color:#141a26;line-height:1.55;overflow-x:hidden}
@keyframes heroShift{from{background-position:0% 50%}to{background-position:100% 50%}}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.hero{background:linear-gradient(120deg,#4c1d95 0%,#6d28d9 38%,#2563eb 72%,#0ea5e9 100%);background-size:220% 220%;animation:heroShift 16s ease infinite alternate;color:#fff;padding:56px 20px 44px}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
.badge{display:inline-block;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.45);color:#fff;border-radius:999px;padding:4px 12px;font-size:13px;font-weight:600;letter-spacing:.04em}
.hero h1{font-size:44px;line-height:1.1;margin:16px 0 10px}.hero p{max-width:640px;font-size:18px;color:#e8e6ff;margin:0}
.hero-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:28px;max-width:860px}
.stat{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.35);border-radius:14px;padding:14px 16px;animation:rise .55s ease both;transition:transform .25s ease,background .25s ease}
.stat:nth-child(2){animation-delay:.07s}.stat:nth-child(3){animation-delay:.14s}.stat:hover{transform:translateY(-2px);background:rgba(255,255,255,.2)}
.stat b{display:block;font-size:24px;overflow-wrap:anywhere}.stat span{font-size:13px;color:#ddd6fe}
main{padding:28px 0 48px}.grid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:20px;align-items:start}
.card{background:#fff;border:1px solid #dfe3ee;border-radius:16px;padding:22px;box-shadow:0 6px 24px rgba(20,26,38,.06);margin-bottom:20px;animation:rise .55s ease both;transition:transform .25s ease,box-shadow .25s ease}
.card:hover{transform:translateY(-3px);box-shadow:0 14px 34px rgba(20,26,38,.1)}
.grid>div:nth-child(2) .card{animation-delay:.08s}
.card h2{margin:0 0 8px;font-size:20px}.muted{color:#4b5565}.small{font-size:13px}
label{display:block;font-weight:600;margin:14px 0 6px}input,select{font-size:16px;min-height:48px;padding:11px 12px;border:1px solid #b9c0d4;border-radius:10px;background:#fff;color:#141a26;width:100%}
input:focus,select:focus,button:focus{outline:3px solid #93c5fd;outline-offset:2px}
.row{display:grid;grid-template-columns:minmax(0,1fr) 170px auto;gap:10px;align-items:end}
.btn{background:#6d28d9;color:#fff;border:0;border-radius:10px;padding:12px 20px;min-height:48px;font-size:16px;font-weight:700;cursor:pointer;transition:background .2s ease,transform .15s ease}.btn:hover{background:#5b21b6;transform:translateY(-1px)}.btn:active{transform:translateY(0)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}.chip{background:#eef2ff;color:#3730a3;border:1px solid #c7d2fe;border-radius:999px;padding:9px 13px;min-height:40px;font-size:14px;cursor:pointer;transition:background .2s ease,transform .15s ease}.chip:hover{background:#e0e7ff;transform:translateY(-1px)}
.reply{background:#f5f3ff;border-left:5px solid #6d28d9;border-radius:10px;padding:14px 16px;font-size:17px;animation:rise .5s ease both}
.pill{display:inline-block;border-radius:999px;padding:2px 10px;font-size:12px;font-weight:700;background:#e0e7ff;color:#3730a3}
.pill.ok{background:#dcfce7;color:#166534}.ghuser{font-size:26px;font-weight:800;margin:6px 0 2px;overflow-wrap:anywhere}
.timeline{list-style:none;margin:14px 0 0;padding:0 0 0 22px;position:relative}
.timeline:before{content:'';position:absolute;left:7px;top:6px;bottom:6px;width:2px;background:#dfe3ee}
.timeline li{position:relative;padding:0 0 18px 8px;animation:rise .45s ease both}.dot{position:absolute;left:-21px;top:5px;width:12px;height:12px;border-radius:50%;background:#6d28d9;border:2px solid #fff;box-shadow:0 0 0 2px #c7d2fe}
.timeline p{margin:4px 0 0;overflow-wrap:anywhere}.timeline time{color:#4b5565;font-size:13px;margin-left:8px}
footer{color:#4b5565;font-size:13px;padding:0 0 36px}
@media (max-width:820px){.grid{grid-template-columns:minmax(0,1fr)}.hero-stats{grid-template-columns:minmax(0,1fr)}.hero h1{font-size:34px}.row{grid-template-columns:minmax(0,1fr)}}
@media (max-width:520px){.hero{padding:38px 16px 32px}.wrap{padding:0 14px}.card{padding:18px;border-radius:14px}.hero p{font-size:16px}.stat b{font-size:20px}.btn{width:100%;min-height:52px}.chip{min-height:44px;padding:10px 14px}.timeline time{display:block;margin:4px 0 0}.ghuser{font-size:22px}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def page(self):
        d = load()
        c = connector_data()
        rows = ""
        for n in reversed(d["notes"]):
            when = escape(str(n.get("created_at", ""))[:16].replace("T", " "))
            rows += '<li><span class="dot"></span><span class="pill">%s</span><time>%s UTC</time><p>%s</p></li>' % (escape(kind_label(n.get("kind", "note"))), when, escape(n.get("text", "")))
        if not rows:
            rows = '<li><span class="dot"></span><p class="muted">No records yet. Add your first note above.</p></li>'
        if c["error"]:
            conn = '<p class="muted">Connector status is unavailable right now.</p>'
        elif c["count"] == 0:
            conn = '<p class="muted">No connectors connected yet.</p>'
        else:
            conn = '<p><span class="pill ok">Connected</span> <strong>%s</strong></p>' % escape(c["provider"] or "Connector")
            if c["user"]:
                conn += '<p class="ghuser">%s</p><p class="muted">%s public repositories, via the Sprites GitHub connector</p>' % (escape(c["user"]), escape(c["repos"]))
        body = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Mehmet's Sprite Agent</title><style>%s</style></head><body>
<header class="hero"><div class="wrap"><span class="badge">Fly.io Sprite · Hacksgiving</span><h1>Mehmet's Sprite Agent</h1><p>A small personal agent running on a Fly.io Sprite. Leave a task, question, note, or reminder — records persist on the Sprite's own disk, and the GitHub connector status is live.</p>
<div class="hero-stats"><div class="stat"><b>%d</b><span>records saved on this Sprite</span></div><div class="stat"><b>%s</b><span>GitHub connector</span></div><div class="stat"><b>Online</b><span>agent service status</span></div></div></div></header>
<main><div class="wrap"><div class="grid"><div>
<section class="card"><h2>Ask the agent</h2><p class="muted">Add a task, question, note, or reminder. It is stored on the Sprite and listed in the timeline.</p>
<form method="post" action="/add"><div class="row"><div><label for="text">Your message</label><input id="text" name="text" placeholder="Write a task, question, note, or reminder" required></div><div><label for="kind">Type</label><select id="kind" name="kind"><option value="note">Note</option><option value="reminder">Reminder</option><option value="question">Question</option></select></div><button class="btn" type="submit">Send</button></div></form>
<div class="chips"><button type="button" class="chip" onclick="document.getElementById('text').value=this.textContent.trim()">Remind me to prepare the Hacksgiving demo</button><button type="button" class="chip" onclick="document.getElementById('text').value=this.textContent.trim()">How many notes do I have?</button><button type="button" class="chip" onclick="document.getElementById('text').value=this.textContent.trim()">Show my GitHub status</button></div></section>
<section class="card"><h2>Agent reply</h2><div class="reply">%s</div></section></div><div>
<section class="card"><h2>Sprites connector</h2>%s<p class="muted small">Connected connectors: %d</p></section>
<section class="card"><h2>Saved records</h2><ul class="timeline">%s</ul></section></div></div></div></main>
<footer><div class="wrap">Runs as a service on the mehmet-agent Sprite · Records persist on the Sprite disk · Built for Fly.io Hacksgiving</div></footer></body></html>""" % (CSS, len(d["notes"]), escape(c["user"] or "—"), escape(d.get("last_answer") or "Hi! Leave me a note, reminder, or question."), conn, c["count"], rows)
        b = body.encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/health":
            b = b"ok"; self.send_response(200); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b); return
        if self.path == "/api/notes":
            b = json.dumps(load(), ensure_ascii=False).encode("utf-8"); self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
        self.page()
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(n).decode("utf-8"))
        text = (form.get("text", [""])[0]).strip()
        kind = (form.get("kind", ["note"])[0]).strip() or "note"
        if text:
            d = load()
            d["notes"].append({"text": text, "kind": kind, "created_at": datetime.now(timezone.utc).isoformat()})
            d["last_answer"] = answer(text, d)
            save(d)
        self.send_response(303); self.send_header("Location", "/"); self.end_headers()

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
