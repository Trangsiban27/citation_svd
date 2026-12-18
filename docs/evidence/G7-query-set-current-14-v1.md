# G7 — Biên bản khóa query set `current_14_q40_v1`

- **Trạng thái:** Đã được chủ dự án duyệt và khóa.
- **File chính thức:** [`queries_current_14_v1.csv`](../../queries/queries_current_14_v1.csv)
- **Manifest/checksum:** [`query_set_current_14_v1_manifest.json`](../../queries/query_set_current_14_v1_manifest.json)
- **query_set_id:** `current_14_q40_v1`
- **approved_by:** `Trangsiban27`
- **approved_at:** `2026-12-18T19:23:19+07:00`
- **frozen_at:** `2026-12-18T12:23:19Z`
- **SHA-256:** `5f284ac6bb81370b1b4766c75384903b8f0660a64cc35b2f849622d37714d7e5`
- **Phạm vi corpus:** `current_14`, gồm đủ 14 CSV hiện được giao.

## Kiểm tra bản khóa

- Tổng 40 query: development 10 (`4 L/3 P/3 S`), test 30 (`10 L/10 P/10 S`).
- Có 27 `information_need_id`; không có information need xuất hiện ở cả development và test.
- So sánh theo các trường nội dung/provenance (`query_id`, `information_need_id`, `information_need`, `query_text`, `category`, `language`, `split`, `author`, `creation_method`) cho thấy không đổi so với bản draft đã được duyệt.
- Metadata đồng nhất trên toàn CSV: `approval_status=approved`, `review_status=approved`, `draft_status=approved_frozen`; `approved_by`, `approved_at`, `query_set_id` và `frozen_at` không để trống.
- `author` vẫn ghi nguồn tạo nháp AI; phê duyệt của chủ dự án được ghi riêng, không chuyển chủ quyền tác giả nội dung.
- Seed không áp dụng vì query được biên tập thủ công, không lấy mẫu ngẫu nhiên.

Sau khóa, không chỉnh sửa query hoặc split. Mọi thay đổi cần quyết định AMEND mới, phiên bản query set mới và changelog; không ghi đè bản này. Chưa chạy ranking test, chưa chọn k và chưa tạo qrels/nhãn.
