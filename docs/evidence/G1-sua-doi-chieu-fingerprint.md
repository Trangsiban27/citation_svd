# Sửa kiểm tra fingerprint trong audit G1

- **Ngày:** 2026-12-18; phạm vi thay đổi `scripts/audit_giant.py` và hướng dẫn Docker.
- **Vấn đề:** phiên bản cũ của audit kiểm tra tập tên tệp, định dạng SHA-256 và kích thước, nhưng không tự tính lại hash nguồn trong chính lượt audit. Vì vậy `manifest_fingerprints_match_assignment` ở log cũ không chứng minh hash được tính lại ở bước audit. Lượt đối soát độc lập trước đó đã tính lại và xác nhận 14/14 hash nguồn khớp; xem `G1-doi-soat-lai.md`.
- **Thay đổi:** trước khi đọc CSV mỗi tệp, tính SHA-256 theo luồng và so với fingerprint đầu vào. Nếu hash hoặc kích thước khác, dừng với mã lỗi; đối chiếu metadata tệp trước/sau tính hash và sau audit để phát hiện tệp thay đổi trong lúc đọc. Ghi kết quả kiểm tra hash và hash của mã fingerprint trong log. Không nhận fingerprint có tên tệp trùng hoặc SHA-256 sai định dạng.
- **Bảo vệ kết quả:** script không ghi đè khi thư mục đầu ra đã có tệp audit; mỗi lượt dùng thư mục mới. Khi script dừng, cần xem mã thoát và log, không dùng đầu ra dở dang.

## Kiểm tra bằng mẫu nhỏ

Chạy qua `docker compose run --rm lsa` với CSV giả lập chứa trường có dấu phẩy, dấu nháy và xuống dòng, cùng fingerprint của tệp mẫu:

| Kiểm tra | Kết quả |
|---|---|
| Hash khớp; CSV nhiều dòng được đọc theo bản ghi | PASS; một bản ghi ở lượt cuối |
| Chạy lại vào thư mục có kết quả | Bị chặn, không ghi đè |
| Đổi nội dung nhưng giữ nguyên kích thước | Bị chặn vì SHA-256 không khớp; không xuất báo cáo đạt |
| Ghi hash mã fingerprint vào validation | PASS |

Trong lượt kiểm tra đầu tiên, lỗi trùng tên biến khiến audit mẫu dừng `UnboundLocalError`. Đã sửa tên tham chiếu module và chạy lại các kiểm tra trên thành công. Mẫu kiểm tra nằm trong thư mục tạm của container, không chứa dữ liệu GIANT.

Chưa chạy lại audit toàn bộ 14 tệp bằng phiên bản script mới; kết quả audit cũ và các giới hạn của nó được giữ nguyên. Thay đổi không hoàn thành D-09, D-11, D-13 hay đóng G1. Khi chạy toàn bộ, mỗi CSV được đọc một lượt để tính hash và thêm một lượt để audit; cần tính thêm thời gian I/O.
