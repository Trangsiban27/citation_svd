# Bảng đối chiếu yêu cầu Bài 1.6

Đối chiếu bản PDF đã dàn và Markdown nguồn. PDFKit đọc được 4 trang, mỗi trang khoảng 595,3 × 841,9 pt (A4). Hồ sơ RPT-16 ghi hai cột, cỡ chữ 12 và đã có lần kiểm tra ảnh render. Bảng ghi vị trí trên PDF hiện có.

| Yêu cầu | Vị trí | Minh chứng |
|---|---|---|
| Phạm vi dữ liệu, tiền xử lý và lưu đồ | Trang 1, mục 2.1 và lưu đồ pipeline | 14 tệp, trích title, loại trùng DOI, chuẩn hóa. [Đối chiếu phạm vi](scope_reconciliation.md) |
| Xử lý bằng TF-IDF và SVD | Trang 1, mục 2.2 | Ma trận từ × tài liệu, IDF, chuẩn L2, các thành phần SVD. [Kiểm tra artifact](original_pipeline_verification.md) |
| Hậu xử lý và đánh giá | Trang 2, mục 2.3 | Cosine, Top-K, Pool A, qrels và CI |
| Mã giả, ví dụ và kết quả | Trang 2, mục 3 và 4 | Ví dụ tính tay TF-IDF/SVD và Top-5 query development, bảng nDCG@10 theo U. [Đối chiếu Top-5 local](retrieval_examples_audit.md) |
| Hình phân tích, thảo luận và chỉ dẫn mã | Trang 3, cuối mục 4 đến mục 6 | Biểu đồ chênh lệch, P@5/MRR, giới hạn, kết luận, đường dẫn GitHub. [Tái tính metrics nội bộ](metric_reproduction.md) |
| Nguồn tham khảo | Trang 3–4 | Danh mục tài liệu nền và bài phương pháp |
| Minh chứng mã, dữ liệu và số liệu | Phần mã nguồn trong báo cáo và phụ lục riêng | [Mã GitHub](https://github.com/Trangsiban27/citation_svd) · [Phụ lục tài liệu](../../report/phu_luc_tai_lap_G12.md) · [Dấu vết thực nghiệm gốc](posttest_original_snapshot.md) |

Bằng chứng về bố cục áp dụng cho bản nộp hiện tại. Bảng chi tiết theo DOI và artifact nghiên cứu giữ local.
