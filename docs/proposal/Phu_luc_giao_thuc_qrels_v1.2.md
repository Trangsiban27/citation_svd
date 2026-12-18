# Phụ lục giao thức qrels v1.2 — bản dịch title tùy chọn

- **Mã giao thức:** `QREL-ONE-HUMAN-AUDIT-v1.2`
- **Trạng thái:** Áp dụng theo yêu cầu chủ dự án ngày 2026-12-18.
- **Phạm vi:** G7; bổ sung hỗ trợ đọc title vào giao thức v1.1.
- **Dịch vụ:** MyMemory; API/điều khoản/giới hạn được đối chiếu ngày 2026-12-18: [API](https://mymemory.translated.net/doc/spec.php), [giới hạn](https://mymemory.translated.net/doc/usagelimits.php), [điều khoản](https://mymemory.translated.net/terms-and-conditions).

## Quy tắc dùng bản dịch

1. Giữ nguyên title tiếng Anh là **nguồn chứng cứ chính thức**. Thêm nút dịch tùy chọn từng title sang tiếng Việt; không tự động dịch cả pool.
2. Chỉ khi chủ dự án bấm nút, gửi đúng title đang xem tới MyMemory, cặp ngôn ngữ `en|vi`. Không gửi query, information need, DOI, blind ID, thứ hạng, điểm, run/model hoặc nhãn.
3. Bản dịch chỉ giúp đọc, không phải chứng cứ độc lập và không được dùng để mở rộng nội dung title. Nếu bản dịch khác/khó hiểu, bỏ qua và dựa vào title gốc; nếu title gốc không đủ căn cứ thì chọn `U`.
4. Bản dịch lưu trong local storage của trình duyệt theo `blind_item_id`, không ghi vào qrels, review log hoặc change log, và không đưa vào Git.
5. MyMemory cho biết họ lưu mọi segment được gửi trong thời gian dài và có thể chia sẻ dữ liệu với đối tác dịch máy theo [điều khoản](https://mymemory.translated.net/terms-and-conditions). API hiện nêu mức ẩn danh 5.000 ký tự/ngày và giới hạn 500 byte cho trường `q` ([hạn mức](https://mymemory.translated.net/doc/usagelimits.php), [thông số API](https://mymemory.translated.net/doc/spec.php)). Giao diện cảnh báo việc lưu/chia sẻ, hạn mức này và chỉ gửi khi người dùng chủ động bấm nút.

## Những phần còn hiệu lực

Tất cả điều khoản của `QREL-ONE-HUMAN-AUDIT-v1.1` tiếp tục áp dụng: `Trangsiban27` là người gán nhãn duy nhất; `rel_rater2` trống; không tính agreement; không có ô rationale cho nhãn ban đầu; audit agent read-only; lý do mọi lần đổi `rel_final` vẫn bắt buộc; RQ2/H1/metrics/ngưỡng/test lock không đổi.

Thêm bản dịch không chứng minh độ chính xác của nhãn. Bản dịch máy có thể làm sai thuật ngữ chuyên ngành; báo cáo công khai giới hạn này và nêu title gốc là trường dùng để đánh giá.
