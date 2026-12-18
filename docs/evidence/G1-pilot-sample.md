# Bằng chứng pilot LSA trên Colab

- **Ngày chạy:** 2026-12-18 UTC
- **Phân loại:** pilot kỹ thuật / smoke test; không phải corpus chính thức, không phải benchmark, không dùng để suy luận về chất lượng toàn GIANT.
- **Notebook:** `notebooks/colab_lsa_pilot.ipynb`
- **Nguồn mẫu:** 500 bản ghi `citationStyle=0` đầu tiên lấy từ `1 Billion Citation Dataset, v1 (17).csv`; script quét 500 bản ghi để lấy đủ mẫu. Mẫu CSV và manifest nằm dưới `data_raw/` (bị Git bỏ qua).
- **SHA-256 mẫu:** `101afe77a10acf61e4d4c372712fc14b733dd6f81a9d4b50af45925f270ebf80`
- **Nhận dạng tệp code hiện tại:** script `7c90503c7b1f322838e7068e408e4f76b9347f75cb578ce505586428dc9b61f0`; notebook `ead29f2ce9326655eabe79cd7554113b1652bc023e909ca5124bc891cef6db84`. Đây là hash của file trong workspace sau review, chưa gắn với commit hoặc log output gốc của runtime Colab.
- **Giới hạn provenance:** SHA-256 shard `(17)` được ghi sau lần chạy tại `audit/file_fingerprints.csv` (`4d45c9834aa23d992d885adbc961773cdc1c2297f7783006225769a1ab472412`); notebook runtime không lưu output vào bản local. Vì hash nguồn được tính sau chạy và không có `code_commit`, chưa thể ràng buộc độc lập các số chạy với đúng hash đầu vào/commit code. Sau pilot, chủ dự án xác nhận cả 14 CSV hiện có, gồm shard `(17)`, thuộc phạm vi `current_14`. Mẫu chỉ giữ bốn trường `doi`, `articleType`, `citationStyle`, `citationStringAnnotated`.

## Môi trường

Notebook chạy trên Google Colab, backend Google Compute Engine Linux x86_64: Python 3.13.18, NumPy 2.4.6, SciPy 1.16.3, scikit-learn 1.6.1. Runtime báo khoảng 12.67 GB RAM và 225.83 GB ổ đĩa tổng. Đây là ảnh chụp của phiên pilot, không phải mức tài nguyên được đảm bảo cho lần chạy sau.

## Kết quả chạy

- Đã đọc 500 bản ghi; 489 DOI duy nhất có tiêu đề sau chuẩn hóa/trích xuất.
- Parser: 457 tiêu đề parse XML, 32 phục hồi bằng fallback, 11 thiếu tiêu đề; 0 parse failure và 0 DTD bị chặn. Tổng 500 bản ghi.
- TF-IDF: `N_fit=489`, `N_index=453`, ma trận tài liệu × term có shape `(453, 539)`, `nnz=2477`, `float32`, CSR dùng 21,632 bytes.
- `E1_T1_k25_seed42_sample`: randomized Truncated SVD với `k=25`, `n_iter=7`, seed 42; thời gian fit quan sát 0.046 s. `energy_Rk_proj=0.3047723174`, `error_Ek_proj=0.8338031438`; embedding 45,300 bytes, components 53,900 bytes.
- Ba truy vấn tiêu đề mẫu trả được Top-5 từ cả baseline TF-IDF/cosine và LSA/cosine. Do truy vấn lấy từ chính corpus, tài liệu tự khớp xuất hiện ở hạng đầu với cosine 1.0; điều này chỉ xác nhận đường chạy, không chứng minh relevance.

Không có query set độc lập, qrels, nhãn relevance, Precision/Recall/nDCG, so sánh suy luận hay kiểm định ý nghĩa thống kê. Vì vậy không báo cáo metric retrieval và không đánh dấu checklist G1 hoàn thành. Kết quả pilot không được dùng để chọn cấu hình test chính thức.

Review độc lập lần hai được lưu tại [`G1-pilot-review-2.md`](G1-pilot-review-2.md). Reviewer xác nhận sample hash và tính toán smoke test ở mức mã nguồn, đồng thời lưu các giới hạn cần xử lý trước tuning/audit.

## Tái lập mẫu

```bash
python3 scripts/prepare_pilot_sample.py
```

Lệnh mặc định ghi CSV và sidecar manifest vào `data_raw/`. Hash trong manifest xác nhận chính xác mẫu được tải lên notebook; nó không phải hash của file nguồn đầy đủ.
