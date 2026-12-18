# Trang gán nhãn tập chỉnh chạy local

Ngày 2026-12-18, bổ sung giao diện để chủ dự án tự điền nhãn từng mẫu style 0. Trang không hiển thị kết quả parser hoặc nội dung holdout; ba lựa chọn tương ứng các giá trị nhãn đã hướng dẫn trong `G2-huong-dan-nhan-style0.md`. Dữ liệu chỉ ghi vào `data_processed/parser_gold_style0_v1/nhan_tap_chinh.csv` khi người dùng bấm lưu.

Trang chạy bằng Docker Compose với cổng `127.0.0.1:8765`, không mở cổng ra mạng ngoài. Trước khi ghi, chương trình đối chiếu phiên bản tệp, từ chối nếu tệp đã bị sửa từ lúc tải mẫu; ghi tệp tạm rồi thay thế tệp CSV sau khi ghi hoàn tất. Người dùng nên đóng các ứng dụng khác đang sửa CSV hoặc tải lại trang sau khi lưu từ nơi khác.

Đã kiểm tra trong Docker bằng tệp CSV giả lập: hiển thị từng mẫu, lưu dữ liệu tiếng Việt do người dùng nhập, giữ nhãn có sẵn, từ chối ghi khi phiên bản tệp cũ và từ chối yêu cầu từ origin khác đều PASS. Kiểm tra GET từ máy tới `http://127.0.0.1:8765/` trả HTTP 200; API trả 75 mẫu và 0 nhãn đã điền lúc kiểm tra. Không ghi nhãn vào dữ liệu thật trong các kiểm tra.

Đây là công cụ hỗ trợ gán nhãn, không phải nhãn gold hoặc kết quả đánh giá parser. Tập style dự phòng, gold đã gán nhãn, review và các điều kiện G1/G2 vẫn còn thiếu; chưa đánh dấu thêm mục checklist nào hoàn thành.
