# G7 — Hướng dẫn qrels `QREL-ONE-HUMAN-AUDIT-v1.2`

- **Trạng thái:** Hướng dẫn hiện hành.
- **Phụ lục:** [QREL-ONE-HUMAN-AUDIT-v1.2](../proposal/Phu_luc_giao_thuc_qrels_v1.2.md). Các điều khoản còn lại theo [v1.1](G7-huong-dan-qrels-v1.1.md).
- **Đối chiếu dịch vụ:** Tài liệu API, giới hạn và điều khoản của MyMemory đã được kiểm tra ngày 2026-12-18; liên kết nằm trong phụ lục v1.2.

## Bản dịch title tùy chọn

Giao diện hiển thị title gốc và nút **Dịch title sang tiếng Việt**. Dịch từng title chỉ khi bấm nút; không dịch toàn pool tự động. Nút gửi title đang xem tới MyMemory. Theo [điều khoản dịch vụ](https://mymemory.translated.net/terms-and-conditions), MyMemory lưu các segment được gửi dài hạn và có thể chia sẻ dữ liệu với đối tác dịch máy. Hạn mức ẩn danh hiện tại là 5.000 ký tự/ngày; API giới hạn `q` tối đa 500 byte ([hạn mức](https://mymemory.translated.net/doc/usagelimits.php), [thông số API](https://mymemory.translated.net/doc/spec.php)). Giao diện không gửi query, nhu cầu thông tin, DOI, blind ID, model hay nhãn.

Bản dịch hiển thị dưới title gốc và chỉ để hỗ trợ đọc. **Chỉ title tiếng Anh gốc là căn cứ đánh giá.** Nếu dịch sai thuật ngữ hoặc không khớp title, bỏ qua bản dịch; nếu title gốc chưa đủ bằng chứng thì chọn `U`. Bản dịch lưu trong local storage trình duyệt theo mã mù; không ghi vào qrels hoặc Git.

## Gán nhãn và sửa nhãn

- Chọn `0/1/2/U` theo query, nhu cầu thông tin và title gốc. Không có ô nhập rationale cho nhãn ban đầu.
- Chủ dự án là người gán nhãn duy nhất; `rel_rater2` luôn trống. Không tính agreement.
- Sau khi lưu, `lsa-reviewer-2` audit read-only. Mọi sửa `rel_final` cần lý do, có old/new, người và thời gian trong change log append-only.
- Không dùng title translation để tự thêm chứng cứ, tạo nhãn hoặc suy luận nội dung vượt quá title gốc.

Giao diện local: `docker compose up -d gan_qrels`, `http://127.0.0.1:8766`; dừng bằng `docker compose stop gan_qrels`. Qrels schema v1.2 giữ `evidence_source=title_clean`, không có `label_note`.
