# Phụ lục giao thức qrels v1.1 — bỏ trường ghi chứng cứ từng nhãn

> **Phiên bản hiện hành:** v1.2 bổ sung nút dịch title tùy chọn, giữ title gốc làm căn cứ; xem [Phụ lục v1.2](Phu_luc_giao_thuc_qrels_v1.2.md).

- **Mã giao thức:** `QREL-ONE-HUMAN-AUDIT-v1.1`
- **Trạng thái:** Áp dụng theo yêu cầu chủ dự án ngày 2026-12-18, 12:54:59 UTC.
- **Quyết định:** AMEND phiên bản `QREL-ONE-HUMAN-AUDIT-v1.0` về biểu mẫu và cách ghi nhận căn cứ nhãn.
- **Phạm vi:** qrels G7; không thay đổi parser gold G2.

## Thay đổi so với v1.0

1. Bỏ ô nhập `label_note`/chứng cứ tự do khỏi giao diện và bỏ cột này khỏi schema qrels. Người chấm vẫn chỉ xem `blind_item_id`, `query_text`, `information_need`, `title_clean`.
2. Mỗi nhãn ban đầu không cần nhập giải thích bằng văn bản. Trường `evidence_source` được ghi cố định là `title_clean`; nội dung title cùng query và quy tắc `0/1/2/U` là căn cứ có thể kiểm tra.
3. `lsa-reviewer-2` audit read-only bằng cách đối chiếu nhãn đã lưu với query, information need, title và quy tắc. Reviewer ghi nhận xét/outcome trong review log; không đề xuất hoặc tạo nhãn relevance.
4. Mọi lần sửa `rel_final` vẫn bắt buộc nhập lý do; old/new, người thực hiện, thời điểm và lý do tiếp tục được ghi vào change log append-only. Không bỏ trường lý do cho thay đổi nhãn.

## Ảnh hưởng và giới hạn

- Người gán nhãn duy nhất vẫn là `Trangsiban27`; `rel_rater2` luôn trống; không tính/tuyên bố inter-annotator agreement.
- Không có phần giải thích riêng cho từng nhãn ban đầu, nên không thể truy lại lập luận chủ quan của người chấm. Audit chỉ đánh giá việc áp dụng rubric dựa trên những trường được phép xem; mức giải thích/hậu kiểm từng dòng giảm so với v1.0.
- Báo cáo phải công khai giới hạn không lưu rationale từng nhãn. Các lượt sửa `rel_final` vẫn có lý do đầy đủ trong change log.
- Giữ nguyên RQ2, H1, metrics, ngưỡng kết luận, quy tắc chọn k trên development, test lock, pool, nguồn title-only và mọi yêu cầu còn lại của v1.0.

Phiên bản v1.1 thay v1.0 về riêng giao diện và schema ghi nhận nhãn. Các vai trò, định nghĩa relevance, quy tắc mù, pool, ngân sách, test lock và giới hạn một người chấm của v1.0 tiếp tục có hiệu lực nếu phụ lục này không sửa chúng.
