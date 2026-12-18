# Hồ sơ đề xuất đã quyết định — điều chỉnh giao thức qrels G7

> Đề xuất B trong hồ sơ này đã được chủ dự án duyệt ngày 2026-12-18 và được ban hành chính thức tại [Phụ lục giao thức qrels v1.0](../proposal/Phu_luc_giao_thuc_qrels_v1.0.md). Tài liệu này được giữ lại làm hồ sơ lịch sử; nội dung phụ lục là quy tắc đang áp dụng.

- **Mã phiên bản được duyệt:** `QREL-ONE-HUMAN-AUDIT-v1.0`
- **Trạng thái hồ sơ:** Phương án B đã được duyệt và AMEND; chưa gán nhãn.
- **Đề cương tham chiếu:** v6, §6.2.2–§6.2.3 và ngân sách gán nhãn §6.5.
- **Ranh giới:** Đề xuất này chỉ áp dụng cho qrels G7. Không thay đổi giao thức parser gold G2.

## Vấn đề cần quyết định

Đề cương v6 yêu cầu hai người chấm relevance độc lập, ẩn nguồn, sau đó phân xử bất đồng. Phân công hiện hành là chủ dự án tạo nhãn và `lsa-reviewer-2` chỉ kiểm toán nhãn đã có. Hai vai trò này **không tương đương**: agent không tạo nhãn thứ hai, không tạo `rel_rater2`, và không thể dùng nhận xét kiểm toán để tính agreement giữa hai rater.

## Phương án A — giữ nguyên v6

Chỉ chọn phương án này nếu có thể bố trí người chấm relevance thứ hai:

1. Hai người thật chấm độc lập cùng pool, cùng hướng dẫn và cùng trường chứng cứ; không xem nhãn của nhau.
2. Lưu riêng `rel_rater1` và `rel_rater2`; phân xử bất đồng để xác định `rel_final` và `adjudication_reason`.
3. `lsa-reviewer-2` chỉ review quy trình/bằng chứng; không thay thế một trong hai rater.

Phương án A đáp ứng cấu trúc v6; cần lập lịch và dự toán hai lượt chấm sau khi có pool.

## Phương án B — đề xuất một người chấm và một lượt kiểm toán read-only

Đây là phương án được đề xuất để chủ dự án cân nhắc theo phân công hiện hành. Nếu được duyệt, giao thức sẽ được đổi thành `QREL-ONE-HUMAN-AUDIT-v1.0`; đây là **một người chấm cộng kiểm toán nhất quán**, không phải hai người chấm độc lập.

1. Chủ dự án tạo `rel_rater1` trên bản chấm mù, chỉ dựa vào `query_text`, `information_need` và `title_clean`.
2. Sau khi nhãn được lưu, `lsa-reviewer-2` đọc nhãn và chứng cứ đã dùng, kiểm tra việc áp dụng quy tắc; agent không chấm lại, không sửa CSV, không đưa ra nhãn relevance thứ hai.
3. Agent gửi nhận xét read-only theo một trong các trạng thái: `no_issue`, `owner_review_needed`, `insufficient_evidence`. Đây là trạng thái kiểm toán, không phải điểm relevance.
4. Chủ dự án quyết định `rel_final`. Nếu đổi nhãn, ghi old/new value, lý do, nguồn chứng cứ, người sửa, thời điểm và mã sự kiện vào log append-only; giữ nguyên bản qrels cũ để audit.
5. Với phương án B, `rel_rater2` luôn để trống; không dùng `review_comment` hay `review_status` để điền nhãn. `adjudication_reason` chỉ dùng nếu thực sự có phân xử giữa các nhãn độc lập; phản hồi kiểm toán lưu riêng ở review log.
6. Mặc định đề xuất kiểm toán toàn bộ qrels sau khi có pool. Nếu số lượng khiến việc kiểm toán toàn bộ không khả thi, phải xin duyệt một thiết kế lấy mẫu trước khi giảm phạm vi; không gọi lấy mẫu là kiểm toán đầy đủ.

### Tác động và giới hạn nếu duyệt phương án B

- Không tính/tuyên bố inter-annotator agreement; nhãn không có độ tin cậy từ hai rater độc lập.
- Metrics vẫn tính được trên nhãn của một người, nhưng kết luận chỉ phản ánh mức truy xuất so với judgments của người đó. Phải nêu giới hạn này trong phương pháp, phần hạn chế và kết luận.
- Giữ nguyên RQ2, H1, query set sau khi được duyệt, metric, ngưỡng, quy tắc `U`, lựa chọn `k` trên development và khóa test. Không thay giả thuyết để bù cho thiết kế nhãn.
- Dự toán hai lượt nhãn theo v6 không còn áp dụng; lập dự toán mới sau khi biết kích thước pool development/test. Không dùng kết quả test để sửa query, nhãn, ngưỡng hoặc giao thức.

## Hồ sơ chịu ảnh hưởng khi phương án B được duyệt

Chỉ cập nhật sau khi chủ dự án đồng ý; hiện chưa sửa các tài liệu tham chiếu v6:

| Hồ sơ | Điều chỉnh cần ghi nếu được duyệt |
|---|---|
| Đề cương v6 §6.2.2 | Thay hai đánh giá độc lập và phân xử bằng một người tạo nhãn cùng kiểm toán read-only; nêu rõ khác biệt và giới hạn. |
| Đề cương v6 §6.2.3 | Giữ `rel_rater1/rel_rater2/rel_final`; `rel_rater2` để trống ở chế độ một người; bổ sung review log và change log. |
| Đề cương v6 §6.5 | Tính lại ngân sách theo một lượt gán nhãn cộng khối lượng kiểm toán dự kiến; hiện chưa có pool để tính số. |
| Đề cương v6 §6.4 | Giữ nguyên H1 và ngưỡng; ghi rõ kết quả chỉ được so với judgments của một người, không có kiểm định độ đồng thuận độc lập. |
| Checklist G7/G9 | EV-08/EV-09 và TE-04 phải ghi ngoại lệ rõ; không đánh dấu hoàn thành theo nghĩa hai rater độc lập. |
| Hướng dẫn, qrels và báo cáo | Gắn `qrels_protocol_version`; lưu riêng nhãn người tạo, ý kiến kiểm toán và mọi lần đổi `rel_final`. |

Nếu chấp nhận phương án B, quyết định rà soát sẽ đổi từ `BLOCK` sang `AMEND`; cần tạo phiên bản đề cương mới và cập nhật changelog trước khi bắt đầu gán nhãn. Nếu chọn A, không sửa giao thức v6; cần xác nhận người chấm thứ hai trước khi tạo pool dùng để chấm.

## Kết quả quyết định

Chủ dự án đã chọn và duyệt **B**: `Trangsiban27` là người tạo nhãn duy nhất; `lsa-reviewer-2` chỉ audit read-only nhãn đã lưu; `rel_rater2` luôn để trống; không tính/tuyên bố agreement. Giao thức chính thức, phạm vi điều chỉnh và các giới hạn được ghi trong phụ lục v1.0. Quyết định rà soát giao thức là `AMEND`; gate G7 vẫn mở cho tới khi có pool và bằng chứng nghiệm thu.
