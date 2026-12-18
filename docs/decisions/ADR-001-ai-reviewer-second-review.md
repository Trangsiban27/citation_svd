# ADR-001 — Dùng agent làm phản biện thứ hai thay annotator con người

- **Trạng thái:** Được chủ dự án xác nhận ngày 2026-12-18; là sai khác có chủ đích với giao thức v6, không sửa đè bản v6.
- **Phạm vi:** parser gold và đánh giá qrels (G2/G7).

## Bối cảnh

Đề cương v6 yêu cầu hai người gán nhãn độc lập cho parser gold và đánh giá. Chủ dự án yêu cầu bỏ qua người chấm con người thứ hai và dùng `lsa-reviewer-2` làm phản biện độc lập lần hai.

## Quyết định

Chủ dự án sẽ tạo nhãn ban đầu cho parser gold và qrels. `lsa-reviewer-2` sẽ chỉ review các nhãn đã được tạo, không tự gán nhãn hoặc đưa ra một bộ nhãn thứ hai. Không tìm hoặc chỉ định annotator con người thứ hai. Giao thức v6 vẫn được giữ nguyên làm tài liệu tham chiếu; quyết định này không được mô tả là đáp ứng yêu cầu hai annotator con người.

## Hệ quả và giới hạn

- Không tính hoặc tuyên bố inter-annotator agreement giữa hai người.
- Báo cáo phải công khai sai khác này và giới hạn độ tin cậy của nhãn.
- Theo xác nhận của chủ dự án ngày 2026-12-18, `lsa-reviewer-2` chỉ review bộ nhãn đã được người khác tạo; không tự tạo nhãn hoặc bộ phán đoán AI riêng.
- Chủ dự án là người chịu trách nhiệm tạo nhãn ban đầu. Chỉ bắt đầu tạo gold/qrels sau khi chuẩn bị mẫu và biểu mẫu nhãn theo chế độ blind; `lsa-reviewer-2` review sau khi bộ nhãn được lưu.
- Không dùng nhãn này làm căn cứ tuyên bố đã hoàn thành P-07/P-08 hoặc EV-08/EV-09 theo đúng v6.

## Làm rõ trước khi triển khai qrels G7

Ngày 2026-12-18, chủ dự án yêu cầu phải duyệt giao thức G7 trước khi bắt đầu gán nhãn. Phân công một người tạo nhãn và `lsa-reviewer-2` review-only là lựa chọn nhân sự, **không tự động thay đổi** yêu cầu hai người chấm độc lập của v6. Với qrels G7, giữ v6 làm giao thức hiện hành cho tới khi chủ dự án chọn một người thật thứ hai theo phương án A hoặc duyệt đề xuất `QREL-ONE-HUMAN-AUDIT-v1.0-proposed` và ghi quyết định `AMEND`. Chưa có nhãn qrels nào được tạo. Làm rõ này chỉ cập nhật trạng thái triển khai qrels; không đổi phân công đã ghi cho parser gold G2.

## Quyết định AMEND chính thức cho qrels G7

Ngày 2026-12-18, chủ dự án duyệt phương án B và ban hành `QREL-ONE-HUMAN-AUDIT-v1.0` tại [`docs/proposal/Phu_luc_giao_thuc_qrels_v1.0.md`](../proposal/Phu_luc_giao_thuc_qrels_v1.0.md). Với qrels G7, `Trangsiban27` là người gán nhãn duy nhất; `lsa-reviewer-2` chỉ audit read-only sau khi nhãn được lưu; `rel_rater2` luôn trống; không tính/tuyên bố agreement; review log tách riêng; mọi sửa `rel_final` có change log append-only. Đây là AMEND có chủ ý với v6 §§6.2.2, 6.2.3 và ngân sách qrels §6.5. RQ2, H1, metrics, ngưỡng kết luận và khóa test giữ nguyên. G7 vẫn mở cho đến khi có pool, giao diện/mapping, nhãn do chủ dự án tạo, audit và bằng chứng nghiệm thu. Quyết định AMEND chỉ áp dụng cho qrels G7; không thay quy trình parser gold G2 đã nêu ở trên.

### Cập nhật biểu mẫu v1.1

Ngày 2026-12-18, theo yêu cầu chủ dự án, ban hành `QREL-ONE-HUMAN-AUDIT-v1.1` tại [`docs/proposal/Phu_luc_giao_thuc_qrels_v1.1.md`](../proposal/Phu_luc_giao_thuc_qrels_v1.1.md): bỏ trường rationale/chứng cứ tự do cho nhãn ban đầu và bỏ `label_note` khỏi schema. `evidence_source` cố định là `title_clean`; mọi lần sửa `rel_final` vẫn phải ghi old/new/reason/person/time. Báo cáo nêu giới hạn không lưu lời giải thích từng nhãn. Vai trò, không agreement, metrics, RQ2/H1 và khóa test không đổi.

### Hỗ trợ dịch title v1.2

Ngày 2026-12-18, theo lựa chọn của chủ dự án, giao diện bổ sung dịch title sang tiếng Việt qua MyMemory. Chỉ title đang hiển thị được gửi khi chủ dự án bấm nút; dịch vụ có thể lưu nội dung theo điều khoản riêng. Bản dịch chỉ hỗ trợ đọc, không phải nguồn chứng cứ, không được ghi vào qrels và không thay title gốc. Không thay vai trò, nhãn, metrics, RQ2/H1 hay quy tắc khóa test; G7 vẫn mở. Chi tiết tại [phụ lục giao thức v1.2](../proposal/Phu_luc_giao_thuc_qrels_v1.2.md) và [hướng dẫn vận hành](../evidence/G7-huong-dan-qrels-v1.2.md).
