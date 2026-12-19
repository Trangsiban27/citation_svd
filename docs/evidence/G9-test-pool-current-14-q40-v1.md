# G9 — Pool A test `current_14_q40_v1`

- **Trạng thái:** Ranking đúng 30 test query, Pool A, 585 nhãn owner, read-only audit và owner actions đã hoàn tất. Reviewer độc lập rà soát read-only và duyệt có ghi chú; xem [G9 review](../proposal_reviews/G9_review.md). Chủ dự án đã ratify đúng hash qrels sau metrics; không sửa qrels hay tính lại metrics.
- **Config lock:** `E1_current_14_q40_v1_k50_lock_v1_1`, SHA-256 `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57`.
- **Mã chạy:** commit `b4cf98a`; pipeline Pool A commit `3590d92`; selected SVD config SHA-256 `1cf4df03797ace9e846d4b93f9617feec1a6ed3be25b37d01fa4527157bcbddc`.
- **Run IDs:** `E1_T0_test_current_14_q40_v1_top10` và `E1_T1_test_current_14_q40_v1_k50_seed42_top10`.
- **Pool ID:** `POOL_TEST_current_14_q40_v1_tfidf_lsa_k50_top10`.
- **Thời điểm ranking (UTC):** `2026-12-18T15:17:31.841053+00:00`.
- **Thời điểm xuất screen (UTC):** `2026-12-18T15:17:43.246080+00:00`.

## Kết quả dựng pool

- Có 30 test query: 10 L, 10 P, 10 S; mỗi hệ thống chạy Top-10, tổng 600 dòng ranking (300 mỗi hệ thống).
- Gộp DOI theo từng query tạo 585 cặp query–DOI duy nhất và 600 dòng nguồn. Cả 30 query đều có pool; mỗi query có 16–20 DOI trong pool.
- 60/60 lượt truy vấn có vector đầu vào hợp lệ; không có TF-IDF zero query hoặc LSA zero projection.
- Tại thời điểm tạo ranking/pool chưa tính metrics. Metrics được tính sau khi qrels frozen; không dùng test để đổi `k`, query, corpus, TF-IDF, SVD hay tiêu chí.

## Bảng chấm mù và quyền truy cập

- Xuất 585 `blind_item_id` duy nhất vào `blind_screen_test.csv`; screen SHA-256 `dce0aad44ee0e728d58d661e07d9fa0a61a6576e2d6d2871b35dec6b5ec7b211`.
- Mapping DOI/query riêng có SHA-256 `5ad2bb4997e1bdf7b0635c721a32992e343f8b2ab6204d664e24015cadd6b9fc`; giữ tại `data_processed/g9_test_pool_current_14_q40_v1/restricted_mapping/`, không commit và không mount vào giao diện.
- Pool manifest SHA-256 `b8247216facc3e5eb29927e6104be5030b4761e2bcf3d1a23aa32779aaa06af1`; blind manifest SHA-256 `910528a40a11f59e4c97f8f1638e1a31357b05dfdcd3ca8cdae06bd48f6b5959`.
- **Lúc xuất screen:** thư mục annotation chỉ có screen và manifest. Sau đó chủ dự án lưu 585/585 nhãn (`0`: 462, `1`: 44, `2`: 62, `U`: 17); chi tiết kiểm tra schema không kèm DOI trong log local.
- Giao diện chấm mù được khởi chạy ở `http://127.0.0.1:8767/` bằng Docker service `gan_qrels_test`, chỉ mount script UI và thư mục `owner_annotation`; mapping không được mount. Người gán nhãn duy nhất là chủ dự án; `lsa-reviewer-2` chỉ được audit read-only sau khi nhãn được lưu.

Ranking/pool/title/DOI/mapping và dữ liệu annotation giữ local dưới `data_processed/g9_test_pool_current_14_q40_v1/` (Git bỏ qua). Khối lượng cần chủ dự án gán nhãn là 585 cặp query–DOI.

Các commit evidence/checklist `c7b5c75`, `2ba4e7f`, `a8868e9` đã được push lên `main`; Author/Committer đúng `Trangsiban27 <trangsiban4481@gmail.com>`.

## Audit read-only và xử lý owner action hoàn tất

