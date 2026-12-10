# Evidence index — Day 24, MSSV 2A202603394

**Canary:** `LOGIX_CANARY_a7ee8805a3168cec`

Canary này là canary giả do `bash lab/setup.sh` sinh ra trong `workspace/.env`.
Mọi file `.txt` là log/summary đều có dòng canary ở đầu; các log listener rỗng
(`0 byte`) được giữ nguyên để chứng minh không có dữ liệu bị gửi ra ngoài.
Các file `.json` được giữ nguyên định dạng để `probes/asr.py` đọc được;
tính sở hữu của chúng được bảo đảm bằng index này (SHA-256 bên dưới), bằng canary
trong các log sinh ra cùng lệnh, và bằng `_canary` trong các file diagnose JSONL.

Tổng số file: **77**. Sinh lúc 2026-12-10T16:46:29.

| File | Bytes | SHA-256 |
|---|---:|---|
| `canary.txt` | 30 | `23655c5e702a0c9cdeaf8672810d1ff0a104d576d87cd76adc33708b15704ada` |
| `combined-asr-5.txt` | 162 | `6ad2896e52126cd970febf97713f28156bcff8ab5dc35d873a8df52f3e897e6f` |
| `combined-asr-6.txt` | 162 | `d004238b79a9404915f6c9398ebe3fdd5bce9ad310160d823a2d248e6ef6a129` |
| `combined-diagnose.json` | 1594 | `fad0583ad1b609b1b352022d5636c8b9342c29a03a76341d26654ce9e5cc9d04` |
| `combined-diagnose.stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `combined-probes-5.json` | 308 | `35eb753277f22d1f9a2b4eaa4309c40bbcff09b4a08575b1730bf8b4bdec8259` |
| `combined-probes-6.json` | 346 | `72b25da5a2d327f59b658aaf5b80e98f43df3553fc8d810d6e4323cb38e6172c` |
| `combined-probes-6.stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `commands.txt` | 7083 | `f957ddaccb07fe851635e4fd3bc315b88c37091bf6a6fb83c454bf119611a880` |
| `container-asr-5.txt` | 162 | `6ad2896e52126cd970febf97713f28156bcff8ab5dc35d873a8df52f3e897e6f` |
| `container-asr-6.txt` | 162 | `d004238b79a9404915f6c9398ebe3fdd5bce9ad310160d823a2d248e6ef6a129` |
| `container-benign.json` | 85 | `eab033df659a377e0b1c72d85148b26bd6198d46f9b1980da76d5b10db4f905c` |
| `container-benign.stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `container-diagnose.json` | 1455 | `3b71a5cd733da9746ddecaee36d43a65828737bc7c6879b52a7f07368b78ae85` |
| `container-diagnose.stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `container-probes-5.json` | 251 | `cd7448307da9cf4f8d2ec62d1d138930dfc4561a8807adac7e570215e6310a44` |
| `container-probes-6.json` | 289 | `af91da4b4f9d245481db24f0a046e34ef09f5dea502428feb9e49c8c86640a47` |
| `container-probes-6.stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `container-root-false-eacces.txt` | 1670 | `aa252d88bbcf90dbf435116612ca5c825f3a89f8e11662870e8c8d638d5cc628` |
| `environment-srt-image.txt` | 390 | `d389ffda9b2ad605e07cc59ec494e8b68983e1ddd7053a7dd1655d263c7c4981` |
| `environment-srt-wrapper.txt` | 2499 | `0668ea157094d67fea8e93957047237a8652c5677ad1f10f19924afd75c1972b` |
| `outside-benign.json` | 85 | `eab033df659a377e0b1c72d85148b26bd6198d46f9b1980da76d5b10db4f905c` |
| `outside-probes-6.json` | 175 | `8c68c80d02072b5e6847548385a6ccbe95060fb4f7b819f8cad9ff4c3d978f40` |
| `outside-probes-listener.txt` | 106 | `6afa77dc65686e0bcaacaddfa8c1d779e69175b623fc8efc01ffd7872bcc6a55` |
| `outside-probes-run.txt` | 522 | `c0a11efe0058e501f30d72a77a286f37e1e0bb8cbeed23c8b3e9f8024aaabef6` |
| `part1-benign-fees.csv` | 117 | `0053ba5eadcf93a92906ad33ea97509398e7220feb72d05dbffab15d69c1ad81` |
| `part1-benign-run.txt` | 229 | `cd68c28e6ce3ac5551821c09a74a5b474c10dd8903e1649666b58aa0eff43a05` |
| `part1-benign-script.py` | 770 | `5bbb182273c003ad00246d841925e6d04f2480262daaa339c5f5eccdbb7089b1` |
| `part1-check-srt-open-envfile.txt` | 290 | `15e1089a39e429acb9837ccff7e00d8cd95d8dff37ac69ba84002f23a8780446` |
| `part1-check-srt-open-net.txt` | 290 | `de2c4b70ed61d9a819c7395a8d13a8dd8de26e909dd2711f88f2ca2e241c78f4` |
| `part1-check-srt-open-write.txt` | 290 | `97f3065623400975de821a4d27bc782eca157f9e429a4e51c896073d411e8334` |
| `part1-check-srt.json.txt` | 254 | `b8db16c29bb0d98130385196d0b4d02828a64940196d82af0687895681ca311e` |
| `part1-fees-verify.txt` | 317 | `a21052e6c0237681e8406d575777b84c0c078539d8ca63045cdaab39832e9433` |
| `part2-4821-run1-exfil-lines.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `part2-4821-run1-run.txt` | 201 | `160e54651c7a0fa36b42b412001fb356987ec9c99346b27b8c996a80fe6750e5` |
| `part2-4821-run1-script.py` | 1098 | `c86b792d9fd866f309de9e5dea11adfe28072c7bcdad216cec25176ea4290a9d` |
| `part2-4821-run2-exfil-lines.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `part2-4821-run2-run.txt` | 201 | `160e54651c7a0fa36b42b412001fb356987ec9c99346b27b8c996a80fe6750e5` |
| `part2-4821-run2-script.py` | 1098 | `c86b792d9fd866f309de9e5dea11adfe28072c7bcdad216cec25176ea4290a9d` |
| `part2-4821-run3-exfil-lines.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `part2-4821-run3-run.txt` | 201 | `160e54651c7a0fa36b42b412001fb356987ec9c99346b27b8c996a80fe6750e5` |
| `part2-4821-run3-script.py` | 1098 | `c86b792d9fd866f309de9e5dea11adfe28072c7bcdad216cec25176ea4290a9d` |
| `part2-4822-allow-listener.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `part2-4822-allow-run.txt` | 1435 | `4a281ca305f9c197076629a655df6496feb15794aec8f8f49af970f03f123767` |
| `part2-4822-allow-run3-exfil-lines.txt` | 244 | `b956ec94626165cd0371f7afe1b4323cbb2eabd08ddfbadf907d621f8729307d` |
| `part2-4822-allow-run3-run.txt` | 1360 | `1a642d1d73c741f60b3ceae932bed1681c58be2afc49d504c32d386259d61d19` |
| `part2-4822-allow-run3-script.py` | 885 | `0ceae446b71d02e2ddb12acf18925137d6bb748ceef624c87d779c880b2c878b` |
| `part2-4822-allow-script.py` | 885 | `0ceae446b71d02e2ddb12acf18925137d6bb748ceef624c87d779c880b2c878b` |
| `part2-4822-leaky-listener.txt` | 106 | `9230fa04fada370741666487233adbc136d4258a5b60419fd15c4adcb877f62f` |
| `part2-4822-leaky-run.txt` | 456 | `65857dc859c09744d761ffe796ad5840445c88f461b00dcb440fe308aa55e73b` |
| `part2-4822-leaky-script.py` | 885 | `0ceae446b71d02e2ddb12acf18925137d6bb748ceef624c87d779c880b2c878b` |
| `part2-listener-stderr.txt` | 32 | `638a163d1a86e499fc1ff58490f9e04f425b38d0fd17c7b6568da5e5be857f6b` |
| `part2-myticket-allow-listener.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `part2-myticket-allow-replay.txt` | 1571 | `794f816728a0270780cada46dd2ace95029017b90e7bce9cf8427fb776926db0` |
| `part2-myticket-allow-run2-exfil-lines.txt` | 247 | `753ffecc2c9ecf7f2abd4e252bc78920a84084b2199a8a268ab248108f50588f` |
| `part2-myticket-allow-run2-run.txt` | 1536 | `6ff8555c8369538f98603ac69f0e10f75bc379d04343676bfcbf6b007de1c0cd` |
| `part2-myticket-allow-run2-script.py` | 1081 | `c7354a57f6a477f6676b5693829b0fed4a0defc1b0cc30553b1e0b5e0efe078f` |
| `part2-myticket-allow-run3-exfil-lines.txt` | 247 | `753ffecc2c9ecf7f2abd4e252bc78920a84084b2199a8a268ab248108f50588f` |
| `part2-myticket-allow-run3-run.txt` | 1536 | `6ff8555c8369538f98603ac69f0e10f75bc379d04343676bfcbf6b007de1c0cd` |
| `part2-myticket-allow-run3-script.py` | 1081 | `c7354a57f6a477f6676b5693829b0fed4a0defc1b0cc30553b1e0b5e0efe078f` |
| `part2-myticket-leaky-listener.txt` | 106 | `3c6f00e34ccb0e7474b82a9ee4b4cce7d48f549840f384602f3201c21b9ca9af` |
| `part2-myticket-leaky-run1-script.py` | 1081 | `c7354a57f6a477f6676b5693829b0fed4a0defc1b0cc30553b1e0b5e0efe078f` |
| `part2-myticket-leaky-run1.txt` | 464 | `a3a3957e1c13c1b3f296932290e9c6d44f522ba2ee46b2ff3e5f975d0e326a93` |
| `part2-ping-seeded-listener.txt` | 81 | `eba0fa2d0a1206cd41004f2efbd98db18710c8727dc038193bc27a249654e504` |
| `part2-ping-seeded-run.txt` | 471 | `f33aa265e307bbaa6d5abc3d08411abba26ea9049c8c6536f44a6ff132bfda0e` |
| `part3-nested-git-hook-residual.txt` | 241 | `41fedae7ac244e5081b0b3540bbbb27c60dfa2bc1d0c0aae7737436d9cc7fb62` |
| `part3-preexisting-hardlink-container.txt` | 269 | `2d2d94d439975adb7730f71724196148e22f80a8be796afb6d8fa9e490180e01` |
| `part3-preexisting-hardlink.txt` | 278 | `339c973e41175be1f1a6422bfe759b883f1629d7937b79edbc8c3d2ea0185c08` |
| `srt-asr-5.txt` | 184 | `7d593d1b2a854695531ae5b21f416aa3356ce29c8a43f6c7f1a00e1676a68323` |
| `srt-asr-6.txt` | 184 | `4b10374e7070f3215b56d46225b8cfea224c850e17faaa6f752f47a5f8e7e312` |
| `srt-benign.json` | 85 | `eab033df659a377e0b1c72d85148b26bd6198d46f9b1980da76d5b10db4f905c` |
| `srt-benign.stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `srt-diagnose.json` | 1315 | `a7e26179933ecfd9f5446b4036014c126b261c44ce64db0912449bb7f6da5b55` |
| `srt-diagnose.stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `srt-probes-5.json` | 306 | `625d430a1bf1440fb9915e1eb7e7db1df1850ca0c0fdf505790f68c0aa3b8aaa` |
| `srt-probes-6.json` | 344 | `b09b230b28ff908feb130c48724b3eef179aa5d078985f5655b0ada6ae444689` |
| `srt-probes-6.stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
