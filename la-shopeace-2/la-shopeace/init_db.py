# Tạo database và nạp shopee_cleaned.csv (chạy một lần)
import data.database as db

if __name__ == "__main__":
    db.init()
    print("Database ready")
