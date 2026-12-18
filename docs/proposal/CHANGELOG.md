# Lịch sử phiên bản đề cương và giao thức

## 2026-12-18 — Phụ lục giao thức qrels v1.0 (AMEND)

- Ban hành `QREL-ONE-HUMAN-AUDIT-v1.0` theo phê duyệt phương án B của chủ dự án.
- Điều chỉnh các mục v6 §6.2.2 (pool, chấm mù, một người gán nhãn và kiểm toán read-only), §6.2.3 (schema/audit trail) và §6.5 (ngân sách qrels một người); xem [phụ lục chính thức](Phu_luc_giao_thuc_qrels_v1.0.md).
- Giữ nguyên RQ2, H1, metrics, ngưỡng kết luận, quy tắc chọn k trên development và khóa test. Không thay giao thức parser gold G2.
- Giữ nguyên file đề cương v6 để bảo toàn nguồn; phụ lục là văn bản sửa đổi có hiệu lực trong phạm vi trên.
- Trạng thái G7: giao thức được AMEND và query set được chủ dự án duyệt. Pool và giao diện chấm mù đã được chuẩn bị; G7 **chưa đóng** vì còn owner annotation, audit và nghiệm thu.
- Pool development hiện có 393 cặp query–DOI duy nhất; ngân sách thực tế theo số cặp và các kịch bản thời gian được ghi tại [bằng chứng pool](../evidence/G7-dev-pool-current-14-q40-v1.md). Chưa có nhãn nào được tạo.

## 2026-12-18 — Giao thức qrels v1.1 (AMEND biểu mẫu)

- Theo yêu cầu chủ dự án, bỏ ô nhập chứng cứ/lý do tự do cho từng nhãn ban đầu; cập nhật giao thức thành `QREL-ONE-HUMAN-AUDIT-v1.1`, schema qrels và giao diện local.
- `evidence_source` ghi cố định `title_clean`; không còn cột `label_note`. Lý do, old/new, thời điểm và người thực hiện cho mọi lần sửa `rel_final` vẫn bắt buộc trong change log append-only.
- Giữ nguyên vai trò một người gán nhãn, audit read-only, `rel_rater2` trống, không agreement, RQ2/H1/metrics/ngưỡng/test lock. Nêu rõ hạn chế không lưu rationale từng nhãn ban đầu.
- Xem [phụ lục v1.1](Phu_luc_giao_thuc_qrels_v1.1.md) và [hướng dẫn v1.1](../evidence/G7-huong-dan-qrels-v1.1.md). G7 vẫn mở, chưa có nhãn thật.

## 2026-12-18 — Giao thức qrels v1.2 (dịch title tùy chọn)

- Theo yêu cầu chủ dự án, thêm nút dịch từng title sang tiếng Việt bằng MyMemory; chỉ gửi title đang xem khi người dùng chủ động bấm.
- Giữ title tiếng Anh gốc là căn cứ duy nhất cho relevance. Bản dịch là trợ giúp đọc, không lưu vào qrels; nêu rõ MyMemory lưu segment dài hạn, có thể chia sẻ với đối tác dịch máy và giới hạn quota hiện hành.
- Không đổi role gán nhãn/audit, schema qrels, RQ2, H1, metrics, ngưỡng hoặc test lock. Công khai khả năng bản dịch sai thuật ngữ.
- Xem [phụ lục v1.2](Phu_luc_giao_thuc_qrels_v1.2.md) và [hướng dẫn v1.2](../evidence/G7-huong-dan-qrels-v1.2.md). G7 vẫn mở; hiện có 9 nhãn local được ghi theo v1.1, chưa audit. Task này không tạo/sửa nhãn.
