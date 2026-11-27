import json, os, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs
from html import escape
from datetime import datetime, timezone

PORT = int(os.environ.get("PORT", "8080"))
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes.json")
_cache = {"at": 0, "html": ""}

def load():
    try:
        with open(DATA, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"notes": [], "last_answer": ""}

def save(d):
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

def connector_html():
    if time.time() - _cache["at"] < 60 and _cache["html"]:
        return _cache["html"]
    out = ""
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
        out += "<p>Bağlı konektör sayısı: %d</p>" % len(items)
        for c in items:
            if not isinstance(c, dict):
                continue
            prov = escape(str(c.get("provider") or c.get("name") or "konektör"))
            out += "<p>Konektör: <b>%s</b></p>" % prov
            base = c.get("gateway_base_url") or c.get("gateway_url")
            if base and "github" in prov.lower():
                try:
                    with urllib.request.urlopen(base.rstrip("/") + "/user", timeout=4) as r2:
                        u = json.load(r2)
                    out += "<p>GitHub konektörü üzerinden: <b>%s</b> · %s herkese açık depo</p>" % (escape(str(u.get("login", "?"))), escape(str(u.get("public_repos", "?"))))
                except Exception as e:
                    out += "<p>GitHub kullanıcı bilgisi alınamadı: %s</p>" % escape(str(e))
        if not items:
            out += "<p>Henüz bağlı konektör görünmüyor.</p>"
    except Exception as e:
        out = "<p>Konektör durumu alınamadı (Sprite dışında çalışıyor olabilir): %s</p>" % escape(str(e))
    _cache.update(at=time.time(), html=out)
    return out

def answer(text, d):
    t = text.lower()
    if "github" in t:
        return "GitHub konektörünün canlı durumu aşağıda gösteriliyor."
    if "kaç" in t and "not" in t:
        return "Şu ana kadar %d kayıt sakladım." % len(d["notes"])
    if "hatırlat" in t:
        return "Tamam, bunu hatırlatma olarak kaydettim."
    return "Kaydettim. Notların bu Sprite üzerinde saklanıyor."

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def page(self):
        d = load()
        rows = "".join("<li><b>%s</b> · %s<br>%s</li>" % (escape(n.get("kind", "not")), escape(n.get("created_at", "")), escape(n.get("text", ""))) for n in reversed(d["notes"]))
        if not rows:
            rows = "<li>Henüz kayıt yok.</li>"
        body = """<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Mehmet'in Sprite Ajanı</title>
<style>body{font-family:system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px;line-height:1.5}input,select,button{font-size:16px;padding:8px}input{width:420px}section{border:1px solid #ddd;border-radius:12px;padding:16px;margin:16px 0}</style></head><body>
<h1>Mehmet'in Sprite Ajanı</h1><p>Bu küçük kişisel ajan bir Fly.io Sprite üzerinde çalışıyor. Görev, soru, not veya hatırlatma bırak; kayıtlar Sprite'ın diskinde saklanır.</p>
<section><h2>Sprites konektörü</h2>%s</section>
<section><h2>Ajan yanıtı</h2><p>%s</p></section>
<form method="post" action="/add"><input name="text" placeholder="Görev, soru, not veya hatırlatma yaz" required> <select name="kind"><option value="not">Not</option><option value="hatırlatma">Hatırlatma</option><option value="soru">Soru</option></select> <button type="submit">Gönder</button></form>
<section><h2>Kayıtlar</h2><ul>%s</ul></section></body></html>""" % (connector_html(), escape(d.get("last_answer") or "Merhaba! Bana bir not, hatırlatma veya soru bırak."), rows)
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
        kind = (form.get("kind", ["not"])[0]).strip() or "not"
        if text:
            d = load()
            d["notes"].append({"text": text, "kind": kind, "created_at": datetime.now(timezone.utc).isoformat()})
            d["last_answer"] = answer(text, d)
            save(d)
        self.send_response(303); self.send_header("Location", "/"); self.end_headers()

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
