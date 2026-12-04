# Order Processing Module: kiểm tra kho, thanh toán giả lập, theo dõi trạng thái (Queue)
from dsa.queue import Queue
from dsa.array import DynArray
from logic import catalog, cart_wishlist, recommendation
import data.database as db

ORDERQ = Queue()
NEXT = [0]

class Order:
    def __init__(s, id):
        s.id = id

def load_pending():
    for r in db.q("SELECT id FROM orders WHERE status<>'Delivered' ORDER BY id"):
        ORDERQ.enqueue(Order(r[0]))

def checkout(u, pay):
    v = cart_wishlist.cart_of(u).view()
    if v["count"] == 0:
        return None, "Cart is empty"
    for it in v["items"]:
        r = db.q("SELECT stock FROM products WHERE item_id=?", (it["id"],))
        if r == [] or r[0][0] < it["qty"]:
            return None, "Not enough stock: " + it["title"]
    if NEXT[0] == 0:
        r = db.q("SELECT MAX(id) FROM orders")
        NEXT[0] = r[0][0] or 0
    NEXT[0] += 1
    oid = NEXT[0]
    db.q("INSERT INTO orders VALUES(?,?,?,?,?)", (oid, u, v["total"], "Pending", pay))
    cats = DynArray()
    for it in v["items"]:
        db.q("UPDATE products SET stock=stock-? WHERE item_id=?", (it["qty"], it["id"]))
        db.q("INSERT INTO order_items VALUES(?,?,?,?)", (oid, it["id"], it["qty"], it["price"]))
        cats.push(catalog.get_product(it["id"]).cat)
        catalog.reduce_stock(it["id"], it["qty"])
    recommendation.record_purchase(cats)
    ORDERQ.enqueue(Order(oid))
    cart_wishlist.reset_cart(u)
    return oid, None

def orders(u=None):
    sql = "SELECT id,username,total,status,pay FROM orders" + (" WHERE username=?" if u else "") + " ORDER BY id DESC"
    out = []
    for r in db.q(sql, (u,) if u else ()):
        its = db.q("SELECT o.item_id,p.title,o.qty,o.price FROM order_items o JOIN products p ON p.item_id=o.item_id WHERE o.order_id=?", (r[0],))
        out.append({"id": r[0], "user": r[1], "total": r[2], "status": r[3], "pay": r[4],
                    "items": [{"id": i[0], "title": i[1], "qty": i[2], "price": i[3]} for i in its]})
    return out

def queue_ids():
    ids = []
    l = ORDERQ.items()
    i = 0
    while i < l.n:
        ids.append(l.a[i].id)
        i += 1
    return ids

def next_status(s):
    if s == "Pending":
        return "Processing"
    if s == "Processing":
        return "Shipped"
    return "Delivered"

def advance(id):
    r = db.q("SELECT status FROM orders WHERE id=?", (id,))
    if r == [] or r[0][0] == "Delivered":
        return
    s = next_status(r[0][0])
    db.q("UPDATE orders SET status=? WHERE id=?", (s, id))
    if s == "Delivered":
        ORDERQ.remove(id)

def process_first(id):
    ORDERQ.to_front(id)
    db.q("UPDATE orders SET status='Processing' WHERE id=? AND status='Pending'", (id,))
