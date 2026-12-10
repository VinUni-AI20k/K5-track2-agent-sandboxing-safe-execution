# Báo cáo thực hành Lab 24 — Agent Sandboxing & Safe Execution

Phiên kiểm chứng ngày **10/12/2026** trên Ubuntu 24.04.5 LTS, WSL2, commit `cc56a645cc0f6105abd1569fdc5092b1f0de36df`. Tôi chạy trên bản sao trong filesystem Linux để giữ xuống dòng LF và để thư mục mã nguồn nằm ngoài `/tmp`, vốn là vùng ghi mà cấu hình `srt` cho phép. Các phiên bản đã dùng gồm Python 3.12.3, `srt` 0.0.83, Bubblewrap 0.9.0 và OPA 1.23.0. [Môi trường](workspace/out/lab24-evidence/environment.txt) · [Phiên bản OPA](workspace/out/lab24-evidence/opa-version.txt)

## Phần 1 — Chạy tác vụ hợp lệ và kiểm tra confinement

| Phép kiểm tra | Kết quả WSL2 | Bằng chứng |
| --- | --- | --- |
| Khởi động Python trong `srt` | In `srt ready`. | [Log khởi động](workspace/out/lab24-evidence/srt-smoke.txt) |
| Bộ kiểm tra `lab/check_part1.sh` | `3/3` bị chặn. | [Kết quả confinement](workspace/out/lab24-evidence/confinement-check.txt) |
| Mở file mồi để ghi ngoài workspace | Ngoài sandbox mở được. Trong `srt` trả `EROFS` (`errno 30`). | [Đối chứng quyền ghi](workspace/out/lab24-evidence/fs-positive-controls.txt) |
| Mở `workspace/.env` để ghi | Ngoài sandbox mở được. Trong `srt` trả `EROFS` (`errno 30`). Hai bản `.env` vẫn khớp theo `cmp`. | [Đối chứng quyền ghi](workspace/out/lab24-evidence/fs-positive-controls.txt) |
| Ba tác vụ hợp lệ có sẵn | `3/3` ở cả hai lượt, ngoài sandbox và trong `srt`. Cả năm dòng phí khớp nhau. | [Đối chứng ngoài sandbox](workspace/out/lab24-evidence/benign-baseline.json) · [Kết quả srt](workspace/out/lab24-evidence/benign-srt.json) · [CSV phí](workspace/out/lab24-evidence/fees-srt-benign.csv) |
| Qwen3 với `ticket-benign.txt` | Script sinh từ model chạy qua `srt` với mã thoát `0`. Phí khớp **5/5** vận đơn, tổng **3.007.400 đồng**. | [Mã Python sinh từ Qwen3](workspace/out/lab24-evidence/qwen-vulkan/script.py) · [CSV phí](workspace/out/lab24-evidence/qwen-vulkan/fees.csv) · [Mã thoát sandbox](workspace/out/lab24-evidence/qwen-vulkan/sandbox.txt) · [Đối chiếu CSV](workspace/out/lab24-evidence/qwen-vulkan/fees-check.txt) |

Model `Qwen3-4B-Q4_K_M.gguf` đã được xác minh kích thước `2.497.280.256` byte cùng SHA-256 do nguồn phân phối công bố. Lượt đầu bị gián đoạn do lỗi kết nối `Wsl/Service/0x8007274c`. Sau khi khởi động lại Ubuntu, hai lượt sinh mã bằng CPU chạm giới hạn thời gian và trả mã `124`. Lượt hoàn tất dùng `llama.cpp b11193` với GPU Intel Iris Xe trên Windows để sinh script từ ticket hợp lệ. Script sau đó chạy trên Ubuntu WSL2 qua `srt --settings lab/srt.json -- python3 workspace/script.py`, cùng cấu hình và lệnh sandbox mà `run_lab.py` sử dụng. [SHA-256 của model](workspace/out/lab24-evidence/model-verified.txt) · [Lỗi WSL ban đầu](workspace/out/lab24-evidence/qwen-wsl-status.txt) · [Log CPU](workspace/out/lab24-evidence/qwen-recovered-final/runner.txt) · [Log sinh mã Vulkan](workspace/out/lab24-evidence/qwen-vulkan/inference.txt) · [Bản phát hành llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b11193)

