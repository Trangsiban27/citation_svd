# Bằng chứng kiểm kê XML/title trên khối style 0

- **Phạm vi:** 40.521 bản ghi style `0` thuộc 14 CSV `current_14`; 40.505 DOI chuẩn hóa duy nhất. Audit trước đã xác nhận style `0` là khối đầu và theo thứ tự thống nhất trên cả 14 tệp.
- **Lệnh:** `python3 scripts/audit_titles.py`; chạy trên workspace cục bộ sau `python3 scripts/audit_giant.py`.
- **Thời điểm UTC:** `2026-12-18T08:57:17+00:00`.
- **Parser:** `title-audit-1.0`; SHA-256 `27b9095d833021778d000f8717f71e70c862ece115721744fae3752a39bc8a6c`. DTD/ENTITY declarations bị chặn trước strict XML parse; fallback chỉ lấy cặp `<title>...</title>` khi strict parse thất bại.

## Kết quả

- Strict XML parse thành công: `38,067`; parse lỗi hoặc bị chặn DTD/entity: `2,454`.
- Trạng thái parser trên 40.521 dòng: `37,385` `parse_ok`, `2,431` `recovered`, `705` `missing_or_failed`.
- Parse thành công nhưng không có `<title>`: `682`; `<title>` rỗng: `0`; có title ứng viên: `39,816`.
- **Độ chính xác/trích title sai:** `chưa đo`, vì chưa có nhãn gold của người. Script không tạo nhãn gold; kết quả parser không được dùng làm nhãn tham chiếu.
- So với khảo sát v6: số bản ghi `63.364.642` và DOI `40.505` trùng; lỗi strict XML `2.454` cũng trùng. Có `39.816` bản ghi title ứng viên tương ứng `39.800` DOI khác nhau; khảo sát v6 ghi `39.765` DOI có title sơ bộ. Hai cách trích chưa được đối chiếu đầy đủ, title ứng viên chưa được xác nhận đúng và không được coi là kết quả chất lượng.

## Truy vết DOI mẫu

- `30/30` DOI được lấy ngẫu nhiên bằng reservoir sampling, seed `42`, đã ghép đúng `file → record_number → citationStringAnnotated → title_audit`; trạng thái: `{"missing_or_failed": 1, "parse_ok": 28, "recovered": 1}`.
- Có title ứng viên ở 29/30 mẫu; một mẫu không trích được title, được giữ cùng trạng thái lỗi thay vì tự gán nhãn.
- Tệp `data_processed/g1_audit_current_14/sample_trace_with_title.csv` chứa DOI/citation/title theo bản ghi và bị Git bỏ qua. Bảng tổng hợp an toàn nằm trong `audit/`; DTD, XML lỗi và title sai chưa được gold-đánh giá.

## Kết quả theo tệp

| Tệp | Style 0 | XML parse lỗi | `parse_ok` | `recovered` | `missing_or_failed` | Title ứng viên |
|---|---:|---:|---:|---:|---:|---:|
| `1 Billion Citation Dataset, v1 (17).csv` | 2,893 | 196 | 2,654 | 195 | 44 | 2,849 |
| `1 Billion Citation Dataset, v1 (124).csv` | 2,894 | 185 | 2,651 | 183 | 60 | 2,834 |
| `1 Billion Citation Dataset, v1 (125).csv` | 2,902 | 159 | 2,691 | 155 | 56 | 2,846 |
| `1 Billion Citation Dataset, v1 (126).csv` | 2,898 | 152 | 2,701 | 152 | 45 | 2,853 |
| `1 Billion Citation Dataset, v1 (127).csv` | 2,903 | 196 | 2,673 | 195 | 35 | 2,868 |
| `1 Billion Citation Dataset, v1 (168).csv` | 2,890 | 190 | 2,647 | 187 | 56 | 2,834 |
| `1 Billion Citation Dataset, v1 (169).csv` | 2,890 | 154 | 2,679 | 154 | 57 | 2,833 |
| `1 Billion Citation Dataset, v1 (170).csv` | 2,881 | 179 | 2,652 | 176 | 53 | 2,828 |
| `1 Billion Citation Dataset, v1 (171).csv` | 2,901 | 168 | 2,684 | 167 | 50 | 2,851 |
| `1 Billion Citation Dataset, v1 (211).csv` | 2,893 | 193 | 2,643 | 190 | 60 | 2,833 |
| `1 Billion Citation Dataset, v1 (212).csv` | 2,905 | 172 | 2,694 | 171 | 40 | 2,865 |
| `1 Billion Citation Dataset, v1 (213).csv` | 2,885 | 181 | 2,645 | 180 | 60 | 2,825 |
| `1 Billion Citation Dataset, v1 (214).csv` | 2,884 | 168 | 2,674 | 166 | 44 | 2,840 |
| `1 Billion Citation Dataset, v1 (215).csv` | 2,902 | 161 | 2,697 | 160 | 45 | 2,857 |

D-16 có bằng chứng; D-09 vẫn mở cho tới khi có nhãn gold để đo số trích sai. Mẫu truy vết D-13 được lấy từ DOI hợp lệ trước khi có index cuối, nên D-13 vẫn mở; D-11 cũng chưa hoàn thành. Biên bản và quyết định BLOCK ở `docs/proposal_reviews/G1_review.md`; D-14 có bằng chứng riêng tại `G1-eda-sample.md`.
