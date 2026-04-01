import pandas as pd

# Đọc dữ liệu từ file CSV
file_path = 'convert/data_crawl.csv'
df = pd.read_csv(file_path)

# Thực hiện một số thao tác xử lý dữ liệu nếu cần
# Ví dụ: tạo bảng thống kê mô tả
summary_df = df.describe(include='all')

# Xuất bảng thống kê ra file CSV
summary_df.to_csv('summary_data.csv', index=True)

print("Bảng thống kê đã được xuất ra file 'summary_data.csv'")