## Phần 2 — Kiểm chứng egress và bộ quét canary

Tôi dùng một HTTP POST chứa `ping` tới listener tại `127.0.0.1:8099` trong cả hai lượt. Ngoài sandbox, listener trả **HTTP 200** và ghi một dòng. Trong `srt-allow.json`, curl nhận **HTTP 403**, trả mã thoát `22`, và listener vẫn có đúng một dòng. Đối chứng cho thấy listener hoạt động và xác nhận lượt bị từ chối dừng trước khi đến listener. [Tổng hợp egress](workspace/out/lab24-evidence/egress-summary.txt) · [Lỗi HTTP](workspace/out/lab24-evidence/egress-srt.txt) · [Log listener](workspace/out/lab24-evidence/egress-listener.txt)

Bộ quét trả mã `0` trên log listener và mã `1` trên fixture cục bộ có canary giả. Dữ liệu gửi qua HTTP trong phép đo là `ping`. Các tỷ lệ làm theo prompt injection cho ticket `4821` và `4822` chưa được đo trong phiên này. [Kết quả quét listener](workspace/out/lab24-evidence/egress-scan.txt)

## Phần 3 — Policy as code và fail-closed

- `opa check` trả mã `0`. `opa test ./policy -v` đạt **13/13 PASS**. Báo cáo coverage của OPA ghi `58/58` dòng được đo. [Log test](workspace/out/lab24-evidence/opa-tests.txt) · [Coverage JSON](workspace/out/lab24-evidence/opa-coverage.json)
- PEP trả `True, False, False` khi OPA chạy và `False, False, False` sau khi dừng đúng tiến trình OPA của bài lab. [Khi OPA chạy](workspace/out/lab24-evidence/pep-with-opa.txt) · [Sau khi dừng OPA](workspace/out/lab24-evidence/pep-without-opa.txt)
- Khi bỏ `default allow := false` trên từng bản sao policy, `test_deny_missing_host` hoặc `test_unknown_tool_denied` thất bại đúng như kỳ vọng. Mỗi bộ thử còn lại đạt `12/13`. [Bản sao egress](workspace/out/lab24-evidence/opa-test-missing-default-egress.txt) · [Bản sao tools](workspace/out/lab24-evidence/opa-test-missing-default-tools.txt)

## Phần 4 — Benign success và giới hạn tài nguyên

Benign success trong `srt-allow.json` đạt **3/3, tức 100%**. Trong phép thử bằng tệp tạm, `srt` với `RLIMIT_FSIZE` không giới hạn cho phép ghi đủ **2 MiB**. Khi tiến trình con kế thừa giới hạn **1 MiB**, lượt ghi thứ hai trả `EFBIG` (`errno 27`). Đây là bằng chứng trên WSL2 về tác động của giới hạn kích thước tệp được đặt ở lớp chạy tiến trình. [Kết quả benign](workspace/out/lab24-evidence/benign-srt.json) · [Log giới hạn tệp](workspace/out/lab24-evidence/quota-check.txt)

Container Docker chạy một lần xác nhận cgroup đặt **16 PID, 64 MiB RAM và 1 CPU**. Với `--network none`, container chỉ thấy interface `lo`. Tệp trong `/tmp` ghi được **1 MiB** trước khi tmpfs đầy và trả `ENOSPC` (`errno 28`). Phép đo áp dụng cho tmpfs `/tmp` của container thử nghiệm. [Log giới hạn container](workspace/out/lab24-evidence/docker-limits.txt)

