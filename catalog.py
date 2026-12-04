# Sản phẩm: index in-memory, tìm kiếm/lọc/sắp xếp (Filter and Sort Engine), cache-aside
from dsa.array import DynArray
from dsa.hash_map import HashMap
from dsa.max_heap import MaxHeap
from dsa.sorting import merge_sort, lower_bound, upper_bound
from dsa.strings import contains
import data.database as db
import data.cache as cache

COLS = "item_id,title,cat_id,brand,price_min,images,rating_avg,rating_count,liked_count,shop_name,shop_type,stock,discount"

class Product:
    def __init__(s, r):
        s.id = r[0]; s.title = r[1]; s.tl = r[1].lower(); s.cat = r[2]; s.brand = r[3]
        s.price = r[4]; s.img = r[5]; s.rating = r[6]; s.rc = r[7]; s.likes = r[8]
        s.shop = r[9]; s.stype = r[10]; s.stock = r[11]; s.disc = r[12]
    def to_dict(s):
        return {"id": s.id, "title": s.title, "cat": s.cat, "brand": s.brand, "price": s.price,
                "img": s.img, "rating": s.rating, "rc": s.rc, "likes": s.likes, "shop": s.shop,
                "stype": s.stype, "stock": s.stock, "discount": s.disc}

ALL = DynArray()
BYPRICE = []
IDX = HashMap(8192)
CATS = HashMap(1024)
BEST = []

def load():
    global BYPRICE, BEST
    for r in db.q("SELECT " + COLS + " FROM products"):
        p = Product(r)
        ALL.push(p)
        IDX.put(p.id, p)
        l = CATS.get(p.cat)
        if l is None:
            l = DynArray()
            CATS.put(p.cat, l)
        l.push(p)
    BYPRICE = ALL.copy_out()
    merge_sort(BYPRICE, ALL.n, lambda x: x.price)
    h = MaxHeap()
    i = 0
    while i < ALL.n:
        x = ALL.a[i]
        h.push(x.likes + x.rc, x)
        i += 1
    BEST = []
    for _ in range(12):
        t = h.pop()
        if t is not None:
            BEST.append(t[1])

def get_product(id):
    return IDX.get(id)

def product(id):
    """Cache-aside: trúng cache thì trả ngay, trượt thì đọc DB rồi lưu cache."""
    c = cache.get("p" + id)
    if c is not None:
        return c
    rows = db.q("SELECT " + COLS + ",description FROM products WHERE item_id=?", (id,))
    if rows == []:
        return None
    d = Product(rows[0]).to_dict()
    d["description"] = rows[0][13]
    cache.put("p" + id, d)
    return d

def search(qs, pmin, pmax, rmin, stype, sort):
    """Lọc theo khoảng giá (binary search), rating, loại shop, từ khóa; sắp xếp rating bằng merge sort."""
    lo = lower_bound(BYPRICE, ALL.n, lambda x: x.price, pmin)
    hi = upper_bound(BYPRICE, ALL.n, lambda x: x.price, pmax)
    R = DynArray()
    step = 1
    i = lo
    if sort == "price_desc":
        step = -1
        i = hi - 1
    while i < hi and i >= lo:
        x = BYPRICE[i]
        if x.rating >= rmin and (stype == "" or x.stype == stype) and (qs == "" or contains(x.tl, qs)):
            R.push(x)
        i += step
    L = R.copy_out()
    if sort == "rating_desc":
        merge_sort(L, R.n, lambda x: x.rating, True)
    return L

def reduce_stock(id, qty):
    p = IDX.get(id)
    p.stock -= qty
    cache.delete("p" + id)

def edit_product(id, price, stock):
    db.q("UPDATE products SET price_min=?,stock=? WHERE item_id=?", (price, stock, id))
    p = IDX.get(id)
    if p is not None:
        p.price = price
        p.stock = stock
    cache.delete("p" + id)
