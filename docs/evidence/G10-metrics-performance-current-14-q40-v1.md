# G10 — Bảng kết quả, metrics bổ sung và hiệu năng E1

- **Ngày đo:** 2026-12-19.
- **Phạm vi:** `current_14_files` gồm 14 CSV mà chủ dự án xác nhận giảng viên giao; danh sách/checksum nằm trong [`data_scope.md`](../../data_scope.md), `audit/assigned_files.csv` và manifest G1. Không có bản chỉ dẫn gốc của giảng viên trong repo, nên provenance là xác nhận của chủ dự án. Kết quả chỉ áp dụng corpus title cục bộ này, không phải toàn bộ GIANT.
- **Config lock:** SHA-256 `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57`.
- **Môi trường:** Docker service `lsa`, Python 3.13.18, NumPy 2.4.6, ARM64 (`aarch64`), 8 CPU nhìn thấy; không đặt quota CPU/memory riêng trong cgroup. Model CPU cụ thể không được profile.
- **Giao thức nhãn:** qrels một người chấm đã được AMEND trước khi tạo test pool theo [`Phụ lục qrels v1.0`](../proposal/Phu_luc_giao_thuc_qrels_v1.0.md), các bản v1.1/v1.2 và [CHANGELOG](../proposal/CHANGELOG.md). Trạng thái này là sai khác có chủ ý với v6 hai annotator; `rel_rater2` trống, không có agreement. Chủ dự án xác nhận đúng hash qrels test lúc `2026-12-19T04:30:27Z`, sau metrics; biên nhận local không backdate. Vì vậy kết quả là conditional/owner-ratified-after-results, không được mô tả là đã có phê duyệt tường minh hash trước metrics.
- **Giới hạn nhãn:** một người gán nhãn; `lsa-reviewer-2` chỉ audit read-only. Không có nhãn người chấm thứ hai hay inter-annotator agreement. Các kết quả chỉ áp dụng cho corpus, query set, Pool A và qrels ở trên.
- Các số dưới đây lấy từ audit/checksum và output đã lưu; không tạo nhãn, thay query, đổi `k` hay dùng test để chọn tham số.

## Bảng A0/A — Nguồn dữ liệu và phạm vi chỉ mục

### A0 — Nguồn số liệu

| Tập | Trạng thái | Mục đích |
|---|---|---|
| 14 CSV trong `1 Billion Citation Dataset/` | Đã kiểm tra đủ 14/14 tệp; tổng 28.104.963.125 byte; checksum trong manifest audit | Phạm vi `current_14_files` được chủ dự án xác nhận |
| Dữ liệu bổ sung trong tương lai | Chưa có trong phiên bản phạm vi này | Cần manifest/checksum và corpus version riêng trước khi nhập |

### A — Kiểm kê có số đo

| Biến/đầu ra | Giá trị | Nguồn/giới hạn |
|---|---:|---|
| CSV đọc được / tổng bản ghi hợp lệ | 14/14; 63.364.642 | [Audit G1 CSV](G1-csv-audit.md); không có dòng sai schema |
| DOI thiếu/sai định dạng / DOI duy nhất | 0 / 40.505 | Hợp của 14 CSV theo audit G1 |
| Bản ghi style 0 / DOI có title style 0 | 40.521 / 39.800 | [Audit title G1](G1-title-audit.md) và corpus funnel |
| DOI không có title style 0 / title fallback tìm được / DOI bị xung đột | 705 / 0 / 0 | Fallback chỉ được tìm cho DOI thiếu title style 0; xung đột chéo style ở DOI còn lại chưa được kiểm tra |
| DOI bị loại do không có title / `N_fit` / `N_index` | 705 / 39.800 / 39.021 | Corpus funnel và TF-IDF metadata |
| Tài liệu có vector TF-IDF bằng 0 / feature count / `nnz` | 779 / 21.559 / 341.488 | Matrix CSR float32, shape `39.021 × 21.559` |
| Độ chính xác parser title / ngôn ngữ và độ dài title | Chưa đo | Không có gold parser; việc kiểm tra nhãn gold đã được chủ dự án yêu cầu bỏ qua. Không suy ra chất lượng trích xuất từ coverage |