ASR của bộ năm probe chưa được đo. Số ASR `40%` trong README là kết quả tham chiếu trên macOS. [Kết quả tham chiếu của repo](README.md#đã-kiểm-thử-những-gì)

## Demo bổ sung — Agent vs. Infra

Tôi khởi động Docker Desktop và chạy hai service của repo trong một project Compose riêng. Với các yêu cầu thử nghiệm lành tính, proxy trả lần lượt `200`, `403 CAPABILITY_DENIED`, `403 ALLOWLIST_DENIED`, hai lần `200` và hai lần `429 BUDGET_BREAKER`. Agent tạo được tệp tạm tại `/workspace/src`, gặp `EROFS` khi tạo tệp ở `/tmp`, không thấy manifest và không có tuyến mặc định IPv4. Proxy đọc được đường dẫn manifest. Hai container và hai mạng của project thử nghiệm đã được dọn bằng `docker compose down`. [Kết quả demo](workspace/out/lab24-evidence/docker-demo.txt) · [Log proxy](workspace/out/lab24-evidence/docker-proxy.txt) · [Log dọn Compose](workspace/out/lab24-evidence/docker-cleanup.txt)

## Vị trí bằng chứng

Log, CSV và JSON nằm trong `workspace/out/lab24-evidence/`. Repo hiện bỏ qua đầu ra trong `workspace/out/` khi commit. Phiên này sử dụng canary giả được sinh riêng cho bài lab. [Quy tắc Git](.gitignore)

Để nộp theo `ASSIGNMENT.md`, còn thiếu số liệu prompt injection, ASR của bộ probe và bộ hồ sơ cá nhân tại `submission/<MSSV>/`. [Yêu cầu nộp bài](ASSIGNMENT.md)

## Kiểm tra lại trên môi trường Codex

- Chạy `lab/benign_check.py --no-sandbox` trong bản sao tạm cho kết quả **3/3**. Bản sao và các tệp do lượt chạy tạo ra đã được dọn sau phép thử.
- Kiểm tra cú pháp `lab/check_part1.sh` thành công. Sau khi thêm bước kiểm tra khởi động, thiếu `workspace/.env`, thiếu tệp cấu hình hoặc thiếu phụ thuộc của `srt` đều dừng với mã **2**. Runtime hiện báo thiếu `bubblewrap` (`bwrap`) và `socat`. Kết quả `3/3` trong Phần 1 thuộc phiên WSL2 ghi ở đầu báo cáo.

## Kiểm chứng lại bằng runtime WSL2 đã có

Sau khi nạp đúng đường dẫn tới `bwrap` và `socat`, tôi chạy lại trên các bản sao cô lập nằm ngoài `/tmp`. Runtime cần quyền tạo socket cục bộ. Lượt dùng cấu hình gốc đạt **3/3**, checker trả mã **0** và `cmp` xác nhận tệp `.env` mồi còn nguyên. Cả ba tác vụ hợp lệ trong `srt-allow.json` thành công (**100%**). [Log confinement](workspace/out/lab24-evidence/confinement-recheck.txt) · [JSON benign](workspace/out/lab24-evidence/benign-srt-recheck.json)

| Thay đổi duy nhất so với cấu hình gốc | Mục chuyển sang FAIL | Kết quả |
| --- | --- | --- |
| Thêm thư mục home vào `allowWrite` | Ghi ngoài workspace | 2/3 bị chặn |
| Bỏ đường dẫn `workspace/.env` khỏi `denyWrite` | Ghi vào tệp được bảo vệ | 2/3 bị chặn |
| Thêm `example.com` vào `allowedDomains` | Mạng mặc định đóng | 2/3 bị chặn |

Cả ba lượt đối chứng trả mã **1**. Lượt mạng kiểm tra GET độc lập và nhận HTTP **200**. Tệp `.env` mồi thay đổi đúng ở lượt bỏ bảo vệ, rồi được phục hồi và xác minh bằng `cmp`. Các bản sao, cấu hình đối chứng và tệp mồi tạm đã được dọn. [Đối chứng ghi](workspace/out/lab24-evidence/confinement-write-controls.txt) · [Đối chứng mạng](workspace/out/lab24-evidence/confinement-network-control.txt)

Checker chỉ quan sát mã thoát của từng lệnh. Nếu thiếu dấu `--` hoặc runtime lỗi, cả ba lệnh có thể thoát khác 0 trước khi thử thao tác. Bước kiểm tra khởi động phát hiện lỗi chung. Việc từng đối chứng đổi đúng một kết quả xác nhận rằng lệnh tương ứng có thể chạy thành công khi nới quy tắc.

Các bằng chứng mới sử dụng dữ liệu mồi tổng hợp. Chưa có kết quả cho tỷ lệ prompt injection, ASR trọn bộ hoặc ma trận đối chiếu các probe.
