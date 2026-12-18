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
