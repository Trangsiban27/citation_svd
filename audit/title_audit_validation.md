# Kiểm kê XML/title trên khối style 0

- Thời điểm UTC: `2026-12-18T08:58:56+00:00`.
- Phạm vi: `14/14` tệp; `40,521` bản ghi style 0; `40,505` DOI có khóa chuẩn hóa.
- XML parse thành công nghiêm ngặt: `38,067`; XML parse lỗi/bị chặn DTD: `2,454`.
- Trạng thái parser: `{"missing_or_failed": 705, "parse_ok": 37385, "recovered": 2431}`.
- Không có phần tử title: `682`; title rỗng: `0`; có title ứng viên: `39,816`.
- Số title trích sai: `chưa đo`; cần nhãn gold do người gán. Parser chỉ tạo ứng viên, không tạo nhãn gold.
- Kiểm tra số dòng style 0 khớp full CSV audit: `PASS`; tổng dòng đối soát: `PASS`.
- Truy vết DOI ngẫu nhiên theo seed 42: `30`; DOI/file/dòng/chuỗi gốc khớp title audit: `PASS`.
- Mã parser: `title-audit-1.0`; XML parser chỉ nhận fragment sau khi chặn DTD/entity declarations; fallback chỉ lấy cặp `<title>...</title>` khi strict XML lỗi.
- SHA-256 mã parser: `27b9095d833021778d000f8717f71e70c862ece115721744fae3752a39bc8a6c`.

Đây là inventory trên các bản ghi style 0, không phải đánh giá độ chính xác title. Các CSV cấp bản ghi được giữ trong thư mục bị Git bỏ qua.
