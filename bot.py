import json, threading, time, urllib.request
from http.server import HTTPServer, SimpleHTTPRequestHandler

BOT_TOKEN = "9005598263:AAEkzFoohgoGqWyNiR0ZwCZAXhcT64Shtms"
WEBAPP_URL = "https://serveousercontent.com"
API = f"https://telegram.org{BOT_TOKEN}"

def tg_call(method, data):
    req = urllib.request.Request(f"{API}/{method}", data=json.dumps(data).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=r"D:\zentrix_miner", **kwargs)
    def do_POST(self):
        if self.path == "/api/invoice":
            ln = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(ln).decode("utf-8"))
            stars = int(body.get("stars", 2))
            key = body.get("key", "boost")
            res = tg_call("createInvoiceLink", {
                "title": "Буст в ZENTRIX 3D MINER",
                "description": f"Активация буста ({key}) в игре",
                "payload": f"boost_{key}",
                "provider_token": "",
                "currency": "XTR",
                "prices": [{"label": "Буст", "amount": stars}]
            })
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(res).encode("utf-8"))

def poll():
    off = 0
    print("[BOT] Бот запущен и принимает оплату 2 !")
    while True:
        try:
            res = tg_call("getUpdates", {"offset": off, "timeout": 25})
            for u in res.get("result", []):
                off = u.get("update_id", 0) + 1
                if "pre_checkout_query" in u:
                    tg_call("answerPreCheckoutQuery", {"pre_checkout_query_id": u["pre_checkout_query"]["id"], "ok": True})
                elif "message" in u and u["message"].get("text", "").startswith("/start"):
                    tg_call("sendMessage", {
                        "chat_id": u["message"]["chat"]["id"],
                        "text": " Добро пожаловать в ZENTRIX 3D ASIC MINER!\nНажми кнопку ниже, чтобы запустить игру:",
                        "reply_markup": {"inline_keyboard": [[{"text": " Играть в 3D-Майнер", "web_app": {"url": WEBAPP_URL}}]]}
                    })
        except Exception as err: print("[ERR]", err);
            time.sleep(3)

if __name__ == "__main__":
    threading.Thread(target=poll, daemon=True).start()
    print("[SERVER] Сервер + оплата Telegram Stars запущены на порту 8080")
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()