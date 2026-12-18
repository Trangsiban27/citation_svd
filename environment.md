# Môi trường thực nghiệm

Ngày ghi nhận: 2026-12-18. Các số đo là trạng thái máy tại thời điểm kiểm tra, không phải benchmark.

| Hạng mục | Quan sát | Trạng thái |
|---|---|---|
| Hệ điều hành/kiến trúc | macOS, Darwin 25.6.0, arm64 | Đã đọc từ `uname -a` |
| CPU logic | Không đo được: `sysctl` bị từ chối trong môi trường hiện tại | Cần đo lại trong môi trường chạy thực nghiệm |
| RAM | Không đo được: `sysctl` bị từ chối trong môi trường hiện tại | Cần đo lại trước pilot |
| Ổ đĩa tại workspace | 460 GiB tổng, 407 GiB đã dùng, khoảng 20 GiB còn trống; 96% dung lượng đã dùng | Đã đọc bằng `df -h .`; không tải thêm corpus lớn vào máy |
| Python hệ thống | Python 3.14.5 | Đã đo; chưa chọn làm môi trường dự án |
| NumPy | Chưa cài trong Python hệ thống đang kiểm tra | Đã xác minh bằng metadata package |
| SciPy | Chưa xác minh độc lập; lệnh truy vấn dừng ở NumPy thiếu | Chưa đo |
| scikit-learn | Chưa xác minh độc lập; lệnh truy vấn dừng ở NumPy thiếu | Chưa đo |
| dtype | Chưa khóa. Xem xét `float32` cho sparse/dense pipeline sau khi kiểm chứng toy và tương thích thư viện | Chưa quyết định |
| Solver/seed | Chưa khóa ở G0; phải ghi tường minh theo từng cấu hình/run | Chưa quyết định |
| Nền tảng train | Google Colab theo chỉ định của chủ dự án | Pilot kết nối được; thông số runtime pilot bên dưới, chưa xác nhận phù hợp corpus lớn |

Lệnh đã chạy: `uname -a`, `sysctl -n hw.ncpu`, `sysctl -n hw.memsize`, `df -h .`, `python3 --version` và truy vấn phiên bản package bằng `importlib.metadata`. Hai lệnh `sysctl` trả `Operation not permitted`; truy vấn package báo không có metadata cho NumPy.

**Rủi ro tài nguyên:** 20 GiB trống thấp hơn kích thước 28,10 GB của tập khảo sát 14 CSV nêu trong đề cương v6 và không đủ cho bản GIANT đầy đủ được mô tả tới hàng trăm GB. Không sao chép/tải dữ liệu vào workspace này. Chốt thiết bị/ổ đĩa và chỉ xử lý phân vùng được giao bằng streaming sau khi G0-01 hoàn tất.

### Runtime Colab của pilot

Ngày 2026-12-18, notebook pilot kết nối với backend Google Compute Engine Linux x86_64. Runtime báo Python 3.13.18, NumPy 2.4.6, SciPy 1.16.3, scikit-learn 1.6.1, RAM tổng khoảng 12.67 GB và ổ đĩa tổng khoảng 225.83 GB. Sau khi chạy pilot, giao diện báo khoảng 1.38 GB RAM và 0.09 GB ổ đĩa đang dùng. Đây là số đo của phiên mẫu, không phải cam kết tài nguyên hoặc benchmark cho corpus lớn; loại GPU không được yêu cầu/đo.

Pilot nhỏ đã chạy trên Colab; xem [`docs/evidence/G1-pilot-sample.md`](docs/evidence/G1-pilot-sample.md). Trước khi chạy corpus lớn phải đo lại runtime, thiết kế streaming/chunking, ước lượng kích thước trung gian và xác nhận phân vùng được giao. Mẫu nhỏ chỉ xác nhận đường đi kỹ thuật, không được dùng để tuyên bố kết quả nghiên cứu.
