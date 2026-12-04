# Data Access Layer — SQLite cục bộ, PostgreSQL (Neon) khi có biến DATABASE_URL
import os, csv, sqlite3
from dsa.strings import contains

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("DATABASE_URL", "")
PG = URL != ""
PH = "%s" if PG else "?"
DB_FILE = os.path.join(ROOT, "shopeace.db")
CSV_FILE = os.path.join(ROOT, "shopee_cleaned.csv")
_conn = None

def conn():
    global _conn
    if _conn is None:
        if PG:
            import psycopg2
            _conn = psycopg2.connect(URL)
        else:
            _conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    return _conn

def q(sql, args=(), many=False):
    c = conn()
    cur = c.cursor()
    sql = sql.replace("?", PH)
    if many:
        cur.executemany(sql, args)
    else:
        cur.execute(sql, args)
    rows = cur.fetchall() if cur.description else []
    c.commit()
    return rows

def num(v, d=0.0):
    try:
        x = float(v)
        return d if x != x else x
    except Exception:
        return d

def txt(v):
    return "" if v is None or v == "nan" else str(v)

def truthy(v):
    return txt(v).lower() in ("true", "1", "1.0", "yes")

def shop_type(loc, det, official):
    """Phân loại gian hàng: official / overseas / local."""
    if official:
        return "official"
    t = (txt(loc) + " " + txt(det)).lower()
    if contains(t, "overseas") or contains(t, "international"):
        return "overseas"
    return "local"

def init(csv_path=CSV_FILE):
    q("CREATE TABLE IF NOT EXISTS products(item_id TEXT PRIMARY KEY,title TEXT,description TEXT,cat_id TEXT,categories TEXT,brand TEXT,price_min REAL,price_max REAL,discount TEXT,images TEXT,rating_avg REAL,rating_count REAL,liked_count REAL,shop_id TEXT,shop_name TEXT,shop_location TEXT,shop_type TEXT,is_free_shipping INTEGER,estimated_days TEXT,shipping_fee_min REAL,stock INTEGER)")
    q("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,pw TEXT)")
    q("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY,username TEXT,total REAL,status TEXT,pay TEXT)")
    q("CREATE TABLE IF NOT EXISTS order_items(order_id INTEGER,item_id TEXT,qty INTEGER,price REAL)")
    if q("SELECT item_id FROM products LIMIT 1") != []:
        return
    rows = []
    f = open(csv_path, encoding="utf-8", newline="")
    for r in csv.DictReader(f):
        pmin = num(r.get("price_min"))
        pmax = num(r.get("price_max"), pmin)
        rows.append((txt(r.get("item_id")), txt(r.get("title")), txt(r.get("description")),
            txt(r.get("cat_id")), txt(r.get("categories")), txt(r.get("brand")),
            pmin, pmax, txt(r.get("discount")), txt(r.get("images")),
            num(r.get("rating_avg")), num(r.get("rating_count")), num(r.get("liked_count")),
            txt(r.get("shop_id")), txt(r.get("shop_name")), txt(r.get("shop_location")),
            shop_type(r.get("shop_location"), r.get("shop_detailed_location"), truthy(r.get("is_official_shop"))),
            1 if truthy(r.get("is_free_shipping")) else 0, txt(r.get("estimated_days")),
            num(r.get("shipping_fee_min")), 50))
    f.close()
    q("INSERT INTO products VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows, many=True)
