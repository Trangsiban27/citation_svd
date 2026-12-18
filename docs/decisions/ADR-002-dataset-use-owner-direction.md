# ADR-002 — Dùng dữ liệu GIANT theo chỉ đạo của chủ dự án

- **Trạng thái:** Chủ dự án chỉ đạo ngày 2026-12-18.
- **Phạm vi:** Dùng `current_14` cho nghiên cứu nội bộ và xử lý trên Colab theo yêu cầu dự án.

## Bối cảnh

Chủ dự án xác nhận GIANT là dữ liệu công khai, giảng viên cho phép dùng, và yêu cầu không trì hoãn để kiểm tra riêng điều khoản sử dụng. Điều khoản riêng ở record/tệp Harvard Dataverse chưa được kiểm chứng độc lập trong phiên làm việc.

## Quyết định

Tiếp tục xử lý dữ liệu được giao cho nghiên cứu và Colab theo chỉ đạo của chủ dự án. Ghi rõ đây là xác nhận của chủ dự án, không phải kết quả kiểm tra license. Không đưa raw GIANT hoặc dữ liệu dẫn xuất chứa bản ghi vào GitHub; chỉ lưu mã, thống kê tổng hợp và metadata cần thiết.

## Hệ quả và giới hạn

- G0-07 chưa được xác minh theo checklist; hồ sơ phải nói rõ điều khoản cụ thể chưa kiểm tra.
- Không tuyên bố đã xác định chính xác license hoặc quyền tái phân phối.
- Nếu yêu cầu nộp hoặc chia sẻ dữ liệu/bản ghi ra ngoài môi trường nghiên cứu, phải xem lại điều khoản áp dụng trước bước đó.
