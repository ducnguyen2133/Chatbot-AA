import json

# Đọc file mapping.json hiện tại
mapping_path = "mapping.json"

with open(mapping_path, "r", encoding="utf-8") as f:
    mapping_data = json.load(f)

# Tạo cấu trúc mapping tối ưu
optimized_mapping = {}

for key, value in mapping_data.items():
    major_name = value["major_name"]
    
    if major_name not in optimized_mapping:
        optimized_mapping[major_name] = {
            "major_name": major_name,
            "industry_group": value["industry_group"],
            "aliases": []
        }
    
    # Thêm key vào danh sách aliases nếu chưa có
    if key not in optimized_mapping[major_name]["aliases"]:
        optimized_mapping[major_name]["aliases"].append(key)

# Lưu lại file mới
optimized_mapping_path = "mapping_optimized.json"

with open(optimized_mapping_path, "w", encoding="utf-8") as f:
    json.dump(optimized_mapping, f, ensure_ascii=False, indent=4)

optimized_mapping_path
