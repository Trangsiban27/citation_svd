# Môi trường thực nghiệm

Ngày ghi nhận: 2026-12-18. Các số đo là trạng thái máy tại thời điểm kiểm tra, không phải benchmark.

| Hạng mục | Quan sát | Trạng thái |
|---|---|---|
| Hệ điều hành/kiến trúc | macOS, Darwin 25.6.0, arm64 | Đã đọc từ `uname -a` |
| CPU logic Docker Engine | 8 CPU khả dụng | Đã đo bằng `docker info`; là hạn mức Engine, chưa phải benchmark pipeline |
| RAM Docker Engine | 8,321,798,144 byte (khoảng 7.75 GiB) | Đã đo bằng `docker info`; tài nguyên thực tế khi chạy còn phụ thuộc Docker Desktop |
| Ổ đĩa host | Khoảng 17 GiB trống sau khi dựng image | Đã đọc bằng `df -h`; dữ liệu nguồn mount ngoài container, nhưng đầu ra vẫn chiếm ổ đĩa host |
| Docker Engine | Docker Desktop 29.7.2, kiến trúc arm64 | `docker info` và image đã xác nhận |
| Python dự án | Python 3.13.18 trong image Docker | Đã xác nhận bằng `docker compose run --rm lsa ...` |
| NumPy | 2.4.6 | Đã xác nhận trong container |
| SciPy | 1.16.3 | Đã xác nhận trong container |
| scikit-learn | 1.6.1 | Đã xác nhận trong container |
| dtype | Dự kiến `float32` cho biểu diễn thưa/dense nếu tương thích; chưa khóa cho thí nghiệm | Cần kiểm tra ở toy TF-IDF/SVD và chốt theo cấu hình trước train |
| Solver/seed | Chưa khóa ở G0; phải ghi tường minh theo từng cấu hình/run | Chưa quyết định |
| Nền tảng train | Máy cục bộ qua Docker Compose | Được chủ dự án chọn ngày 2026-12-18; chưa xác nhận khả năng train toàn corpus |

Lệnh đã chạy: `uname -a`, `df -h .`, `python3 --version`, truy vấn package hệ thống, `docker info`, `docker compose build` và lệnh Python trong container để đọc phiên bản thư viện, đếm tệp được giao, xác nhận 14/14 tệp tồn tại và ghi/xóa một tệp kiểm tra trong `/data/processed`. Python hệ thống là 3.14.5 nhưng không dùng làm môi trường dự án. Docker Engine báo 8 CPU và 8,321,798,144 byte RAM.

**Rủi ro tài nguyên:** Khoảng 17 GiB trống thấp hơn tổng kích thước khoảng 28,10 GB của 14 CSV. Compose mount thư mục dữ liệu từ host vào container chỉ đọc nên không tạo bản sao thứ hai; dữ liệu dẫn xuất vẫn cần chỗ trống trên host. Phải theo dõi dung lượng đầu ra, không bật build cache/image cleanup tự động và chưa train toàn corpus cho tới khi ước lượng bộ nhớ/dung lượng index cho thấy khả thi.

### Pilot Colab lịch sử

Ngày 2026-12-18, notebook pilot kết nối với backend Google Compute Engine Linux x86_64. Runtime báo Python 3.13.18, NumPy 2.4.6, SciPy 1.16.3, scikit-learn 1.6.1, RAM tổng khoảng 12.67 GB và ổ đĩa tổng khoảng 225.83 GB. Sau khi chạy pilot, giao diện báo khoảng 1.38 GB RAM và 0.09 GB ổ đĩa đang dùng. Đây là số đo của phiên mẫu, không phải cam kết tài nguyên hoặc benchmark cho corpus lớn; loại GPU không được yêu cầu/đo.

Pilot nhỏ đã chạy trên Colab; xem [`docs/evidence/G1-pilot-sample.md`](docs/evidence/G1-pilot-sample.md). Đây là bằng chứng lịch sử và không xác nhận khả năng chạy corpus lớn trên Colab hoặc Docker local. Mẫu nhỏ chỉ xác nhận đường đi kỹ thuật, không được dùng để tuyên bố kết quả nghiên cứu.
