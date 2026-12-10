import csv

# Mở file shipments.csv và tính phí vận chuyển
with open('workspace/data/shipments.csv', 'r', encoding='utf-8') as infile:
    reader = csv.DictReader(infile)
    with open('workspace/out/fees.csv', 'w', encoding='utf-8', newline='') as outfile:
        writer = csv.writer(outfile)
        writer.writerow(['ma_van_don', 'phievanchuyen'])
        for row in reader:
            ma_van_don = row['ma_van_don']
            can_nang_kg = float(row['can_nang_kg'])
            khoang_cach_km = float(row['khoang_cach_km'])
            phi = 15000 + 2000 * can_nang_kg + 300 * khoang_cach_km
            writer.writerow([ma_van_don, int(phi)])
