# G9 — Pool A test `current_14_q40_v1`

- **Trạng thái:** Ranking đúng 30 test query, Pool A, 585 nhãn owner, read-only audit và owner actions đã hoàn tất. Qrels test nháp đang chờ chủ dự án duyệt; G9 chưa đóng.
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
- Không tính nDCG, P@5, MRR, CI hoặc kiểm định H1. Không dùng test để đổi `k`, query, corpus, TF-IDF, SVD hay tiêu chí.

## Bảng chấm mù và quyền truy cập

- Xuất 585 `blind_item_id` duy nhất vào `blind_screen_test.csv`; screen SHA-256 `dce0aad44ee0e728d58d661e07d9fa0a61a6576e2d6d2871b35dec6b5ec7b211`.
- Mapping DOI/query riêng có SHA-256 `5ad2bb4997e1bdf7b0635c721a32992e343f8b2ab6204d664e24015cadd6b9fc`; giữ tại `data_processed/g9_test_pool_current_14_q40_v1/restricted_mapping/`, không commit và không mount vào giao diện.
- Pool manifest SHA-256 `b8247216facc3e5eb29927e6104be5030b4761e2bcf3d1a23aa32779aaa06af1`; blind manifest SHA-256 `910528a40a11f59e4c97f8f1638e1a31357b05dfdcd3ca8cdae06bd48f6b5959`.
- **Lúc xuất screen:** thư mục annotation chỉ có screen và manifest. Sau đó chủ dự án lưu 585/585 nhãn (`0`: 462, `1`: 44, `2`: 62, `U`: 17); chi tiết kiểm tra schema không kèm DOI trong log local.
- Giao diện chấm mù được khởi chạy ở `http://127.0.0.1:8767/` bằng Docker service `gan_qrels_test`, chỉ mount script UI và thư mục `owner_annotation`; mapping không được mount. Người gán nhãn duy nhất là chủ dự án; `lsa-reviewer-2` chỉ được audit read-only sau khi nhãn được lưu.

Ranking/pool/title/DOI/mapping và dữ liệu annotation giữ local dưới `data_processed/g9_test_pool_current_14_q40_v1/` (Git bỏ qua). Khối lượng cần chủ dự án gán nhãn là 585 cặp query–DOI.

Các commit evidence/checklist `c7b5c75`, `2ba4e7f`, `a8868e9` đã được push lên `main`; Author/Committer đúng `Trangsiban27 <trangsiban4481@gmail.com>`.

## Audit read-only và phản hồi owner còn chờ

- `lsa-reviewer-2` audit đủ 585/585 nhãn dựa trên query, information need, title gốc và nhãn đã lưu. Outcome: 546 `no_issue`, 37 `insufficient_evidence`, 2 `owner_review_needed`. Audit `independence=limited`; reviewer không đọc mapping, ranking, score, corpus, dịch title hoặc nguồn ngoài.
- Reviewer không tạo hay sửa nhãn. `owner_judgments.csv` hiện SHA-256 `a1a45b5925e1a2f4dd0ad0e3eb93b870383eee75739c7b281ff4a7b5cd17e53c`; review log local SHA-256 `4890cf39407f2fb42de935d91533fbd7afdbb571e282fdc97796caeb55a02a3c`; review manifest SHA-256 `16bd8d613cd6a486a2da75dffd36b821f027725942853cffd64d0e20116e6e14`.
- Theo chỉ dẫn chủ dự án “sửa theo reviewer”, 39/39 mục bị gắn cờ được đổi `rel_final` thành `U`; mỗi old/new, lý do, actor và thời điểm có change event. Nhãn cuối: 428 `0`, 39 `1`, 62 `2`, 56 `U`; `rel_rater2` trống. Judgments SHA-256 hiện tại `5d1ccc37457c784feb7ff318ab40d9af2549516185e02f0f32c21b0d7af0cf3f`; judgment tại lúc audit `a1a45b5925e1a2f4dd0ad0e3eb93b870383eee75739c7b281ff4a7b5cd17e53c`; change log `a73c12106bd7b0b1a397d9bd1ba41c136323bac6db2fd878e21a1a85a9125d41`.
- Một comment audit cho `BI-AC7CBAB8F208` nói về protein structure, không khớp query RNA-seq; comment gốc được giữ bất biến và sai lệch này được ghi trong owner response. Không dùng comment sai làm chứng cứ.
- Review log hiện hành SHA-256 `2416bdc4b6a4c70bbaaf49b2fcc6b5588ec551e35470ba025bcb7adffc1b8c0d`; snapshot audit ban đầu giữ riêng với SHA-256 `4890cf39407f2fb42de935d91533fbd7afdbb571e282fdc97796caeb55a02a3c`. Review manifest hiện hành SHA-256 `db28f286eefafa223c679485362ed95adcb016f633244ba4710b639bea136682`.
- Đã xuất qrels nháp local `data_processed/g9_test_pool_current_14_q40_v1/unblinded_draft/qrels_test_current_14_q40_v1_draft_2026-12-18.csv`, SHA-256 `1dcdf0ca12351ad4a82e248e9956c6653f9f7dda0ef80e12871b50c6336c5c71`; 585 dòng, nhãn `0/1/2/U` hợp lệ, 39 owner actions, không còn action chờ. Manifest ghi `draft_owner_review_complete_pending_qrels_approval`; chưa đóng băng và chưa tính metrics.
- `evaluation_eligibility.csv` đã lập đủ 30 query, SHA-256 `0d6c3b74e25f747bba12150c0cd19dc9dcde9a1105c03503ad01f8b38b4b26ab`: 7 `complete_case`, 23 `unresolved_u`, 0 `missing_label`, 0 `empty_pool`. L/P/S lần lượt: L 2/8, P 1/9, S 4/6 (complete/unresolved). Ngưỡng H1 v6 yêu cầu ít nhất 24/30 complete-case; bản nháp hiện tại chưa đạt điều kiện này. Không chạy metrics và không đưa ra kết luận H1 trước khi qrels được duyệt/đóng băng.
- Qrels, mapping, review/change log và eligibility cấp query vẫn local, không commit. Metrics/bootstrap chỉ chạy sau khi chủ dự án duyệt qrels test draft.
