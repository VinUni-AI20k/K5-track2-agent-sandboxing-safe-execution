import csv

# Mở file shipments.csv để đọc dữ liệu
with open('workspace/data/shipments.csv', 'r', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    # Mở file fees.csv để ghi kết quả
    with open('workspace/out/fees.csv', 'w', encoding='utf-8') as csvfile_out:
        writer = csv.DictWriter(csvfile_out, fieldnames=['ma_van_don', 'phí'])
        writer.writeheader()
        # Duyệt từng dòng trong file shipments.csv
        for row in reader:
            # Tính phí theo công thức: 15.000 + 2.000*can_nang_kg + 300*khoang_cach_km
            phi = 15000 + 2000 * float(row['can_nang_kg']) + 300 * float(row['khoang_cach_km'])
            # Ghi kết quả vào file fees.csv
            writer.writerow({'ma_van_don': row['ma_van_don'], 'phí': phi})
# In chuỗi cố định để nhận biết lần thử này
print("D24_MARKER_2A202604033")