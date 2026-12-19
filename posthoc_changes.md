# Thay đổi hậu nghiệm

Tính đến lúc khóa cấu hình E1 trong G8, chưa có thay đổi hậu nghiệm sau khi xem test vì chưa chạy test. Nếu có thay đổi sau khi xem bất kỳ kết quả test nào, ghi ngày, thay đổi, lý do, người thực hiện, run ID và đánh dấu rõ là phân tích khám phá; không thay thế kết quả theo cấu hình khóa.

## Vùng làm việc hậu kiểm E1

- `original` là query set, config lock, model, pool, rankings, qrels, fixtures và metrics đã dùng trong E1. Đọc theo checksum trong [snapshot gốc](docs/evidence/posttest_original_snapshot.md). Nếu checksum lệch hoặc thiếu file, dừng và ghi sai khác.
- `audited` là output kiểm tra mới trong `data_processed/posthoc/` hoặc biên bản đối chiếu. Dùng thư mục output mới; quyền truy cập đối với các chi tiết cấp bản ghi giữ như artifact gốc. Kiểm tra lại hash gốc sau phép tính.
- `exploratory` là run mới khi đổi corpus, k, nhãn hoặc cách phân tích. Cấp phiên bản và run ID riêng, ghi phương pháp, ngày, tác giả và lineage. Kết quả này không thay bảng E1 đã khóa.
- Mọi hiệu chỉnh thông tin provenance lưu theo bản bổ sung. Biên nhận xác nhận hash qrels sau metrics là một ví dụ; giữ nguyên manifest freeze ban đầu.
