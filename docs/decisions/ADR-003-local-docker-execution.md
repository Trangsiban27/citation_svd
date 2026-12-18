# ADR-003 — Chạy dự án cục bộ bằng Docker

- **Trạng thái:** Được chủ dự án chọn ngày 2026-12-18.
- **Phạm vi:** Môi trường chạy và quản lý thư viện cho audit, xử lý dữ liệu, huấn luyện và đánh giá LSA.

## Bối cảnh

Chủ dự án đổi nền tảng thực thi từ Google Colab sang máy local và yêu cầu quản lý môi trường bằng Docker. Repo nằm cạnh thư mục `1 Billion Citation Dataset/`. Máy Docker hiện báo kiến trúc arm64, 8 CPU và khoảng 7,75 GiB RAM; ổ đĩa host còn khoảng 17 GiB sau khi dựng image, ít hơn tổng kích thước các CSV.

## Quyết định

- Dùng Docker Compose với Python 3.13.18 và các phiên bản NumPy, SciPy, scikit-learn được pin trong `requirements.txt`.
- Mount repo vào `/workspace` chỉ đọc và mount `../1 Billion Citation Dataset/` vào `/data/giant` chỉ đọc. Image không chứa mã nguồn hoặc dữ liệu GIANT.
- Ghi tệp audit, mẫu cấp bản ghi, mô hình và kết quả vào `/data/processed`, tương ứng `data_processed/` trên host; thư mục này bị Git bỏ qua.
- Không tự đồng bộ Drive, không chép dữ liệu nguồn vào container và không tuyên bố pilot Colab lịch sử là kết quả chạy local.

## Hệ quả và giới hạn

- Docker Desktop phải đang chạy; repo và thư mục dữ liệu cần giữ đúng vị trí tương đối nêu trong README.
- Dữ liệu nguồn đọc qua bind mount, nhưng đầu ra vẫn dùng ổ đĩa host. Cần theo dõi dung lượng vì hiện còn khoảng 17 GiB.
- Cấu hình Docker và xác minh thư viện không đồng nghĩa đã chứng minh đủ tài nguyên để huấn luyện toàn corpus. Chưa chạy huấn luyện toàn corpus; cần chốt dtype/solver/seed, ước lượng index, hoàn thành parser gold và gate liên quan trước.
- Pilot Colab trước đây được giữ làm lịch sử bằng chứng; các lần chạy mới phải ghi runtime Docker, commit mã, hash corpus/cấu hình và thời điểm UTC.
