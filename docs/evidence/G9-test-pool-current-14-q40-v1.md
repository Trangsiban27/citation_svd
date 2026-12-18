# G9 — Pool A test `current_14_q40_v1`

- **Trạng thái:** Đã chạy ranking đúng 30 test query và tạo Pool A; chưa có nhãn qrels test. G9 chưa đóng.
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
- Cả 39 outcome không phải `no_issue` đang chờ owner action: trong 37 `insufficient_evidence`, nhãn hiện có là 34 `0` và 3 `1`; hai `owner_review_needed` hiện là `1`. Nhận xét audit giữ trong review log riêng, không đưa vào qrels.
- Queue local `owner_action_queue_test.csv` có 39 mục, SHA-256 `0ce7a282955e35c9ae9b55a9942ff57b26a71328b9527acfa9d9aa4128836eaa`; không có DOI/ranking và không thay đổi nhãn.
- Chưa có phản hồi đủ 39 mục, do đó chưa xuất qrels nháp, chưa đóng băng qrels và chưa tính test metrics. Qrels/test rows và audit log cấp mục giữ local, không commit.
