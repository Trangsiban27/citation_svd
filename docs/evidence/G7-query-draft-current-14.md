# G7 — Bộ query nháp cho current_14

- **Ngày:** 2026-12-18
- **Trạng thái:** bản nháp chờ chủ dự án duyệt; chưa khóa, chưa chạy rankings, chưa tạo qrels/relevance labels.
- **Tệp query:** `queries/queries_draft_current_14.csv`.
- **Độ phủ cục bộ:** `/data/processed/query_draft_diagnostics_current_14_v1.csv` (bị Git bỏ qua).

## Phân bổ và tách nhu cầu thông tin

| Split | L — lexical | P — paraphrase | S — specialized | Tổng |
|---|---:|---:|---:|---:|
| Development | 4 | 3 | 3 | 10 |
| Test | 10 | 10 | 10 | 30 |

L dùng cụm từ có mặt trực tiếp trong title; P diễn đạt lại nhu cầu bằng từ ngữ khác; S dùng thuật ngữ chuyên ngành hoặc nhiều khái niệm. Những câu biểu đạt cùng nhu cầu được đặt cùng `information_need_id` và cùng split. Script kiểm tra không có `information_need_id` xuất hiện ở cả development lẫn test. Hiện có 24 nhóm nhu cầu thông tin.

## Khảo sát chủ đề trước khi xem thứ hạng

Số DOI có title chứa tất cả token của cụm lexical, không phụ thuộc thứ tự:

| Nhóm | Cụm lexical | DOI có đủ token |
|---|---|---:|
| Development | `epidemiology` | 22 |
| Development | `finite element analysis` | 8 |
| Development | `water quality` | 12 |
| Development | `supply chain` | 13 |
| Test | `neural networks` | 32 |
| Test | `renewable energy` | 7 |
| Test | `image segmentation` | 6 |
| Test | `drug discovery` | 6 |
| Test | `support vector machines` | 6 |
| Test | `protein structure prediction` | 3 |
| Test | `deep learning` | 3 |
| Test | `computer vision` | 2 |
| Test | `solar energy` | 5 |
| Test | `machine learning` | 13 |

Chạy kiểm tra query trong Docker với vectorizer và SVD thăm dò hiện tại, không tính similarity/rank:

- 40/40 query có vector TF-IDF khác 0.
- 0/40 query có vector LSA bằng 0 với cấu hình thăm dò `k=100`.
- Feature coverage: nhỏ nhất `0,75`, trung bình `0,9758`, lớn nhất `1,00`.
- 6 query có ít nhất một token OOV: `TEST-P-02`, `TEST-P-03`, `TEST-P-06`, `TEST-P-07`, `TEST-S-04`, `TEST-S-07`. Đây là thông tin để chủ dự án xem xét; không dùng để xem thứ hạng hoặc tự sửa câu.

## Giới hạn và bước tiếp theo

- `author` ghi rõ đây là AI draft, còn chờ chủ dự án duyệt; `frozen_at` để trống và `draft_status=needs_owner_review`.
- Các query chưa được xác nhận nội dung, chủ đề, category hoặc phân chia development/test. Không dùng bộ này làm tập đánh giá chính thức trước khi chủ dự án duyệt và khóa.
- Chưa xem kết quả retrieval, không tạo nhãn relevance/qrels, không gán `0/1/2/U`.
- Sau khi được duyệt, cập nhật metadata người soạn/thời điểm, khóa `query_set_id`, rồi mới chạy Top-K. Nhãn qrels vẫn do người có trách nhiệm tạo; `lsa-reviewer-2` chỉ review nhãn đã có.
