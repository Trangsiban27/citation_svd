# Bằng chứng audit CSV toàn bộ GIANT được giao

- **Phạm vi:** `current_14`, cả 14 CSV được chủ dự án xác nhận là phần giảng viên giao; dữ liệu bổ sung sau này cần phiên bản phạm vi riêng.
- **Thời điểm audit (UTC):** `2026-12-18T08:49:12+00:00`.
- **Địa điểm chạy:** workspace cục bộ; đây là audit CSV/DOI/style, chưa phải lần train LSA trên Colab.
- **Lệnh:** `python3 scripts/fingerprint_assigned_files.py --output /tmp/citation_svd_fingerprints_20261218.csv --manifest-output /tmp/citation_svd_manifest_20261218.csv`, sau đó `python3 scripts/audit_giant.py`.
- **Phiên bản parser audit:** `audit_giant.py@sha256:effa79dc4d21ed841adf4eb92b1c6d429c361a502b5c0370cfd3e6a3b6d22be8`.
- **Checksum:** tính lại SHA-256 cho 14 tệp; cả kích thước và SHA-256 khớp fingerprint đã lưu trước đó. Tổng dung lượng `28,104,963,125` byte.

## Kết quả tổng hợp

- `14/14` tệp đọc xong; `Σ(row_count)=63,364,642`; `valid_row_count=63,364,642`; `invalid_row_count=0`.
- `csv_error=0`, `schema_error=0`; không có dòng dư chứa giá trị ngoài schema; không thiếu giá trị bắt buộc.
- Header có trường cuối không tên do dấu phẩy cuối; cả `63,364,642` bản ghi có giá trị trường này rỗng, xác nhận có thể bỏ trường đó.
- DOI thiếu/sai định dạng: `0/0`; DOI hợp lệ duy nhất trên phép hợp 14 tệp: `40,505`. `unique_doi_count` theo từng tệp ghi riêng trong manifest; không cộng các số theo tệp để suy ra số toàn cục.
- `citationStyle`: `1,564` mã; `articleType`: `21` mã; tổng tần suất style bằng `63,364,642` bản ghi. Riêng style `0`: `40,521` bản ghi.
- Cả 14 tệp có cùng thứ tự khối style tăng dần, bắt đầu bằng `0`; mỗi tệp có 1.564 khối/mã xuất hiện. Kiểm tra này chỉ xác nhận bố cục, không thay cho audit XML/title.
- Đối soát manifest: `Σ(manifest.row_count)=total_rows=63,364,642`; kích thước và SHA-256 khớp fingerprint; trạng thái audit `PASS`.
- Đề cương v6 khảo sát `63,364,642` bản ghi và `40,505` DOI: hai số này trùng kết quả audit phạm vi `current_14`. Số `39,765` tiêu đề sơ bộ vẫn chưa được kiểm chứng trong lượt này.

## Row count và DOI unique theo tệp

| Tệp | `row_count` | `unique_doi_count` | `distinct_style_count` |
|---|---:|---:|---:|
| `1 Billion Citation Dataset, v1 (17).csv` | 4,523,989 | 2,893 | 1,564 |
| `1 Billion Citation Dataset, v1 (124).csv` | 4,525,467 | 2,893 | 1,564 |
| `1 Billion Citation Dataset, v1 (125).csv` | 4,538,048 | 2,902 | 1,564 |
| `1 Billion Citation Dataset, v1 (126).csv` | 4,531,682 | 2,898 | 1,564 |
| `1 Billion Citation Dataset, v1 (127).csv` | 4,539,545 | 2,903 | 1,564 |
| `1 Billion Citation Dataset, v1 (168).csv` | 4,519,126 | 2,890 | 1,564 |
| `1 Billion Citation Dataset, v1 (169).csv` | 4,519,288 | 2,890 | 1,564 |
| `1 Billion Citation Dataset, v1 (170).csv` | 4,505,152 | 2,881 | 1,564 |
| `1 Billion Citation Dataset, v1 (171).csv` | 4,536,383 | 2,901 | 1,564 |
| `1 Billion Citation Dataset, v1 (211).csv` | 4,523,844 | 2,893 | 1,564 |
| `1 Billion Citation Dataset, v1 (212).csv` | 4,542,764 | 2,905 | 1,564 |
| `1 Billion Citation Dataset, v1 (213).csv` | 4,511,344 | 2,885 | 1,564 |
| `1 Billion Citation Dataset, v1 (214).csv` | 4,509,858 | 2,884 | 1,564 |
| `1 Billion Citation Dataset, v1 (215).csv` | 4,538,152 | 2,902 | 1,564 |

## Đầu ra và giới hạn chia sẻ

- Đầu ra tổng hợp đã lưu trong `audit/`: `manifest.csv`, `file_audit.csv`, `style_counts.csv`, `audit_log.jsonl`, `audit_validation.md`; các tệp không chứa DOI/citation cấp bản ghi.
- `data_processed/g1_audit_current_14/doi_audit.csv`, `sample_trace.csv`, `title_audit.csv` và `sample_trace_with_title.csv` chứa DOI/citation/title theo bản ghi nên vẫn bị Git bỏ qua. 30/30 DOI mẫu đã được nối tới file, dòng, chuỗi gốc và ứng viên title; chi tiết ở `G1-title-audit.md`.
- XML/title đã được kiểm kê ở `G1-title-audit.md`; chất lượng trích title chưa được gold-đánh giá. EDA sample theo seed cố định đã tạo ở `G1-eda-sample.md`. Chưa lập funnel đến vector khác 0/`N_index` và chưa train mô hình LSA trên corpus đầy đủ.
- G1 chưa đóng; biên bản `docs/proposal_reviews/G1_review.md` ghi quyết định BLOCK và các bước còn thiếu.
