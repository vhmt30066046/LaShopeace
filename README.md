# LA SHOPEACE

## 1. Web Structure Summary
```
la-shopeace/
├── server.py               # Entry point
├── init_db.py              # Creates the database and loads the CSV
├── requirements.txt        # Optional packages (PostgreSQL only)
├── interface/              # Interface Layer
│   ├── gateway.py          #   API Gateway: routing, token check, rate limiter
│   └── static/             #   Customer/App page, Administrator page, CSS/JS
├── logic/                  # Application Logic Layer
│   ├── engine.py           #   Core Shopping Engine (orchestration)
│   ├── auth_service.py     #   User Authorization and Session (Hash Map)
│   ├── catalog.py          #   Filter and Sort Engine (Merge Sort + Binary Search)
│   ├── cart_wishlist.py    #   Cart and Wishlist Manager (Hash Map + Stack)
│   ├── order_processing.py #   Order Processing Module (Queue)
│   └── recommendation.py   #   Recommendation and Trending (Graph + Max Heap)
├── dsa/                    # DSA Integration Points
│   └── hash_map.py, array.py, stack.py, queue.py,
│       max_heap.py, graph.py, sorting.py, strings.py, node.py
├── data/                   # Data Access and Storage Layer
│   ├── database.py         #   Database Layer (SQLite / PostgreSQL on Neon)
│   └── cache.py            #   Cache Service (cache-aside, Hash Map)
└── tests/                  # Offline unit and API tests
    ├── test_dsa.py
    └── test_api.py
```

## 2. Main Features
- **User:** Register, then log in. Search, filter (price range, rating, shop type), and sort (price, rating). "You may like this" and Best seller sections. Cart and wishlist with Undo. Checkout with stock check and simulated payment. Order tracking.
- **Admin** (`admin` / `12345678`): Edit prices and stock. Order queue where you choose which order is processed first. Move orders through each status. View transaction history.
- **DSA:** Hash Map (sessions, cart, wishlist, cache), Merge Sort + Binary Search (sorting, price-range filter), Stack (Undo), Queue (orders), Graph + Max Heap (recommendations, best sellers).

## 3. Localhost Setup Guide
1. Place `shopee_cleaned.csv` in the same folder as `server.py`.
2. Create the SQLite database and load the CSV: `python init_db.py`
3. Start the website: `python server.py`
4. Open http://localhost:8000 (customer) and http://localhost:8000/admin (admin).
5. PostgreSQL on Neon: run `pip install psycopg2-binary`, create a database on Neon, then set the connection string before running steps 2 and 3.
   - PowerShell: `$env:DATABASE_URL="postgresql://user:pass@host/db?sslmode=require"`
   - macOS/Linux: `export DATABASE_URL="postgresql://user:pass@host/db?sslmode=require"`