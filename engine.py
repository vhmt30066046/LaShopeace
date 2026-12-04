# Core Shopping Engine: nhận yêu cầu từ Gateway, gọi các module nghiệp vụ, trả (dữ liệu, mã HTTP)
from logic import catalog, auth_service, cart_wishlist, order_processing, recommendation

PAGE = 24

def products(a):
    L = catalog.search(a["q"].lower(), a["min"], a["max"], a["rating"], a["stype"], a["sort"])
    start = a["page"] * PAGE
    chunk = L[start:start + PAGE]
    return {"items": [x.to_dict() for x in chunk], "more": L[start + PAGE:start + PAGE + 1] != []}, 200

def best():
    return {"items": [x.to_dict() for x in catalog.BEST]}, 200

def recommendations(user):
    return {"items": [x.to_dict() for x in recommendation.recommend(user)]}, 200

def product(id):
    d = catalog.product(id)
    return (d, 200) if d else ({"error": "Not found"}, 404)

def cart(user, kind, act, item_id):
    c = cart_wishlist.cart_of(user) if kind == "cart" else cart_wishlist.wish_of(user)
    if act == "add":
        c.add(item_id, kind == "cart")
    elif act == "remove":
        c.remove(item_id)
    elif act == "undo":
        c.undo_last()
    return c.view(), 200

def checkout(user, pay):
    oid, err = order_processing.checkout(user, pay)
    if err:
        return {"error": err}, 400
    return {"order": oid}, 200

def my_orders(user):
    return {"orders": order_processing.orders(user)}, 200

def admin_products(q):
    L = catalog.search(q.lower(), 0, 1e18, 0, "", "")
    return {"items": [x.to_dict() for x in L[0:40]]}, 200

def admin_orders():
    return {"orders": order_processing.orders(), "queue": order_processing.queue_ids()}, 200

def admin_first(id):
    order_processing.process_first(id)
    return {"ok": 1}, 200

def admin_advance(id):
    order_processing.advance(id)
    return {"ok": 1}, 200

def admin_edit(id, price, stock):
    catalog.edit_product(id, float(price), int(stock))
    return {"ok": 1}, 200