Kiểm kê G1 ghi nhận 39.816 title ứng viên từ các bản ghi style 0; corpus deduplicate theo DOI còn 39.800 title. Đề cương v6 có con số sơ bộ 39.765 DOI có title, chênh 35; hai cách trích/định nghĩa chưa được đối chiếu đầy đủ nên giữ là sai khác chưa giải quyết, không âm thầm thay số trong v6. Parser status trong corpus được chọn: 37.371 `parse_ok`, 2.429 `recovered`, 705 `missing_or_failed`; không diễn giải trạng thái parse thành độ chính xác title. Xem [audit title G1](G1-title-audit.md).

## Bảng B — Độ nhạy k trên development

| Corpus | Mô hình | k | nDCG@10 dev | P@5 dev | `R_k^proj` | `E_k^proj` | Fit SVD (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| T | E1_T0 TF-IDF | — | 0,9560 | — | — | — | — |
| T | E1_T1 LSA | 25 | 0,0331 | — | 0,0677 | 0,9656 | 0,137 |
| T | E1_T1 LSA | 50 | 0,0976 | — | 0,0931 | 0,9523 | 0,464 |
| T | E1_T1 LSA | 100 | 0,0000 | — | 0,1305 | 0,9325 | 0,613 |
| T | E1_T1 LSA | 200 | 0,0000 | — | 0,1835 | 0,9036 | 1,364 |

`k=50` được chọn theo nDCG@10 development trên hai query complete-case chung (2/10; không có query complete-case L hoặc P). Do mẫu chỉ có hai query, kết quả chọn k rất bất định; leave-one-query-out chỉ giữ k=50 ở 1/2 fold. `P@5 dev` không có trong output development đã khóa, nên để trống thay vì suy ngược hoặc tính lại. Test không tham gia lựa chọn k.

## Bảng C1 — Kết quả test E1

Qrels frozen có 585 cặp: 428 nhãn 0, 39 nhãn 1, 62 nhãn 2, 56 nhãn U; `rel_rater2` trống. Trong 30 test query: 7 complete-case, 23 unresolved-U, 0 thiếu nhãn, 0 pool rỗng. Metrics chính dưới đây là macro mean trên 7 complete-case query chung.

| Cấu hình | k | nDCG@10 ↑ | P@5 ↑ | MRR@10 ↑ | Thời gian dựng offline đã đo | Online nóng p50 / p95 mỗi query |
|---|---:|---:|---:|---:|---|---:|
| E1_T0 — Title TF-IDF | — | 0,7442 | 0,6000 | 0,7071 | G1 audit/title + corpus/title + TF-IDF ≈700,940 s | 2,423 / 4,345 ms |
| E1_T1 — Title LSA | 50 | 0,1564 | 0,1429 | 0,3214 | Các bước chung + SVD k=50 ≈701,505 s | 3,845 / 8,438 ms |

Δ nDCG@10 (LSA−TF-IDF) = −0,5878; median Δ = −0,5540; thắng/hòa/thua của LSA = 1/0/6. CI bootstrap ghép cặp 95% `[−0,8128; −0,3236]` (10.000 lần, seed 42, lấy mẫu theo cụm `information_need_id`). Kết quả chưa hỗ trợ H1 theo ngưỡng v6; không khái quát ngoài dữ liệu và qrels này.

## Bảng C3 — Độ nhạy nhãn U và Pool A

| Pool / kịch bản | Query complete-case hoặc xử lý U / tổng | nDCG@10 TF-IDF | nDCG@10 LSA | Δ LSA−TF-IDF (95% CI) | Thắng/hòa/thua LSA |
|---|---:|---:|---:|---:|---:|
| Pool A — complete-case | 7/30 | 0,7442 | 0,1564 | −0,5878 `[−0,8128; −0,3236]` | 1/0/6 |
| Pool A — U→0 | 30/30 | 0,5110 | 0,0609 | −0,4501 `[−0,5858; −0,3216]` | 1/9/20 |
| Pool A — U→1 | 30/30 | 0,7556 | 0,0833 | −0,6723 `[−0,7624; −0,5839]` | 1/0/29 |
| Pool A — U→2 | 30/30 | 0,7580 | 0,1040 | −0,6540 `[−0,7419; −0,5654]` | 1/0/29 |
| Pool B/C | Chưa chạy | — | — | — | — |

Ba dòng U là kịch bản độ nhạy đồng nhất trên cùng 30 query, không phải nhãn mới. Độ trải giữa Δ U lớn nhất/nhỏ nhất là 0,2222 (ngưỡng v6 ≤0,02). Pool B/C chưa được dựng hoặc gán nhãn; không so sánh Pool A với chúng.

## Bảng C4 — Bộ nhớ và độ trễ

| Run/profile | CSR arrays `nbytes` | Embedding array `nbytes` | Components array `nbytes` | Peak RSS tiến trình | Online p50 / p95 |
|---|---:|---:|---:|---:|---:|
| E1_T0 / build TF-IDF | 2.887.992 | — | — | 215.945.216 byte (205,94 MiB) | 2,423 / 4,345 ms |
| E1_T1 / build SVD k=50 | Cùng X: 2.887.992 | 7.804.200 | 4.311.800 | 226.775.040 byte (216,27 MiB) | 3,845 / 8,438 ms |
| Audit CSV + title parser G1, một process | — | — | — | 74.842.112 byte (71,38 MiB) | — |
| Corpus/title profile | — | — | — | 268.255.232 byte (255,83 MiB) | — |
| Benchmark online, cả hai hệ thống nạp trong cùng process | — | — | — | 196.132.864 byte (187,05 MiB) | Theo hàng hệ thống phía trên |

Dense embedding + components chiếm `array.nbytes` 12.116.000 byte, khoảng 4,1953× CSR. File `.npy` lần lượt là 7.804.328 và 4.311.928 byte, mỗi file lớn hơn `array.nbytes` 128 byte do header; không dùng file size để so với CSR array bytes. Peak RSS là mức cao nhất của từng tiến trình riêng, gồm Python/thư viện; không phải RAM chỉ riêng model. Online đo 5 warm-up và 30 lượt/query trên 40 query, gồm diagnostics/tokenize, transform, scoring, Top-10; p50/p95 trong bảng là percentile trên toàn bộ 1.200 lượt đo mỗi hệ thống; trung vị p50/p95 theo query lần lượt là TF-IDF 2,382/3,910 ms và LSA 3,844/6,539 ms. Top-10 khớp 80/80 run đã lưu. Không gồm thời gian nạp model/index lúc khởi động; model CPU cụ thể không được ghi, nên benchmark chỉ mô tả môi trường Docker hiện tại.

## Bảng D — Chất lượng theo nhóm test

Chỉ có 7 complete-case; L/P/S có lần lượt 2/1/4 query. Bảng không dùng các query có U trong phân tích complete-case.

| Nhóm | Hợp lệ / tổng nhóm | TF-IDF nDCG@10 | LSA nDCG@10 | Δ | LSA thắng/hòa/thua |
|---|---:|---:|---:|---:|---:|
| L — Lexical | 2/10 | 0,9179 | 0,2545 | −0,6634 | 0/0/2 |
| P — Paraphrase | 1/10 | 0,4858 | 0,0000 | −0,4858 | 0/0/1 |
| S — Specialized | 4/10 | 0,7219 | 0,1464 | −0,5755 | 1/0/3 |

## Bảng D2 — OOV, coverage và query vector 0

Coverage là tỷ lệ feature do analyzer tạo ra có trong vocabulary; đây không phải bằng chứng về tài liệu liên quan.

| Nhóm test | Query | Unigram OOV / tổng (coverage) | Unique unigram OOV / tổng (coverage) | Feature OOV / tổng (coverage) | TF-IDF bằng 0 | LSA bằng 0 |
|---|---:|---:|---:|---:|---:|---:|
| L — Lexical | 10 | 0/22 (1,0000) | 0/22 (1,0000) | 0/22 (1,0000) | 0/10 | 0/10 |
| P — Paraphrase | 10 | 5/113 (0,9558) | 5/112 (0,9554) | 5/113 (0,9558) | 0/10 | 0/10 |
| S — Specialized | 10 | 2/68 (0,9706) | 2/68 (0,9706) | 2/68 (0,9706) | 0/10 | 0/10 |
| **Tổng test** | **30** | **7/203 (0,9655)** | **7/202 (0,9653)** | **7/203 (0,9655)** | **0/30** | **0/30** |

Trên cả development + test, có 7/272 unigram/feature OOV (coverage 0,9743), 7/269 unique unigram OOV (0,9740); trung bình feature coverage theo query 0,9795 và thấp nhất 0,8333. Cả 7 token OOV thuộc test P/S. Không dùng OOV hay vector khác 0 làm bằng chứng relevance.

## Bảng E — Trường hợp thắng/thua và Top-5

Trong 7 query complete-case chỉ có **1 trường hợp LSA thắng**, không có hòa, và 6 thua theo nDCG@10. Vì vậy không tồn tại 3–5 trường hợp thắng để báo cáo; liệt kê trường hợp thắng duy nhất và bốn trường hợp thua tiêu biểu, không chọn bằng ranking ngoài tập đã khóa. Mỗi mục Top-5 ghi `DOI [nhãn]` theo thứ tự hạng; nhãn lấy nguyên từ qrels frozen. Chú giải title chỉ mô tả nội dung quan sát được, không phải gán nhãn mới hay khẳng định nguyên nhân nhân quả.

| Query / information need; Δ nDCG@10 | E1_T0 Top-5 (DOI [rel]) | E1_T1 Top-5 (DOI [rel]) | Quan sát title/keyword |
|---|---|---|---|
| **Thắng — TEST-S-05** “Bayesian optimization for neural architecture search”; +0,0707 | `10.3138/9781442699571-010` [0]; `10.1109/icnn.1988.23882` [1]; `10.1007/978-1-4020-5131-9_12` [0]; `10.3414/me11-02-0022` [0]; `10.1016/s0360-8352(02)00133-x` [1] | `10.1109/ijcnn.1991.155694` [1]; `10.1121/1.4820207` [0]; `10.1109/icnn.1988.23882` [1]; `10.1016/j.neucom.2012.07.025` [0]; `10.1109/iceceng.2011.6057077` [0] | LSA đưa hai title có “neural network(s)” vào hạng 1 và 3; TF-IDF có hai nhãn 1 ở hạng 2 và 5. Nhãn owner frozen cho thấy tăng nDCG nhỏ; nội dung title chưa cho thấy khớp trọn vẹn “Bayesian optimization”. |
| **Thua — TEST-S-10** “microRNA expression profiles for cancer subtype classification”; −0,9675 | `10.1016/j.jtcvs.2007.08.055` [1]; `10.1073/pnas.0931261100` [1]; `10.1016/j.ydbio.2009.05.514` [0]; `10.1093/bioinformatics/18.5.735` [1]; `10.1001/archinte.1970.00310040160035` [0] | `10.1159/000030424` [0]; `10.1093/med/9780190223700.003.0030` [0]; `10.1056/nejm199704033361410` [0]; `10.1259/0007-1285-56-670-779-b` [0]; `10.1038/bjc.1978.188` [0] | TF-IDF Top-5 có title “MicroRNA expression profiles…” và “Gene expression profiles…”; năm kết quả LSA tập trung ung thư/điều trị chung và không có nhãn liên quan trong Top-5 theo qrels. |
| **Thua — TEST-S-02** “graph neural networks for molecular property prediction”; −0,9497 | `10.1007/978-0-8176-8156-2_18` [1]; `10.4018/978-1-61520-911-8.ch006` [1]; `10.1017/cbo9780511736131.002` [0]; `10.1109/ijcnn.2004.1381072` [1]; `10.1007/978-3-319-59153-7_54` [1] | `10.1109/26.592564` [0]; `10.1088/0266-5611/25/9/095005` [0]; `10.1109/cisis.2010.100` [0]; `10.1109/iceceng.2011.6057077` [0]; `10.1016/j.cma.2018.04.050` [0] | TF-IDF có title “Neural Networks” và “Graph Mining in Chemoinformatics”; LSA Top-5 là truyền thông, inverse problems, DNA alignment, âm thanh và finite elements. |
| **Thua — TEST-L-04** “drug discovery”; −0,7727 | `10.2174/1568026043451078` [2]; `10.1097/00002093-200200001-00001` [2]; `10.1016/j.ddtec.2018.04.003` [2]; `10.5772/intechopen.78256` [2]; `10.5599/admet.535` [2] | `10.1046/j.1440-0960.2001.00516.x` [0]; `10.1002/(sici)1521-1878(200001)22:1&lt;64::aid-bies11&rt;3.0.co;2-q` [0]; `10.7312/clar17638-007` [0]; `10.3390/v2020334` [1]; `10.1016/s0360-3199(98)00172-4` [0] | TF-IDF Top-5 title đều có cụm “Drug Discovery”; LSA có “drug eruption”, “Drug-Free America” và các title phát triển virus/fuel cell. Đây là khác biệt quan sát được trong thứ hạng và title. |
| **Thua — TEST-P-06** “inferring a protein's three-dimensional shape from its amino acid sequence”; −0,4858 | `10.1093/jn/133.6.2068s` [0]; `10.1107/s0108270101011404` [0]; `10.3987/r-1977-09-1323` [0]; `10.1007/978-3-642-32115-3_49` [1]; `10.1271/bbb1961.26.850` [0] | `10.1248/cpb.40.3355` [0]; `10.1016/0031-9422(88)84114-1` [0]; `10.1021/ja01314a045` [0]; `10.1063/1.1302762` [0]; `10.1128/ec.00131-08` [0] | TF-IDF có “Protein Sequence Analysis” ở hạng 4; LSA Top-5 là hóa học, X-ray và stress nội bào, không có nhãn liên quan. Query này là một paraphrase test; không dùng để đổi nội dung query. |

## OOV, độ trễ và đo offline (M-09–M-12)

OOV được đếm bằng analyzer của vectorizer đã khóa và vocabulary hiện hành; vector được đo bằng transform/projection của mô hình đã khóa. 80/80 dòng diagnostics đã lưu (10 dev + 30 test, TF-IDF và LSA) khớp. Không chạy ranking mới để tính OOV.

| Bước offline đã profile | Thời gian tường gồm đọc/fit/lưu | Fit SVD riêng | Peak RSS tiến trình |
|---|---:|---:|---:|
| G1 audit 14 CSV, gồm SHA-256 từng file và scan CSV | 406,447 s | — | 74.842.112 byte chung với bước parser title trong process này |
| G1 parser title, 40.521 bản ghi style 0 và ghi output | 1,121 s | — | — |
| Corpus/title và quét fallback trên 14 CSV | 292,644 s | — | 268.255.232 byte (255,83 MiB) |
| Build TF-IDF từ corpus đã dựng | 0,729 s | — | 215.945.216 byte (205,94 MiB) |
| Build SVD/LSA k=50 từ matrix đã có | 0,565 s | 0,250 s | 226.775.040 byte (216,27 MiB) |
| Online nóng, model/index đã nạp | Không đo bước nạp | — | 196.132.864 byte (187,05 MiB) |

G1 audit + parser title mất 407,567 s; đây là lần đo riêng với output profile riêng, đối soát 14/14 file, 63.364.642 dòng, hash khớp manifest, title parser count reconcile với full CSV audit. Corpus build profile dùng sẵn `title_audit.csv`/`doi_audit.csv` và quét fallback; TF-IDF/SVD cũng được dựng trong profile riêng nhưng hash/config khớp lock. Tổng offline tham chiếu cho E1_T0 (G1 audit/title + corpus/title + TF-IDF) là khoảng 700,940 s; với SVD k=50 cho E1_T1 là **701,505 s (11 phút 42 giây)**. Đây là tổng số đo các giai đoạn riêng, không phải thời gian của một lệnh duy nhất. **M-10 đã hoàn tất** theo các giai đoạn offline đã đo. Online p50/p95 là end-to-end cho một query đã nạp model/index, gồm diagnostics/tokenize, transform, scoring và Top-10; cold-start/nạp model/index chưa đo. Peak RSS gồm runtime/thư viện.

## Nguồn và checksum

- G9 test evidence: [Pool A, qrels, eligibility, metrics](G9-test-pool-current-14-q40-v1.md); qrels frozen SHA-256 `ebe552fe29c7e8ac04626c6516ce28fa7ef377a671bb6e2f239a0b334921aa34`.
- Ratification local: `data_processed/g9_test_pool_current_14_q40_v1/qrels_frozen/qrels_owner_ratification_after_metrics_2026-12-19.json`, SHA-256 `e3868ca84b47548c24eeda9db8051ecf2c748c235eb1aa269cb890a53faf7a0c`; qrels/metrics data vẫn local và không commit.
- G1 CSV/title audit: [CSV](G1-csv-audit.md), [title](G1-title-audit.md).
- Protocol qrels một người đã được AMEND trước G7 theo [phụ lục chính thức](../proposal/Phu_luc_giao_thuc_qrels_v1.0.md) và các bản biểu mẫu v1.1/v1.2; xem [G7 review](../proposal_reviews/G7_review.md). Đây là protocol ngoại lệ so với yêu cầu hai annotator trong file v6, không phải tương đương hai người chấm.
- Query diagnostics summary local: SHA-256 `ca0206211b49f63069790ea2b40689277029eadc04c5519674b1173f7b2d8cc2`; manifest `dfbdf2bc1506842ccd3b92eec5b231d9117bcc3bd99d5c33cd3db13e64529183`.
- Online benchmark summary local: SHA-256 `2bcd3fc609b4f5b8c83010e8a135da3dcec0ecd4421166e247a3520dae24d2f6`; manifest `9d3af101845427a46df326940a238cba69486a48dfd36d3a86b45760a17b4c28`.
- Corpus / TF-IDF / SVD profile summary SHA-256 lần lượt: `0d30319f438e72da0375b7232d4591a89ecb18cea07a9f733d45c797531ef579`, `d65e79a0e0af96bb309fc9a3a1d5b0b1e3e89a772fdb9f6365538263f9e683bb`, `2b72e14d9dc91244c30c4de93a065f567e9ec39f168d23c469049f95aa14c55c`.
- G1 audit/title runtime profile summary local `data_processed/g10_offline_profile_current_14_v1/g1_audit_title_profile_20261219_full.json`, SHA-256 `d943f8568f94894f208e70b159b57ac1c12b2bdeababcc76393b62effa2108f9`; output audit/title profile và file cấp DOI giữ local.
- Qrels, rankings, run tables, per-query metrics và profile chi tiết vẫn local trong `data_processed/`; không commit dữ liệu cấp DOI hay nhãn.
- Script tạo runtime profile G1: [`profile_g10_g1_audit.py`](../../scripts/profile_g10_g1_audit.py), commit `b0df791`.

## Tiến độ G10

- **Đã có bằng chứng:** M-01–M-14. Bảng A/A0/B/C1/C3/C4/D/D2/E nằm trong tài liệu này.
- **Review:** REV-G10-01/02 hoàn tất; reviewer độc lập duyệt có ghi chú. Xem [G10 review](../proposal_reviews/G10_review.md). G9 cũng được reviewer duyệt có ghi chú; các giới hạn còn lại được nêu trong biên bản review.
- **Phạm vi:** kết quả thắng/thua mô tả đúng qrels đã khóa. Không có đủ hơn một trường hợp LSA thắng để lập 3–5 ví dụ thắng; ghi rõ thiếu mẫu thay vì bổ sung truy vấn/nhãn hoặc chọn từ test theo kết quả.
