# DEC-002 — Dùng thẻ `<title>` sẵn có trong GIANT

- **Ngày:** 2026-12-18
- **Phạm vi:** G2–G4, corpus và chỉ mục TF-IDF trên phạm vi 14 CSV hiện có (`current_14`).
- **Quyết định của chủ dự án:** Bỏ qua việc gán nhãn/kiểm định thủ công từng mẫu và tiếp tục các bước sau bằng thẻ `<title>` có sẵn trong `citationStringAnnotated`.

## Căn cứ và cách áp dụng

GIANT lưu trường tiêu đề dưới dạng phần tử `<title>` trong chuỗi trích dẫn đã gắn thẻ. Pipeline sẽ lấy nội dung phần tử này, ưu tiên XML hợp lệ và chỉ phục hồi cặp `<title>...</title>` khi XML lỗi. Mỗi DOI có tối đa một dòng đại diện; ưu tiên title ở `citationStyle=0`, sau đó chọn fallback theo style, tên tệp và số bản ghi cố định.

Các thẻ `<title>` là dữ liệu cấu trúc có sẵn của GIANT, không phải nhãn mức độ liên quan cho truy vấn. Dùng chúng để tạo corpus không chứng minh parser lấy đúng title ở mọi bản ghi. Không tạo nhãn gold mới; `lsa-reviewer-2` chỉ được review nhãn đã có theo phạm vi trước đó.

## Giới hạn và trạng thái cổng

- Độ chính xác trích title, EM, token F1, coverage và false acceptance **chưa được đo độc lập**.
- G2 không được xem là đã đạt điều kiện gold/holdout của đề cương v6.
- Theo yêu cầu của chủ dự án, có thể tiếp tục dựng corpus và TF-IDF cho phạm vi hiện tại; các đầu ra này được ghi là **tạm thời/chưa xác nhận chất lượng parser**, không dùng để khẳng định G2 đạt hay làm kết quả đánh giá cuối.
- Chỉ mục chỉ đại diện cho 14 tệp hiện có. Khi thêm dữ liệu, tạo scope và corpus version mới, không nối ngầm vào kết quả này.

## Bằng chứng

Kết quả thực tế và số liệu sau khi chạy được ghi tại `docs/evidence/G3-corpus-tfidf-current-14.md`. Đầu ra bản ghi và ma trận được giữ trong `data_processed/`, không đưa lên Git.