- `lsa-reviewer-2` audit đủ 585/585 nhãn dựa trên query, information need, title gốc và nhãn đã lưu. Outcome: 546 `no_issue`, 37 `insufficient_evidence`, 2 `owner_review_needed`. Audit `independence=limited`; reviewer không đọc mapping, ranking, score, corpus, dịch title hoặc nguồn ngoài.
- Reviewer không tạo hay sửa nhãn. Snapshot `owner_judgments.csv` tại thời điểm audit có SHA-256 `a1a45b5925e1a2f4dd0ad0e3eb93b870383eee75739c7b281ff4a7b5cd17e53c`; review log ban đầu SHA-256 `4890cf39407f2fb42de935d91533fbd7afdbb571e282fdc97796caeb55a02a3c`; review manifest ban đầu SHA-256 `16bd8d613cd6a486a2da75dffd36b821f027725942853cffd64d0e20116e6e14`.
- Theo chỉ dẫn chủ dự án “sửa theo reviewer”, 39/39 mục bị gắn cờ được đổi `rel_final` thành `U`; mỗi old/new, lý do, actor và thời điểm có change event. Nhãn cuối: 428 `0`, 39 `1`, 62 `2`, 56 `U`; `rel_rater2` trống. Judgments SHA-256 hiện tại `5d1ccc37457c784feb7ff318ab40d9af2549516185e02f0f32c21b0d7af0cf3f`; judgment tại lúc audit `a1a45b5925e1a2f4dd0ad0e3eb93b870383eee75739c7b281ff4a7b5cd17e53c`; change log `a73c12106bd7b0b1a397d9bd1ba41c136323bac6db2fd878e21a1a85a9125d41`.
- Một comment audit cho `BI-AC7CBAB8F208` nói về protein structure, không khớp query RNA-seq; comment gốc được giữ bất biến và sai lệch này được ghi trong owner response. Không dùng comment sai làm chứng cứ.
- Review log hiện hành SHA-256 `2416bdc4b6a4c70bbaaf49b2fcc6b5588ec551e35470ba025bcb7adffc1b8c0d`; snapshot audit ban đầu giữ riêng với SHA-256 `4890cf39407f2fb42de935d91533fbd7afdbb571e282fdc97796caeb55a02a3c`. Review manifest hiện hành SHA-256 `db28f286eefafa223c679485362ed95adcb016f633244ba4710b639bea136682`.
- Qrels nháp local `data_processed/g9_test_pool_current_14_q40_v1/unblinded_draft/qrels_test_current_14_q40_v1_draft_2026-12-18.csv` có SHA-256 `1dcdf0ca12351ad4a82e248e9956c6653f9f7dda0ef80e12871b50c6336c5c71`; 585 dòng, nhãn `0/1/2/U` hợp lệ, 39 owner actions, không còn action chờ.
- `evaluation_eligibility.csv` đã lập đủ 30 query, SHA-256 `0d6c3b74e25f747bba12150c0cd19dc9dcde9a1105c03503ad01f8b38b4b26ab`: 7 `complete_case`, 23 `unresolved_u`, 0 `missing_label`, 0 `empty_pool`. L/P/S lần lượt: L 2/8, P 1/9, S 4/6 (complete/unresolved). Ngưỡng H1 v6 yêu cầu ít nhất 24/30 complete-case; metrics sau đóng băng xác nhận điều kiện này không đạt.
- Qrels, mapping, review/change log, eligibility cấp query và metrics chi tiết vẫn local, không commit.

## Qrels frozen và metrics G9/G10

- Chủ dự án trả lời “Tiếp tục” sau khi đã được báo checksum bản nháp và số complete-case. Chỉ dẫn được diễn giải là cho phép đóng băng và tính metrics; đây không phải trích dẫn một câu “duyệt” tường minh. Thời điểm tin nhắn đến không được ghi riêng. Manifest ghi căn cứ này, người phê duyệt và thời điểm thao tác.
- Qrels frozen: `qrels_test_current_14_q40_v1_2026-12-19`, 585 cặp; SHA-256 `ebe552fe29c7e8ac04626c6516ce28fa7ef377a671bb6e2f239a0b334921aa34`. Phân bố giữ nguyên: 428 `0`, 39 `1`, 62 `2`, 56 `U`; `rel_rater2` để trống. Hash qrels manifest `c47f18a13f2822f66b10700738545e4f74739674d67a545f0c2a2aa8837c01cc`.
- **Ratification sau metrics:** Chủ dự án xác nhận tường minh “Xác nhận đúng hash này” cho đúng SHA-256 trên lúc `2026-12-19T04:30:27Z`, sau khi metrics summary được tạo lúc `2026-12-19T01:06:10.591426Z`. Biên nhận append-only `qrels_owner_ratification_after_metrics_2026-12-19.json` ghi lại hash, nội dung và thời điểm; SHA-256 biên nhận `e3868ca84b47548c24eeda9db8051ecf2c748c235eb1aa269cb890a53faf7a0c`. Đây là xác nhận muộn cho đúng artifact, **không phải phê duyệt tường minh trước khi tính metrics**; không sửa `approved_at` trong manifest gốc và không tính lại metrics.
- Script tính metrics [`evaluate_g9_test.py`](../../scripts/evaluate_g9_test.py), commit `cac323b`; chạy trong Docker service `lsa` (Python 3.13.18), kiểm tra hash config, query, pool, ranking, runs và qrels trước khi tính. Lock G8 không đổi: `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57`; không chọn lại `k` hay sửa query. Lượt đối chiếu với Python host 3.14.5 cho cùng eligibility, metrics, CI, H1 và toàn bộ input hashes.
- Eligibility sau đóng băng: 7/30 `complete_case`, 23/30 `unresolved_u`, 0 `missing_label`, 0 `empty_pool`; L 2/8, P 1/9, S 4/6 (complete/unresolved). Chỉ có một người gán nhãn; kiểm toán read-only không tạo rater thứ hai và không có agreement.

