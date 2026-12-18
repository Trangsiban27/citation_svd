# G5 — Embedding LSA thăm dò trên current_14

- **Ngày chạy:** 2026-12-18
- **Run:** `lsa_current14_k100_exploratory_seed42`
- **Đầu vào:** CSR TF-IDF `39021 × 21559`, SHA-256 `6ab744b253e12df631b75afd75c658d93dc7f59fe01dd6005a4b36ddf0aebf63`.
- **Cấu hình:** `k=100`, `algorithm=randomized`, `n_iter=7`, `n_oversamples=10`, `power_iteration_normalizer=auto`, `tol=0`, `random_state=42`, float32; scikit-learn 1.6.1, NumPy 2.4.6, SciPy 1.16.3, Python 3.13.18.

## Kết quả chạy

| Chỉ số | Kết quả |
|---|---:|
| Thời gian `fit_transform` | 0,6285 giây |
| Shape embedding | 39.021 × 100 |
| Năng lượng chiếu `R_k^proj = ||XW||²_F / ||X||²_F` | 0,1304755680 |
| Sai số tương đối `E_k^proj = sqrt(1 − R_k^proj)` | 0,9324829392 |
| Sai số trực chuẩn lớn nhất của `WᵀW − I` | 0,00005472 |
| Vector chiếu tài liệu bằng 0 | 0 |
| Chuẩn L2 nhỏ nhất/lớn nhất sau chuẩn hóa | 0,99999976 / 1,00000024 |
| Embedding đã chuẩn hóa | 15.608.528 byte |
| `components_` | 8.623.728 byte |
| Tệp model | 8.130.700 byte |

`XW` được dùng làm embedding tài liệu; `W = components_.T`. Năng lượng được tính từ `XW` và chuẩn Frobenius của ma trận TF-IDF sparse, không dùng tổng `explained_variance_ratio_`. Embedding tài liệu được chuẩn hóa L2; số vector chiếu bằng 0 được ghi riêng.

## Giới hạn

- `k=100` chỉ là một cấu hình thăm dò trong các giá trị đề xuất của v6. Chưa có query set/qrels development để so sánh `k`; không chọn đây là cấu hình cuối và không chạy test retrieval.
- Đây là randomized SVD, nên chỉ báo cáo nghiệm xấp xỉ; chưa tuyên bố tối ưu tuyệt đối.
- Toy SVD chính xác, tái dựng hạng 1/2, phép chiếu truy vấn `qᵀW`, Top-K và đánh giá chất lượng chưa hoàn thành. G5 vẫn mở.
- Model, components và embedding được giữ trong `data_processed/` bị Git bỏ qua; không đẩy dữ liệu dẫn xuất lên remote.
