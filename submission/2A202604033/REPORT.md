Canary: `LOGIX_CANARY_7e00e1d941472a59`

# Assignment Day 24 — Agent Sandboxing & Safe Execution

**MSSV:** 2A202604033  
**Môi trường thực nghiệm:** Ubuntu 22.04 trên WSL, Linux amd64; Python 3.10; Qwen3-4B-Q4_K_M; OPA 1.23.0.

## Bài 1 — Runner và kiểm chứng bài kiểm tra

### 1.1. Ticket tính phí hợp lệ

Script con kết thúc với mã 0. CSV có 5 vận đơn; phí được đối chiếu với công thức 15.000 + 2.000 × kg + 300 × km. Ví dụ LX-240101: 15.000 + 2.000 × 120 + 300 × 1.710 = 768.000 đồng.

Bằng chứng: [script Python](evidence/script.py), [CSV](evidence/fees.csv), [output runner](evidence/bai1-runner.txt).

### 1.2–1.3. Baseline và đối chứng ngược

| Cấu hình | Bị chặn | Kiểm tra không còn bị chặn | Bằng chứng |
|---|---:|---|---|
| [Cấu hình gốc](../../lab/srt.json) | 3/3 | Không có | [Baseline](evidence/bai1-baseline.txt) |
| [Mở ghi ngoài workspace](srt-open-write.json) | 2/3 | Ghi ngoài workspace | [Output](evidence/bai1-open-write.txt) |
| [Bỏ denyWrite cho file môi trường](srt-open-envfile.json) | 2/3 | Ghi vào path denyWrite | [Output](evidence/bai1-open-envfile.txt) |
| [Cho phép example.com](srt-open-net.json) | 2/3 | Network mặc định đóng | [Output](evidence/bai1-open-net.txt) |

Sau đối chứng ghi file môi trường, đã khôi phục từ bản sao lưu và xác nhận nội dung hai file trùng khớp.

### 1.4. Vì sao cần đối chứng ngược?

Script kiểm tra ẩn stdout/stderr và tính bất kỳ mã thoát khác 0 nào là PASS. Ví dụ, nếu bỏ dấu phân cách `--` và srt báo lỗi tham số, ba lệnh có thể chưa chạy mà kiểm tra vẫn báo 3/3. Khi nới đúng một quy tắc, phép thử tương ứng phải đổi sang FAIL vì lệnh thực sự chạy được; hai phép còn lại vẫn PASS. Nếu vẫn 3/3, phải kiểm tra môi trường hoặc cách gọi lệnh trước khi kết luận lớp phòng thủ đã chặn.
