import sqlite3
import unidecode
import json

DB_PATH = "data_crawl.db"
MAPPING_FILE = "mappings.json"

def generate_mapping():
    """Truy vấn database và lưu mapping mở rộng vào file JSON"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT major_name, industry_group FROM data")
    rows = cursor.fetchall()
    conn.close()

    mapping = {}
    for major_name, industry_group in rows:
        full_name = major_name.strip()
        no_accent = unidecode.unidecode(full_name).upper()  # Bỏ dấu, viết hoa
        short_name = "".join([word[0] for word in full_name.split()]).upper()  # Viết tắt chữ hoa
        short_name_lower = short_name.lower()  # Viết tắt chữ thường
        no_space = no_accent.replace(" ", "")  # Không dấu, không cách
        no_accent_lower = unidecode.unidecode(full_name).lower()  # Không dấu, chữ thường
        no_space_lower = no_accent_lower.replace(" ", "")  # Không dấu, không cách, chữ thường
        short_name_no_accent = unidecode.unidecode(short_name)  # Viết tắt không dấu chữ hoa
        short_name_no_accent_lower = short_name_no_accent.lower()  # Viết tắt không dấu chữ thường

        # Tạo mapping với nhiều dạng nhập
        mapping[full_name] = {"major_name": full_name, "industry_group": industry_group}  # Đúng nguyên bản
        mapping[full_name.upper()] = {"major_name": full_name, "industry_group": industry_group}  # Viết hoa
        mapping[full_name.lower()] = {"major_name": full_name, "industry_group": industry_group}  # Viết thường
        mapping[no_accent] = {"major_name": full_name, "industry_group": industry_group}  # Không dấu
        mapping[no_accent_lower] = {"major_name": full_name, "industry_group": industry_group}  # Không dấu, chữ thường
        mapping[no_space] = {"major_name": full_name, "industry_group": industry_group}  # Không dấu, không cách
        mapping[no_space_lower] = {"major_name": full_name, "industry_group": industry_group}  # Không dấu, không cách, chữ thường
        mapping[short_name] = {"major_name": full_name, "industry_group": industry_group}  # Viết tắt chữ hoa
        mapping[short_name_lower] = {"major_name": full_name, "industry_group": industry_group}  # Viết tắt chữ thường
        mapping[short_name_no_accent] = {"major_name": full_name, "industry_group": industry_group}  # Viết tắt không dấu chữ hoa
        mapping[short_name_no_accent_lower] = {"major_name": full_name, "industry_group": industry_group}  # Viết tắt không dấu chữ thường

    # Lưu vào file JSON
    with open(MAPPING_FILE, "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=4, ensure_ascii=False)
    print("Mapping mở rộng đã được lưu vào mapping.json")

# Chạy để tạo file JSON
if __name__ == "__main__":
    generate_mapping()
