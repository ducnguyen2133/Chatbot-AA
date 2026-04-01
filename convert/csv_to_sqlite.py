import sqlite3
import pandas as pd
import time

# Đọc file CSV
csv_file = "F:\Project\Chatbot-AA\convert\data_crawl.csv"  # Đảm bảo file này nằm trong cùng thư mục với convert.py
db_file = "data_crawl.db"

# Đọc dữ liệu từ CSV vào DataFrame
df = pd.read_csv(csv_file)

# Kết nối tới SQLite (hoặc tạo mới nếu chưa có)
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# Tạo bảng với các cột từ CSV
columns = ", ".join([f'"{col}" TEXT' for col in df.columns])
create_table_query = f"CREATE TABLE IF NOT EXISTS data ({columns});"
cursor.execute(create_table_query)

# Chèn dữ liệu vào bảng
df.to_sql("data", conn, if_exists="replace", index=False)

# Lưu và đóng kết nối
conn.commit()
conn.close()

print("Chuyển đổi CSV sang SQLite thành công!")
