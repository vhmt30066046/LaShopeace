# Interface Layer — API Gateway: routing, kiểm tra token, rate limiter, phục vụ file tĩnh
import json, time, os
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from dsa.hash_map import HashMap
from logic import auth_service, engine

HITS = HashMap(256)
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
TYPES = {"html": "text/html", "js": "text/javascript", "css": "text/css"}

def rate_ok(ip):
    """Tối đa 120 request / 60 giây mỗi IP."""
    now = time.time()
    h = HITS.get(ip)
    if h is None or now - h[0] > 60:
        HITS.put(ip, [now, 1])
        return True
    h[1] += 1
    return h[1] <= 120

def byte_len(b):
    n = 0
    for _ in b:
        n += 1
    return n

def arg(qs, k, d=""):
    return qs[k][0] if k in qs and qs[k][0] != "" else d

class Gateway(BaseHTTPRequestHandler):
    def send_json(s, obj, code=200):
        b = json.dumps(obj).encode()
        s.send_response(code)
        s.send_header("Content-Type", "application/json")
        s.send_header("Content-Length", str(byte_len(b)))
        s.end_headers()
        s.wfile.write(b)
    def out(s, result):
        obj, code = result
        s.send_json(obj, code)
    def log_message(s, *a):
        pass
    def do_GET(s):
        s.dispatch("GET")
    def do_POST(s):
        s.dispatch("POST")
    def dispatch(s, method):
        u = urlparse(s.path)
        path = u.path
        if not path.startswith("/api"):
            return s.serve_static(path)
        if not rate_ok(s.client_address[0]):
            return s.send_json({"error": "Too many requests"}, 429)
        try:
            body = {}
            if method == "POST":
                n = int(s.headers.get("Content-Length") or 0)
                if n > 0:
                    body = json.loads(s.rfile.read(n))
            sess = auth_service.session_for(s.headers.get("Authorization", ""))
            s.route(path, parse_qs(u.query), body, sess)
        except Exception as e:
            s.send_json({"error": "Server error: " + str(e)}, 500)

    def route(s, p, qs, b, sess):
        if p == "/api/register":
            err = auth_service.register(b.get("username", ""), b.get("password", ""))
            return s.send_json({"error": err} if err else {"ok": 1}, 400 if err else 200)
        if p == "/api/login":
            r = auth_service.login(b.get("username", ""), b.get("password", ""))
            return s.send_json(r) if r else s.send_json({"error": "Wrong username or password"}, 401)
        if sess is None:
            return s.send_json({"error": "Please log in"}, 401)
        user, role = sess[0], sess[1]
        if p.startswith("/api/admin"):
            if role != "admin":
                return s.send_json({"error": "Admins only"}, 403)
            return s.admin(p, qs, b)
        if role != "user":
            return s.send_json({"error": "Customers only"}, 403)
        return s.customer(p, qs, b, user)

    def admin(s, p, qs, b):
        if p == "/api/admin/products":
            return s.out(engine.admin_products(arg(qs, "q")))
        if p == "/api/admin/orders":
            return s.out(engine.admin_orders())
        if p == "/api/admin/first":
            return s.out(engine.admin_first(b["id"]))
        if p == "/api/admin/advance":
            return s.out(engine.admin_advance(b["id"]))
        if p == "/api/admin/product":
            return s.out(engine.admin_edit(b["id"], b["price"], b["stock"]))
        s.send_json({"error": "Not found"}, 404)

    def customer(s, p, qs, b, user):
        if p == "/api/products":
            return s.out(engine.products({
                "q": arg(qs, "q").lower(), "min": float(arg(qs, "min", "0")), "max": float(arg(qs, "max", "1e18")),
                "rating": float(arg(qs, "rating", "0")), "stype": arg(qs, "stype"), "sort": arg(qs, "sort"),
                "page": int(arg(qs, "page", "0"))}))
        if p == "/api/best":
            return s.out(engine.best())
        if p == "/api/recommend":
            return s.out(engine.recommendations(user))
        if p == "/api/product":
            return s.out(engine.product(arg(qs, "id")))
        if p.startswith("/api/cart") or p.startswith("/api/wish"):
            kind = "cart" if p.startswith("/api/cart") else "wish"
            if p == "/api/cart" or p == "/api/wish":
                return s.out(engine.cart(user, kind, "view", ""))
            return s.out(engine.cart(user, kind, p.split("/")[-1], b.get("id", "")))
        if p == "/api/checkout":
            return s.out(engine.checkout(user, b.get("pay", "card")))
        if p == "/api/orders":
            return s.out(engine.my_orders(user))
        s.send_json({"error": "Not found"}, 404)

    def serve_static(s, p):
        if p == "/":
            p = "/index.html"
        if p == "/admin":
            p = "/admin.html"
        full = os.path.join(STATIC, p.lstrip("/"))
        if ".." in p or not os.path.isfile(full):
            s.send_response(404)
            s.end_headers()
            return
        data = open(full, "rb").read()
        s.send_response(200)
        s.send_header("Content-Type", TYPES.get(p.split(".")[-1], "text/plain"))
        s.end_headers()
        s.wfile.write(data)
