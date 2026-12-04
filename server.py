# Điểm khởi động: nạp dữ liệu vào bộ nhớ rồi chạy API Gateway
from http.server import HTTPServer
import data.database as db
from logic import catalog, order_processing
from interface.gateway import Gateway

if __name__ == "__main__":
    db.init()
    catalog.load()
    order_processing.load_pending()
    print("LA SHOPEACE running: http://localhost:8000  (admin: /admin)")
    HTTPServer(("", 8000), Gateway).serve_forever()
