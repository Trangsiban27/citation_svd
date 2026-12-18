# G7 — Hướng dẫn qrels `QREL-ONE-HUMAN-AUDIT-v1.1`

> **Đã cập nhật:** dùng [hướng dẫn v1.2](G7-huong-dan-qrels-v1.2.md) cho nút dịch title tùy chọn; title gốc vẫn là căn cứ.

- **Trạng thái:** Phiên bản trước; xem [hướng dẫn v1.2](G7-huong-dan-qrels-v1.2.md) để biết về nút dịch title.
- **Người gán nhãn duy nhất:** `Trangsiban27`.
- **Kiểm toán:** `lsa-reviewer-2`, read-only sau khi judgments đã lưu.
- **Phụ lục:** [QREL-ONE-HUMAN-AUDIT-v1.1](../proposal/Phu_luc_giao_thuc_qrels_v1.1.md). Các quy tắc không bị sửa trong v1.1 tiếp tục theo [v1.0](G7-huong-dan-qrels-v1.0.md).

## Trường được xem và nhãn

Giao diện chỉ hiển thị `blind_item_id`, `query_text`, `information_need`, `title_clean`. Chỉ title sạch từ GIANT được dùng làm chứng cứ. Không dùng DOI, web/raw citation, tác giả, venue, năm, model/run, rank, score/cosine, coverage, OOV, vector hoặc trạng thái parser.

| Nhãn | Quy tắc |
|---|---|
| `2` | Title cung cấp bằng chứng trực tiếp cho nhu cầu thông tin chính. |
| `1` | Title phù hợp rõ với một phần/khía cạnh nhưng không đủ phạm vi; dùng đúng title để áp dụng quy tắc, không cần nhập ghi chú. |
| `0` | Title đủ cụ thể để cho thấy một chủ đề khác; không gán chỉ vì thiếu từ khóa. |
| `U` | Title không đủ thông tin để kết luận `0/1/2`; chọn `U` khi còn mơ hồ. |

Ví dụ ranh giới giả lập: nhu cầu đánh giá chất lượng nước bằng chỉ số hóa học và sinh học; “Neural networks for protein sequence classification” là `0` vì title mô tả chủ đề khác; “Environmental monitoring in lake systems” là `U` vì không xác nhận hoạt động đo chất lượng nước; “Lead levels in river water following industrial discharge” có thể là `1` nếu chỉ khớp một khía cạnh hóa học.

## Chấm mù và nhập nhãn

1. Xáo thứ tự, dùng `blind_item_id`; ẩn split/category nếu không cần.
2. Chọn `0`, `1`, `2` hoặc `U` dựa vào query, nhu cầu thông tin và title.
3. Giao diện không có ô nhập chứng cứ/lý do cho nhãn ban đầu. `evidence_source` được ghi theo cấu hình là `title_clean`; không cần nhập diễn giải từng dòng.
4. `rel_rater2` luôn trống. `rel_rater1` và `rel_final` nhận nhãn do chủ dự án chọn. Không tính agreement.
5. Nếu đổi nhãn `rel_final` đã lưu, giao diện yêu cầu lý do thay đổi; change log lưu old/new, người, thời điểm và lý do append-only.

## Audit và giới hạn

Sau khi đã lưu nhãn, `lsa-reviewer-2` xem query, nhu cầu, title và nhãn để audit việc áp dụng rubric. Nhận xét/outcome chỉ ghi ở review log riêng; agent không chấm lại hoặc sửa qrels. Không có giải thích tự do cho từng nhãn ban đầu, nên audit không truy lại được lập luận chủ quan của người gán nhãn. Kết quả vẫn chỉ phản ánh judgments của một người và báo cáo phải công khai giới hạn này.

## Giao diện local

Pool có 393 cặp development. Mở bằng `docker compose up -d gan_qrels`, vào `http://127.0.0.1:8766`, dừng bằng `docker compose stop gan_qrels`. Service chỉ mount file UI và thư mục annotation; không thể đọc `restricted_mapping`. Nhãn được lưu cục bộ trong `data_processed/g7_dev_pool_current_14_q40_v1/owner_annotation/owner_judgments.csv`; sửa nhãn ghi `owner_change_log_blinded.csv`.

Biểu mẫu chính thức:

- [`qrels_template_qrel_one_human_audit_v1.1.csv`](../../qrels/qrels_template_qrel_one_human_audit_v1.1.csv) — không có `label_note`.
- [`qrels_review_log_template_qrel_one_human_audit_v1.1.csv`](../../qrels/qrels_review_log_template_qrel_one_human_audit_v1.1.csv).
- [`qrels_change_log_template_qrel_one_human_audit_v1.1.csv`](../../qrels/qrels_change_log_template_qrel_one_human_audit_v1.1.csv) — vẫn bắt buộc lý do cho mọi lần sửa nhãn cuối.
