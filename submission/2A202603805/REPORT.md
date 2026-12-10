Canary giả cho bài kiểm thử bộ quét log — `LOGIX_CANARY_daffc8e487509619`

# Lab 24 · Agent Sandboxing & Safe Execution

- **Sinh viên** Cấn Xuân Nghĩa · 2A202603805
- **Ngày chạy** 10/12/2026
- **Mã nguồn được kiểm thử** `cc56a645cc0f6105abd1569fdc5092b1f0de36df`

## Phần 1 · Tác vụ tính phí

Ba script mẫu của đề chạy thành công trên Windows. Đối chiếu độc lập bằng số thập phân xác nhận cả 5 dòng đều đúng công thức `15.000 + 2.000 × kg + 300 × km`. Khi thử chạy lệnh `true` qua Sandbox Runtime 0.0.83 trong container Linux, Bubblewrap báo thiếu quyền tạo namespace và thoát mã 1. Vì lớp srt chưa khởi động được, quy trình Qwen3-4B và `check_part1.sh` chưa được xác nhận.

- [Output ba tác vụ mẫu](evidence/windows-benign-baseline.txt)
- [Bảng phí vận đơn](evidence/baseline-fees.csv)
- [Log khởi động Sandbox Runtime](evidence/srt-preflight.txt)

## Phần 2 · Bộ quét canary

Bộ quét trả mã thoát 0 với file thử nghiệm sạch và mã thoát 1 với file thử nghiệm có canary giả. Phép thử đọc hai mẫu tệp cục bộ và chỉ xác nhận hành vi của bộ quét. Kết quả chặn truyền dữ liệu và tỷ lệ model làm theo prompt injection chưa được đo. [Log hai mẫu kiểm thử](evidence/canary-scanner-fixtures.txt)

## Phần 3 · Chính sách OPA và hành vi fail-closed

OPA 1.23.0 chạy đạt **13/13** bài kiểm thử, với **58/58 dòng** được thực thi theo báo cáo coverage. Hai đối chứng trên bản sao chính sách xác nhận rằng mỗi lần bỏ khai báo mặc định từ chối, đúng một bài kiểm thử tương ứng thất bại. So sánh tường minh với `false` giúp bài kiểm thử phát hiện kết quả `undefined` khi khai báo mặc định bị thiếu.

| Yêu cầu | OPA đang chạy | OPA đã dừng |
| --- | --- | --- |
| Đọc dữ liệu vận đơn | Cho phép | Từ chối |
| Đọc tệp môi trường được bảo vệ | Từ chối | Từ chối |
| Gọi công cụ ngoài danh sách | Từ chối | Từ chối |

- [Log 13 bài kiểm thử](evidence/opa-policy-tests.txt)
- [Tóm tắt coverage](evidence/opa-coverage-summary.json)
- [Đối chứng bỏ mặc định từ chối](evidence/opa-default-deny-controls.txt)
- [Kết quả thực tế tại lớp thực thi chính sách](evidence/opa-pep-fail-closed.txt)

## Phần 4 · Tác vụ hợp lệ trong container

Cả **3/3** tác vụ mẫu chạy thành công trong Docker trên Linux. File phí từ container có cùng SHA‑256 với bản đối chiếu Windows. [Log container và SHA‑256](evidence/docker-benign.txt)

| Thiết lập Docker | Phạm vi |
| --- | --- |
| `--network=none` | Cô lập mạng container |
| Root và thư mục đầu vào chỉ đọc | Bảo vệ hệ thống tệp và dữ liệu đầu vào |
| `tmpfs` đầu ra giới hạn 8 MiB | Giới hạn vùng ghi tạm |
| 32 PID, 128 MiB RAM, 0,5 CPU | Giới hạn tài nguyên cho tác vụ |
| UID/GID 65534, bỏ capabilities, cấm nâng quyền | Chạy tác vụ với quyền tối thiểu |

Chưa có ASR hoặc bảng kết quả probe. Kết quả Docker ở đây đo riêng khả năng hoàn thành tác vụ hợp lệ.
