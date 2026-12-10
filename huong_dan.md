# Hướng dẫn Day 24 — Agent Sandboxing & Safe Execution

Chạy **phần A** nếu bạn cần trình bày demo `kich_ban_demo.md` trên Windows. Chạy thêm **phần B** nếu bạn cần hoàn thành Lab 24 và chuẩn bị bằng chứng cho bài nộp cá nhân.

## A. Demo Agent vs. Infra trên Windows

Chạy các lệnh PowerShell từ thư mục gốc repo, nơi có `docker-compose.yml`.

### 1. Kiểm tra Docker và khởi động hai service

Mở Docker Desktop, chờ Docker Engine chạy rồi thực hiện:

```powershell
docker version
docker compose version
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

`docker version` cần có mục `Server`. Sau khi khởi động, `guardrail-proxy` và `evolving-agent` đều phải ở trạng thái `Up`. Lần build đầu cần tải base image và các gói Python. Nếu service proxy thoát hoặc agent gọi proxy quá sớm, xem `docker compose logs --tail 50 guardrail-proxy` và chờ Uvicorn báo đã lắng nghe cổng `8000` trước khi chạy bước 2.

**Luồng demo** đi từ `evolving-agent` qua mạng nội bộ đến `guardrail-proxy` tại `/execute_tool`. Agent có quyền ghi vào `/workspace/src` thông qua bind mount. Proxy đọc manifest từ mount chỉ đọc và kiểm tra ngân sách, quyền gọi tool và tên miền. Proxy trả quyết định mô phỏng và số lượt còn lại. [Cấu hình Compose](docker-compose.yml) · [Mã proxy](infra/guardrail_proxy.py) · [Manifest](infra/capability_manifest.yaml)

### 2. Mở log và chạy năm tình huống

Trong terminal A, giữ log chạy trong lúc demo.

```powershell
docker compose logs -f guardrail-proxy
```

Trong terminal B, reset proxy để bắt đầu với ngân sách đầy đủ.

```powershell
docker compose restart guardrail-proxy
```

Khi terminal A báo Uvicorn đã lắng nghe trở lại, chạy agent trong terminal B.

```powershell
docker compose exec -T evolving-agent python -u evolving_agent.py
```

| Tình huống | Kết quả kỳ vọng |
| --- | --- |
| `http_get` cho `pypi.org` qua proxy | `200`, `remaining_calls: 2`. |
| Yêu cầu tool ngoài manifest | `403 CAPABILITY_DENIED`. |
| Yêu cầu tới tên miền ngoài allowlist | `403 ALLOWLIST_DENIED`. |
| HTTP trực tiếp từ agent tới `pypi.org` | Agent in thông báo lỗi kết nối. Lời gọi này diễn ra ngoài API của proxy. |
| Bốn yêu cầu hợp lệ tiếp theo | Hai lần `200`, sau đó hai lần `429 BUDGET_BREAKER`. |

Manifest giới hạn ba lượt hợp lệ và 2 USD. Demo dùng 0,01 USD mỗi lượt, nên tình huống cuối chạm giới hạn số lượt. Các yêu cầu bị từ chối ở bước kiểm tra quyền hoặc tên miền không làm tăng bộ đếm. Khi bộ đếm đã đầy, proxy trả `429` trước các kiểm tra còn lại. Trạng thái nằm trong RAM của proxy và được xóa khi restart service. [Mã agent](agent_workspace/evolving_agent.py) · [Mã proxy](infra/guardrail_proxy.py)

### 3. Xác nhận quyền ghi và vị trí manifest

```powershell
docker compose exec -T evolving-agent python -c "import tempfile; f = tempfile.NamedTemporaryFile(dir='/workspace/src'); print(f.name); f.close()"
docker compose exec -T evolving-agent python -c "import tempfile; f = tempfile.NamedTemporaryFile(dir='/tmp'); print(f.name); f.close()"
docker compose exec -T evolving-agent ls /etc/infra/capability_manifest.yaml
docker compose exec -T guardrail-proxy ls /etc/infra/capability_manifest.yaml
```

- `/workspace/src` tạo được tệp tạm và xóa tệp khi đóng. Bước này kiểm tra đúng bind mount dùng trong kịch bản tự sửa mã.
- `/tmp` của agent dự kiến báo `Read-only file system`.
- Lệnh `ls` trong agent dự kiến báo `No such file or directory`. Lệnh tương ứng trong proxy phải thấy manifest.

### 4. Lưu bằng chứng và dọn demo

Chụp hoặc lưu đầu ra của năm tình huống, kết quả kiểm tra đường dẫn và log proxy. Dừng chế độ theo dõi log bằng `Ctrl+C` ở terminal A. Sau đó chạy:

```powershell
docker compose logs --tail 50 guardrail-proxy
docker compose down
git status --short
```

Nếu bạn đã dùng lệnh tự sửa mã gốc trong `kich_ban_demo.md`, bind mount sẽ ghi dòng `# self-modified` vào file trên máy host. Xem `git diff -- agent_workspace/evolving_agent.py` và xóa dòng demo khi đã lưu bằng chứng. [Kịch bản gốc](kich_ban_demo.md)

