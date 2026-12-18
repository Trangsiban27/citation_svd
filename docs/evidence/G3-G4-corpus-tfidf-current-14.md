# G3–G4 — Corpus title và TF-IDF trên 14 tệp hiện có

- **Ngày chạy:** 2026-12-18
- **Phạm vi:** `current_14`, gồm toàn bộ 14 CSV đã được chủ dự án xác nhận; G1 ghi nhận 63.364.642 bản ghi hợp lệ.
- **Môi trường:** Docker `citation_svd-lsa`, Python 3.13.18, NumPy 2.4.6, SciPy 1.16.3, scikit-learn 1.6.1.
- **Quyết định nguồn title:** dùng phần tử `<title>` sẵn có trong `citationStringAnnotated`, theo [DEC-002](../decisions/DEC-002-dung-title-san-co.md). Không gán nhãn mới. Đây không phải nhãn qrels và không chứng minh độ chính xác của parser.

## Lệnh đã chạy

```bash
docker compose run --rm lsa python scripts/build_title_corpus.py
docker compose run --rm lsa python scripts/build_tfidf_index.py
```

Lượt fit cuối được ghi trong `data_processed/tfidf_current_14_v1_checked/`; bản ghi corpus ở `data_processed/corpus_title_current_14_v1/`. Hai thư mục này bị Git bỏ qua.

## Corpus Title-only

| Bước | Số lượng |
|---|---:|
| DOI duy nhất trong audit | 40.505 |
| DOI có title ở style `0` | 39.800 |
| DOI cần tìm fallback ở style khác | 705 |
| Title fallback tìm thấy | 0 |
| DOI có title được đưa vào `N_fit` | 39.800 |
| DOI không có title ở bất kỳ style nào | 705 |
| Xung đột trong các ứng viên đã kiểm tra | 0 |

Mỗi DOI có một dòng trong `corpus_manifest.csv`, gồm DOI, title nguồn, file, số bản ghi, style, trạng thái parser, cách trích xuất, xung đột và lý do loại. Các DOI có title được xếp theo DOI chuẩn hóa để tạo danh sách corpus; chỉ mục sau đó có ánh xạ riêng từ hàng ma trận về DOI và nguồn.

Phạm vi kiểm tra xung đột gồm các ứng viên style `0` và các bản ghi fallback của 705 DOI thiếu title ở style `0`. Chưa phân tích title ở style khác cho 39.800 DOI đã có title style `0`; vì vậy chưa thể kết luận không có xung đột toàn cục giữa các style, và C-02 vẫn mở.

Trong 39.800 DOI được chọn, 37.371 ở trạng thái `parse_ok` và 2.429 ở trạng thái `recovered`. Đây là trạng thái kỹ thuật của parser, không phải kết quả đánh giá đúng/sai. 705 DOI còn lại không có phần tử title dùng được sau khi quét đủ 14 file.

- SHA-256 manifest corpus: `7cace168dd8a909bcf547d579ae24052c6dfc9662e1c551d63ed00c51ddcb33c`.
- SHA-256 danh sách DOI có title: `59694a9b392e05815852c26df8d7f520fa86490fa5d07e44eecde3d9a6feb227`.

## Chỉ mục TF-IDF ban đầu

Cấu hình lấy từ `config/tfidf_baseline_v1.json` theo mức khởi đầu của v6: unigram, `min_df=2`, `max_df=0.95`, `max_features=30000`, `sublinear_tf=True`, `smooth_idf=True`, chuẩn L2. Đây chưa phải cấu hình được chọn bằng development.

| Chỉ số | Kết quả |
|---|---:|
| `N_fit` | 39.800 |
| Vector 0 sau fit | 779 |
| `N_index` | 39.021 |
| Shape `X` (tài liệu × từ) | 39.021 × 21.559 |
| `nnz` | 341.488 |
| Mật độ | 0,0004059275 (0,04059%) |
| CSR data + indices + indptr | 2.887.992 byte |
| Tệp ma trận nén | 1.893.749 byte |
| Dtype | float32 |
| Chuẩn L2 nhỏ nhất/lớn nhất | 0,99999988 / 1,00000012 |

Script dừng nếu có NaN/vô cực, vector khác 0 không đạt chuẩn L2 gần 1, hoặc DOI hàng ma trận trùng/không khớp số hàng. Vector 0 được loại sau khi fit, giữ nguyên `N_fit` và IDF; không fit lại.

- SHA-256 cấu hình TF-IDF: `2e99c10e8e878e398809382245b4a9c2afeec74019094a201a5ce20a5d03ece9`.
- SHA-256 ma trận CSR nén: `6ab744b253e12df631b75afd75c658d93dc7f59fe01dd6005a4b36ddf0aebf63`.
- SHA-256 ánh xạ hàng–DOI: `481ec1e7401a1bbff697dbab254204abbca843db471890205a1cdef8d67e9375`.

## Giới hạn còn mở

- Chủ dự án yêu cầu bỏ bước kiểm định thủ công từng mẫu. EM, token F1, extraction coverage, false acceptance và khoảng tin cậy parser **chưa đo**; G2 vẫn mở và parser chưa được xác nhận về độ chính xác.
- Tokenizer mặc định của scikit-learn bỏ token một ký tự như `R`/`C`; `C++` bị tách thành `C` rồi bị bỏ. Tiền xử lý ngôn ngữ, kiểm tra 10 ví dụ trước/sau, URL/DOI/năm, so sánh `min_df`, query `transform()` và ví dụ TF-IDF tính tay chưa hoàn thành.
- Chưa chạy SVD, truy xuất, query set hoặc qrels; chưa có kết quả relevance hay kết luận H1.
- Số liệu chỉ thuộc 14 file hiện tại; dữ liệu bổ sung sau này cần scope/corpus version mới.