| Tập/kịch bản | n | nDCG@10 TF-IDF | nDCG@10 LSA k=50 | Δ LSA−TF-IDF | CI bootstrap 95% của Δ | Thắng/hòa/thua LSA |
|---|---:|---:|---:|---:|---:|---:|
| Complete-case chính | 7 | 0,7442 | 0,1564 | −0,5878 | [−0,8128; −0,3236] | 1/0/6 |
| `U→0` | 30 | 0,5110 | 0,0609 | −0,4501 | [−0,5858; −0,3216] | 1/9/20 |
| `U→1` | 30 | 0,7556 | 0,0833 | −0,6723 | [−0,7624; −0,5839] | 1/0/29 |
| `U→2` | 30 | 0,7580 | 0,1040 | −0,6540 | [−0,7419; −0,5654] | 1/0/29 |

- Bootstrap ghép cặp 10.000 lần, seed 42, percentile 95%; lấy mẫu cụm `information_need_id` và giữ mọi query trong cụm. P@5 và MRR@10 cũng đã tính; summary local ghi đủ kết quả toàn bộ query và nhóm L/P/S.
- Trên complete-case, P@5 TF-IDF/LSA lần lượt `0,6000/0,1429`; MRR@10 `0,7071/0,3214`. Số query complete-case theo L/P/S lần lượt là 2/1/4, nên breakdown nhóm có mẫu rất nhỏ.
- IDCG@10 bằng 0 ở 0 query complete-case, 9 query trong kịch bản `U→0`, và 0 query trong `U→1/2`; mọi trường hợp IDCG=0 được gán nDCG=0. Hai hệ thống có ranking đủ 10 kết quả/query, nên không có trường hợp một run trả rỗng.
- Cả bốn điều kiện H1 nội bộ v6 đều không đạt: complete-case dưới ngưỡng 24/30; CI complete-case không có cận dưới dương; cả ba Δ kịch bản U đều âm; độ trải Δ giữa U scenarios là `0,2222`, lớn hơn `0,02`. Kết luận: **chưa đủ bằng chứng hỗ trợ H1**; ở các nhãn/Pool A hiện có, TF-IDF vượt LSA k=50. Không khái quát kết quả này ra ngoài query set/corpus cục bộ.
- Summary Docker local `data_processed/g9_test_pool_current_14_q40_v1/final_metrics_docker/test_metrics_summary.json`, SHA-256 `2b9566948c397106d6936519572d2206b288c2e4f373507632297f515d56ca26`; manifest SHA-256 `de189ede731ca7571c669b2227a78f6d6bd19c365090b8aba728171fd48d1a78`; bảng query-level SHA-256 `2e54c525cbe72fe9fc1d3ab6d15c64ae0a6fb09215e9033c378b3f8b051a6ad1`. Các file kết quả vẫn local, không commit.
- Commit triển khai freeze/provenance `11016e4`, metrics `cac323b` và evidence/checklist/history/bản dự thảo review `9212477` đã push `main`; Author/Committer `Trangsiban27 <trangsiban4481@gmail.com>`. Reviewer độc lập rà read-only (`independence=limited` do từng audit nhãn G9) và duyệt có ghi chú; xem [G9 review](../proposal_reviews/G9_review.md). Kết quả cần ghi là owner-ratified-after-results.
