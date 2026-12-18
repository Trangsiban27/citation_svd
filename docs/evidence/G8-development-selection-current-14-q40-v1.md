# G8 — Chọn k development và khóa cấu hình E1

- **Trạng thái:** G8 PASS; đã chọn và khóa `k=50` trước khi xếp hạng test.
- **Query set:** `current_14_q40_v1`, SHA-256 `5f284ac6bb81370b1b4766c75384903b8f0660a64cc35b2f849622d37714d7e5`.
- **Qrels development:** `qrels_dev_current_14_q40_v1_2026-12-18`, SHA-256 `f9baf838c2b025103f492ee5a2ed69f283bb0c73d8a4b16e270c02e6e5360720`.
- **Pool:** `POOL_DEV_current_14_q40_v1_tfidf_lsa_k25_50_100_200_top10`, 393 query–DOI pairs.
- **Kết quả máy:** `data_processed/g7_dev_pool_current_14_q40_v1/development_metrics_v1/` (bị Git bỏ qua). Summary SHA-256 `e97e1df89daab9c47cb2942256660ccaf18011ae59ba0ab55cab11b2f4b9a56f`; manifest xác nhận `test_used=false`.
- **Cấu hình khóa hiện hành:** [`config/experiment_config.lock.json`](../../config/experiment_config.lock.json), lock `E1_current_14_q40_v1_k50_lock_v1_1`, SHA-256 `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57`; model SVD [`config/svd_e1_test_k50_locked.json`](../../config/svd_e1_test_k50_locked.json), SHA-256 `1cf4df03797ace9e846d4b93f9617feec1a6ed3be25b37d01fa4527157bcbddc`.
- **Mã nguồn đã khóa:** phần truy xuất `8ea7576`; pipeline chuẩn bị test/pool mù `3590d92` (Author/Committer đúng danh tính dự án).
- Bản khóa đầu `76562a29` được supersede trước lần xếp hạng test thành công: lần gọi đầu dừng ở kiểm tra đường dẫn cấu hình và không ghi ranking; bản hiện hành chỉ cập nhật lý do/commit sửa lỗi, không đổi k hay phương pháp.

## Kết quả chọn k

Theo v6, điểm lựa chọn là pooled nDCG@10 trung bình trên cùng các query `complete_case`, với IDCG tính từ toàn bộ pool frozen. Chỉ có `DEV-S-02` và `DEV-S-03` đủ điều kiện (2/10); tám query còn `U`. Không có query thiếu nhãn hoặc pool rỗng.

| Hệ thống | k | Mean nDCG@10 | Δ so với TF-IDF |
|---|---:|---:|---:|
| E1_T0 TF-IDF | — | 0.956022 | 0.000000 |
| E1_T1 LSA | 25 | 0.033127 | -0.922895 |
| E1_T1 LSA | **50** | **0.097595** | **-0.858428** |
| E1_T1 LSA | 100 | 0.000000 | -0.956022 |
| E1_T1 LSA | 200 | 0.000000 | -0.956022 |

`k=50` được chọn theo đúng quy tắc có điểm trung bình cao nhất trong các k LSA; hòa chính xác thì chọn k nhỏ hơn. Đây không phải kết luận LSA tốt hơn baseline: trong development, TF-IDF cao hơn mọi LSA candidate.

## Độ nhạy và giới hạn

- Leave-one-query-out: bỏ `DEV-S-02` thì chọn `k=50`; bỏ `DEV-S-03` thì các điểm LSA đều bằng 0 và quy tắc hòa chọn `k=25`. Chỉ 1/2 fold khớp lựa chọn toàn mẫu. Đây là lựa chọn k kém ổn định vì mẫu complete-case rất nhỏ.
- Cả hai query complete-case đều thuộc Specialized; không thể suy rộng lựa chọn này sang các nhóm L/P.
- Độ nhạy `U→0/1/2` được báo riêng trên 10 query, không dùng để retune. Trong cả ba kịch bản, mọi candidate LSA đều thấp hơn TF-IDF.
- Không dùng ranking test hoặc nhãn test để chọn k. Chưa có kết luận H1 từ development.
- Chủ dự án đã xác nhận “duyệt” lựa chọn development. Timestamp của tin nhắn không có trong log hệ thống; không suy diễn thời điểm phê duyệt chính xác.

## Cấu hình đã khóa trước test

- Corpus `current_14_files`; danh sách DOI SHA-256 `59694a9b392e05815852c26df8d7f520fa86490fa5d07e44eecde3d9a6feb227`; ma trận TF-IDF SHA-256 `6ab744b253e12df631b75afd75c658d93dc7f59fe01dd6005a4b36ddf0aebf63`.
- Giữ nguyên tokenizer/TF-IDF `title_tfidf_initial_v1` và cấu hình SVD: `k=50`, randomized, 7 iterations, 10 oversamples, normalizer `auto`, `tol=0`, seed 42, float32.
- Query set, Pool A (union Top-10 T0/T1 theo DOI), qrels protocol v1.2, cách xử lý `U`, tie-break, metrics và ngưỡng H1 v6 đều đã ghi trong config lock.
- Khóa bootstrap percentile ghép cặp 95%, 10.000 lần, seed 42; lấy mẫu theo `information_need_id` khi có nhiều query cùng nhu cầu, nếu không theo query. Seed được ấn định trước test để tái lập, không thay đổi số lần bootstrap hay cách tính CI đã đăng ký.
- Chỉ đăng ký Pool A cho lần test chính. Pool B/C và mẫu 9 query khảo sát pooling chưa được đăng ký; sẽ không chọn mẫu đó sau khi xem ranking.
- Ngưỡng H1 giữ nguyên v6: ít nhất 24/30 test query complete-case; cận dưới CI 95% của Δ > 0; nếu còn U, cả ba Δ phải dương và khoảng lớn nhất–nhỏ nhất không quá 0,02 nDCG.

Không có ranking test, qrels test hoặc test metrics trong evidence này.
