# Recommendation and Trending: "You may like this" (Graph) và Best seller (Max Heap)
from dsa.graph import Graph
from dsa.hash_map import HashMap
from dsa.max_heap import MaxHeap
from dsa.array import DynArray
from logic import catalog, cart_wishlist
import data.database as db

GRAPH = Graph()

def record_purchase(cats):
    """Nối các danh mục trong cùng một đơn hàng với nhau trên đồ thị."""
    a = 0
    while a < cats.n:
        b = a + 1
        while b < cats.n:
            GRAPH.edge(cats.a[a], cats.a[b])
            b += 1
        a += 1

def _add_cats(items, seen, cats):
    for it in items:
        if not seen.has(it["cat"]):
            seen.put(it["cat"], 1)
            cats.push(it["cat"])

def recommend(u):
    seen = HashMap(64)
    cats = DynArray()
    _add_cats(cart_wishlist.cart_of(u).view()["items"], seen, cats)
    _add_cats(cart_wishlist.wish_of(u).view()["items"], seen, cats)
    for r in db.q("SELECT DISTINCT p.cat_id FROM order_items o JOIN orders r ON r.id=o.order_id JOIN products p ON p.item_id=o.item_id WHERE r.username=?", (u,)):
        if not seen.has(r[0]):
            seen.put(r[0], 1)
            cats.push(r[0])
    k = 0
    while k < cats.n:
        for n in GRAPH.near(cats.a[k]):
            if not seen.has(n):
                seen.put(n, 1)
                cats.push(n)
        k += 1
    h = MaxHeap()
    k = 0
    while k < cats.n:
        l = catalog.CATS.get(cats.a[k])
        if l is not None:
            i = 0
            while i < l.n and i < 300:
                h.push(l.a[i].rating * l.a[i].rc, l.a[i])
                i += 1
        k += 1
    out = []
    for _ in range(8):
        t = h.pop()
        if t is not None:
            out.append(t[1])
    return out if out != [] else catalog.BEST[0:8]