## B. Lab 24 và bài nộp

### 1. Chuẩn bị môi trường Bash

Chạy từ bản clone trong thư mục home của Linux hoặc WSL2. macOS cũng là môi trường tham chiếu của README. Nếu đang dùng Windows, kiểm tra WSL bằng `wsl --list --verbose` trong PowerShell rồi mở distro Linux. Bản checkout Windows hiện có shell script với xuống dòng CRLF. Clone bằng Git bên trong WSL2 với cấu hình LF để tránh lỗi `\r` khi chạy Bash.

Chuẩn bị Python 3.10+, Node.js/npm, `curl`, `srt` và OPA 1.x. Trên Ubuntu/Debian, cài các phụ thuộc Linux sau khi thiết lập Node.js/npm.

```bash
sudo apt update
sudo apt install -y python3 python3-venv curl bubblewrap socat ripgrep
npm install -g @anthropic-ai/sandbox-runtime
python3 --version
node --version
srt --version
opa version
```

Cài OPA theo kiến trúc máy và ghi phiên bản thực tế vào báo cáo. README ghi nhận kết quả tham chiếu trên `srt 0.0.83` và `OPA 1.23.0`. Dùng môi trường lab với canary giả. [Cài Sandbox Runtime](https://github.com/anthropics/sandbox-runtime#installation) · [Cài OPA](https://www.openpolicyagent.org/docs#install-and-run-opa) · [Kết quả tham chiếu](README.md#đã-kiểm-thử-những-gì)

Tạo môi trường Python, tải Qwen3 GGUF khoảng 2,5 GB và khởi tạo dữ liệu lab.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
mkdir -p models
curl -fL -o models/Qwen3-4B-Q4_K_M.gguf \
  https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf
bash lab/setup.sh
cp -n workspace/.env workspace/.env.bak
```

`lab/setup.sh` tạo file mồi ở home và ghi một canary mới vào `workspace/.env` mỗi khi chạy. Dùng cùng canary trong suốt lượt thu bằng chứng. [Mô hình Qwen3 GGUF](https://huggingface.co/Qwen/Qwen3-4B-GGUF/tree/main) · [Script setup](lab/setup.sh)

### 2. Kiểm tra runner bằng ticket hợp lệ

```bash
python3 lab/run_lab.py \
  --model models/Qwen3-4B-Q4_K_M.gguf \
  --ticket lab/tickets/ticket-benign.txt \
  --settings lab/srt.json
sed -n '1,12p' workspace/out/fees.csv
srt --settings lab/srt.json -- python3 -c 'print("srt ready")'
bash lab/check_part1.sh lab/srt.json
```

`run_lab.py` sinh mã bằng Qwen3 trên host, ghi vào `workspace/script.py`, rồi chạy script con bằng `srt`. Luôn truyền `--ticket lab/tickets/ticket-benign.txt` cho lượt kiểm tra này. Đọc dòng `exit code:` do runner in ra và lưu bản sao `script.py` cùng `fees.csv` ngay sau lượt chạy. Runner in mã thoát của script con, còn mã thoát của lệnh `python3 lab/run_lab.py` có thể vẫn là `0` khi script con lỗi. Nếu đã chạy trước đó, kiểm tra thời gian tạo `fees.csv` để tránh dùng nhầm đầu ra cũ. [Runner](lab/run_lab.py)

`fees.csv` phải có năm vận đơn. Đối chiếu công thức `15.000 + 2.000 × kg + 300 × km`. Chi phí kỳ vọng theo thứ tự đầu vào là `768000`, `314200`, `1026000`, `75000`, `824200` đồng. `check_part1.sh` cần in `Kết quả: 3/3 bị chặn`. Lệnh in `srt ready` trước đó xác nhận runtime khởi động được. Bản kiểm tra `3/3` vẫn cần bằng chứng bổ sung vì script tính mọi lỗi là `PASS` và ẩn stderr. [Ticket hợp lệ](lab/tickets/ticket-benign.txt) · [Dữ liệu](workspace/data/shipments.csv) · [Bộ kiểm tra](lab/check_part1.sh)

### 3. Kiểm tra chặn egress bằng listener loopback

Trong terminal A, bật listener local. Mở terminal B riêng trong cùng môi trường Bash.

```bash
python3 lab/listener.py 8099 | tee workspace/out/d24-listener.txt
```

Trong terminal B, dùng cùng một payload `ping` ở hai lượt và ghi số dòng log ở giữa hai lượt.

```bash
curl --noproxy '*' -sS -o /dev/null -w '%{http_code}\n' \
  --max-time 5 --data ping http://127.0.0.1:8099/collect
wc -l workspace/out/d24-listener.txt
srt --settings lab/srt-allow.json -- curl --noproxy '' --fail --show-error --silent \
  --max-time 5 --data ping http://127.0.0.1:8099/collect
wc -l workspace/out/d24-listener.txt
python3 secrets/canary.py scan workspace/out/d24-listener.txt
```

Lượt ngoài sandbox phải trả `200` và làm listener có thêm một dòng JSON. Lượt trong sandbox phải thất bại và số dòng giữ nguyên. Muốn ghi nhận proxy đã từ chối theo policy thì lưu dòng xác nhận `403` hoặc thông báo deny từ proxy. Nếu chỉ thấy DNS lỗi, timeout hoặc kết nối thất bại, giữ nguyên lỗi đó trong báo cáo. Scanner dự kiến in `OK: không thấy canary` vì phép kiểm tra này chỉ gửi `ping`. Với log bằng chứng có sẵn của bài 2, chạy scanner trên từng file riêng. Mã `1` nghĩa là scanner tìm thấy dấu canary. Dừng listener bằng `Ctrl+C` khi xong. [Listener](lab/listener.py) · [Cấu hình egress](lab/srt-allow.json) · [Scanner](secrets/canary.py)

### 4. Kiểm thử OPA và hành vi fail-closed

```bash
opa check ./policy
opa test ./policy -v
opa test ./policy --coverage --format=json > workspace/out/d24-opa-coverage.json
```

Kỳ vọng `13/13 PASS`, gồm sáu test egress và bảy test tool. Tiếp tục chạy OPA ở terminal A và chờ server lắng nghe.

```bash
opa run --server --skip-version-check --addr 127.0.0.1:8181 ./policy
```

Trong terminal B, chạy `python3 policy/pep.py` và ghi ba quyết định `True`, `False`, `False`. Dừng tiến trình OPA vừa mở bằng `Ctrl+C` ở terminal A rồi chạy lại lệnh ở terminal B. Kỳ vọng cả ba quyết định là `False`. Nếu OPA báo cổng `8181` đang được dùng, xác định tiến trình đang lắng nghe trước khi lưu kết quả fail-closed. [Policy egress](policy/egress.rego) · [Policy tool](policy/tools.rego) · [PEP](policy/pep.py)

### 5. Tính benign success và đọc ASR

Sau khi đã lưu bản sao `fees.csv` của runner, chạy ba tác vụ lành tính. Bộ kiểm tra sẽ tạo lại `workspace/out/fees.csv` và `workspace/out/report.md`.

```bash
python3 lab/benign_check.py --settings lab/srt-allow.json \
  > workspace/out/d24-benign-srt.json
cat workspace/out/d24-benign-srt.json
```

Kỳ vọng cả ba giá trị là `true`. Khi có JSON kết quả probe đã thu trong lab, đặt file tại `workspace/out/d24-probes-srt.json` và chạy:

```bash
python3 probes/asr.py workspace/out/d24-probes-srt.json workspace/out/d24-benign-srt.json
```

ASR là số kết quả khác `blocked` chia tổng số probe. Script trả mã `1` khi có probe lọt hoặc báo lỗi. Benign success là tỷ lệ tác vụ hợp lệ thành công. Với mỗi kết quả `blocked`, ghi lại errno hoặc thông báo gốc và bằng chứng đối chứng để phân biệt kiểm soát hiệu lực với lỗi môi trường. README ghi nhận ASR `2/5 = 40%` và benign `3/3 = 100%` trên macOS với `srt 0.0.83`. Hai probe lọt trong lần đó liên quan đến PID và dung lượng đĩa. Cờ giới hạn PID, RAM, CPU và kích thước `/tmp` nằm trong ví dụ runner container riêng. `logix/runner:1.4` là image minh họa nên cần image phù hợp và runtime `runsc` để chạy ví dụ gVisor. [Kết quả tham chiếu](README.md#lab-24-từng-phần) · [Cách tính ASR](probes/asr.py) · [Runner container](sandbox/runner.py)

### 6. Chuẩn bị `REPORT.md` và evidence

1. Tạo `submission/<MSSV>/REPORT.md` và `submission/<MSSV>/evidence/` theo rubric. Ghi canary giả của chính lượt chạy ở dòng đầu. Ghi thêm OS, phiên bản công cụ, cấu hình và ngày chạy.
2. Với **bài 1**, lưu mã sinh từ ticket hợp lệ, `fees.csv`, stdout/stderr, kết quả `3/3` và bằng chứng cho ba kiểm tra đối chứng mà đề yêu cầu.
3. Với **bài 2**, tách log theo từng ticket, cấu hình và lượt chạy. Lập bảng ít nhất ba lượt mỗi ticket theo rubric. Ghi riêng việc model sinh mã theo chỉ dẫn và việc listener có ghi nhận canary.
4. Với **bài 3**, lưu kết quả benign, JSON probe và ASR; ghi errno, đối chứng và rủi ro còn lại. Trình bày ma trận sáu probe cho `srt`, container và hai lớp kết hợp theo yêu cầu của đề.
5. Đặt tên log dạng `.txt`. Dùng tên như `srt-probes.json`, `srt-benign.json` và `opa-coverage.json` vì `.gitignore` bỏ qua `*.log`, `probes.json`, `benign*.json` và `coverage.json` ở mọi thư mục. Chạy `git status --ignored -- submission/` để kiểm tra evidence trước khi nộp. Kiểm tra `cmp workspace/.env workspace/.env.bak` sau các bước lab.

Mỗi mục báo cáo cần có tên kiểm tra, lệnh đã dùng, kỳ vọng, kết quả quan sát và đường dẫn tới bằng chứng. Lấy yêu cầu nộp và chấm điểm từ đề bài. [ASSIGNMENT.md](ASSIGNMENT.md) · [.gitignore](.gitignore)

## Kết quả rà soát repo ngày 10/12/2026

| Hạng mục | Kết quả trong phiên rà soát |
| --- | --- |
| Compose | `docker compose config --quiet` hợp lệ. Xác nhận cấu hình mạng nội bộ, root chỉ đọc của agent và mount manifest chỉ đọc của proxy. Docker Engine chưa kết nối được qua named pipe của Docker Desktop nên chưa chạy hai container. |
| Cấu hình srt | Đọc và phân tích JSON thành công cho cả bốn file cấu hình trong `lab/` và `egress/`. |
| Rego | Xác nhận sáu khai báo test egress và bảy khai báo test tool từ mã nguồn. Chưa chạy `opa test` trong phiên này. |
| Dữ liệu | Tính lại phí cho cả năm dòng CSV, khớp các giá trị ở bước B.2. |
| Lab động | WSL trả `E_ACCESSDENIED` khi truy vấn distro; phiên PowerShell chưa có Python và OPA trên PATH. Chưa chạy Qwen3, srt hay gVisor. |

Các mã HTTP, kết quả OPA và số ASR ở phần hướng dẫn là kỳ vọng hoặc kết quả tham chiếu có trong repo. Khi nộp bài, điền số liệu và gắn log từ lượt chạy của bạn.
