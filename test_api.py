import os, sys, csv, json, shutil, tempfile, threading, unittest, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import data.database as db
from logic import catalog, order_processing
from interface.gateway import Gateway
from http.server import HTTPServer

class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        db.DB_FILE = os.path.join(cls.tmp, "test.db")      # never touches the real shopeace.db
        db._conn = None
        path = os.path.join(cls.tmp, "t.csv")
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["item_id", "title", "cat_id", "price_min", "rating_avg", "rating_count", "liked_count", "shop_name", "shop_location", "is_official_shop"])
            for i in range(1, 7):
                w.writerow([i, "Item %d phone" % i, "c%d" % (i % 2), 100 * i, 3 + i / 10, 10 * i, i, "shop", "Overseas" if i == 6 else "Hanoi", "True" if i == 5 else "False"])
        db.init(path); catalog.load(); order_processing.load_pending()
        cls.srv = HTTPServer(("127.0.0.1", 0), Gateway)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.n = 0
    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close(); db._conn.close(); db._conn = None
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def call(self, path, body=None, token=""):
        req = urllib.request.Request("http://127.0.0.1:%d/api/%s" % (self.port, path), headers={"Authorization": token})
        if body is not None:
            req.data = json.dumps(body).encode(); req.method = "POST"
        try:
            r = urllib.request.urlopen(req, timeout=5); return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())
    def user(self):
        ApiTest.n += 1; u = "user%d" % ApiTest.n
        self.assertEqual(self.call("register", {"username": u, "password": "pw"})[0], 200)
        return u, self.call("login", {"username": u, "password": "pw"})[1]["token"]
    def admin(self):
        return self.call("login", {"username": "admin", "password": "12345678"})[1]["token"]

    def test_register_login_rules(self):
        u, _ = self.user()
        self.assertEqual(self.call("register", {"username": u, "password": "pw"})[0], 400)       # duplicate
        self.assertEqual(self.call("register", {"username": "admin", "password": "x"})[0], 400)  # reserved
        self.assertEqual(self.call("register", {"username": "", "password": "x"})[0], 400)       # empty
        self.assertEqual(self.call("login", {"username": u, "password": "bad"})[0], 401)
        self.assertEqual(self.call("login", {"username": "admin", "password": "12345678"})[1]["role"], "admin")
    def test_access_control(self):
        _, t = self.user(); a = self.admin()
        self.assertEqual(self.call("products")[0], 401)
        self.assertEqual(self.call("admin/orders", token=t)[0], 403)
        self.assertEqual(self.call("products", token=a)[0], 403)
    def test_filter_and_sort(self):
        _, t = self.user()
        items = self.call("products?min=200&max=500&sort=price_asc", token=t)[1]["items"]
        self.assertEqual([x["price"] for x in items], [200, 300, 400, 500])
        items = self.call("products?sort=price_desc", token=t)[1]["items"]
        self.assertEqual(items[0]["price"], 600)
        r = [x["rating"] for x in self.call("products?sort=rating_desc", token=t)[1]["items"]]
        self.assertEqual(r, sorted(r, reverse=True))
        self.assertEqual([x["id"] for x in self.call("products?stype=overseas", token=t)[1]["items"]], ["6"])
        self.assertEqual([x["id"] for x in self.call("products?stype=official", token=t)[1]["items"]], ["5"])
        self.assertEqual(self.call("products?q=item%203", token=t)[1]["items"][0]["id"], "3")
        self.assertEqual(self.call("products?q=nothing", token=t)[1]["items"], [])
        self.assertEqual(self.call("products?rating=3.5", token=t)[1]["items"][0]["rating"] >= 3.5, True)
    def test_cart_wishlist_undo(self):
        _, t = self.user()
        self.call("cart/add", {"id": "1"}, t); v = self.call("cart/add", {"id": "1"}, t)[1]
        self.assertEqual((v["count"], v["total"]), (2, 200.0))
        self.assertEqual(self.call("cart/undo", {}, t)[1]["count"], 1)
        self.assertEqual(self.call("cart/remove", {"id": "1"}, t)[1]["count"], 0)
        self.assertEqual(self.call("cart/undo", {}, t)[1]["count"], 1)
        self.assertEqual(self.call("wish/add", {"id": "2"}, t)[1]["count"], 1)
        self.assertEqual(self.call("wish/undo", {}, t)[1]["count"], 0)
    def test_checkout_and_stock(self):
        _, t = self.user(); a = self.admin()
        self.assertEqual(self.call("checkout", {}, t)[0], 400)                                  # empty cart
        self.call("admin/product", {"id": "4", "price": 400, "stock": 1}, a)
        self.call("cart/add", {"id": "4"}, t); self.call("cart/add", {"id": "4"}, t)
        code, d = self.call("checkout", {"pay": "card"}, t)
        self.assertEqual(code, 400); self.assertIn("stock", d["error"])                         # not enough stock
        self.call("cart/undo", {}, t)
        code, d = self.call("checkout", {"pay": "card"}, t); self.assertEqual(code, 200)
        self.assertEqual(self.call("product?id=4", token=t)[1]["stock"], 0)                     # stock reduced
        self.assertEqual(self.call("orders", token=t)[1]["orders"][0]["status"], "Pending")
    def test_admin_queue_priority_and_status(self):
        a = self.admin(); ids = []
        for _ in range(2):
            _, t = self.user(); self.call("cart/add", {"id": "2"}, t)
            ids.append(self.call("checkout", {}, t)[1]["order"])
        q = self.call("admin/orders", token=a)[1]["queue"]
        self.assertLess(q.index(ids[0]), q.index(ids[1]))                                       # FIFO
        self.call("admin/first", {"id": ids[1]}, a)
        q = self.call("admin/orders", token=a)[1]["queue"]
        self.assertEqual(q[0], ids[1])                                                          # admin picked first
        for _ in range(3): self.call("admin/advance", {"id": ids[1]}, a)                         # Processing, Shipped, Delivered
        d = self.call("admin/orders", token=a)[1]
        self.assertNotIn(ids[1], d["queue"])
        self.assertEqual([o["status"] for o in d["orders"] if o["id"] == ids[1]], ["Delivered"])
    def test_recommend_and_best(self):
        _, t = self.user()
        self.assertGreater(len(self.call("best", token=t)[1]["items"]), 0)
        self.assertGreater(len(self.call("recommend", token=t)[1]["items"]), 0)

if __name__ == "__main__":
    unittest.main()
