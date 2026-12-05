# Cart and Wishlist Manager: add/remove, count, total price, Undo (Hash Map + Stack)
from dsa.hash_map import HashMap
from dsa.stack import Stack
from dsa.array import DynArray
from logic import catalog

CARTS = HashMap(256)
WISH = HashMap(256)

class Cart:
    def __init__(s):
        s.m = HashMap(64)
        s.undo = Stack()
    def add(s, id, many):
        prev = s.m.get(id, 0)
        s.undo.push([id, prev])
        s.m.put(id, prev + 1 if many else 1)
    def remove(s, id):
        s.undo.push([id, s.m.get(id, 0)])
        s.m.delete(id)
    def undo_last(s):
        a = s.undo.pop()
        if a is None:
            return
        if a[1] == 0:
            s.m.delete(a[0])
        else:
            s.m.put(a[0], a[1])
    def view(s):
        items = []
        count = 0
        total = 0.0
        ns = s.m.nodes()
        i = 0
        while i < ns.n:
            p = catalog.get_product(ns.a[i].k)
            q = ns.a[i].v
            if p is not None:
                d = p.to_dict()
                d["qty"] = q
                items.append(d)
                count += q
                total += q * p.price
            i += 1
        return {"items": items, "count": count, "total": total}

def _store(M, u):
    c = M.get(u)
    if c is None:
        c = Cart()
        M.put(u, c)
    return c

def cart_of(u):
    return _store(CARTS, u)

def wish_of(u):
    return _store(WISH, u)

def reset_cart(u):
    CARTS.put(u, Cart())
