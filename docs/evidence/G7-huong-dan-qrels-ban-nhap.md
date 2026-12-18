# G7 — Hướng dẫn gán nhãn qrels (bản nháp)

- **Trạng thái:** bản dự thảo, chờ chủ dự án duyệt; chưa có mẫu pool để gán nhãn.
- **Căn cứ:** đề cương v6, §6.2.2–§6.2.3; quyết định phân công tại `responsibilities.md` và ADR-001.
- **Phạm vi:** quy tắc nhãn, nguồn chứng cứ, thiết kế chấm mù và mẫu CSV trống. Ví dụ bên dưới là tình huống giả lập, không trích từ GIANT và không phải qrels.

## Đơn vị cần đánh giá

Gán nhãn mức độ liên quan giữa **một query đã duyệt** và **một DOI trong pool đã tạo theo đúng split**. Mục tiêu nhãn là nhu cầu thông tin, không phải mức khớp từ với query. Không đánh giá model, cách truy xuất, chất lượng trích parser hay tính đúng của trích dẫn.

| Nhãn | Quy tắc |
|---|---|
| `2` | Chứng cứ được phép cho thấy title đáp ứng trực tiếp nhu cầu thông tin chính. |
| `1` | Title thể hiện một phần nhu cầu hoặc một khía cạnh hẹp có ích, nhưng không đáp ứng đầy đủ nhu cầu. Ghi phần nào được đáp ứng. |
| `0` | Title nêu rõ chủ đề khác và có đủ thông tin để bác bỏ liên quan tới nhu cầu. Không dùng `0` chỉ vì thiếu từ khóa hoặc title quá ngắn/mơ hồ. |
| `U` | Chứng cứ hiện có không đủ để phân biệt `0`, `1`, `2`; giữ nguyên `U`, ghi rõ còn thiếu thông tin gì. |

`U` không đồng nghĩa với không liên quan. Không ép `U` thành `0` để hoàn tất bảng. Không dùng vector TF-IDF/LSA, feature coverage, OOV, thứ hạng, cosine, tên model hoặc nguồn pool để suy ra nhãn.

## Ví dụ giả lập để thống nhất cách hiểu

Các title dưới đây được đặt ra chỉ để minh họa quy tắc; chúng không phải bài báo hay DOI trong corpus.

| Nhu cầu thông tin giả lập | Title giả lập | Nhãn minh họa | Lý do |
|---|---|---:|---|
| Nghiên cứu năng lượng mặt trời cho phát điện hoặc nhiệt | “Thermal performance of solar collectors for water heating” | `2` | Title nêu trực tiếp ứng dụng thu năng lượng mặt trời cho mục đích nhiệt. |
| Chỉ số hóa học và sinh học của chất lượng nước | “Lead concentrations in a river after industrial discharge” | `1` | Có chỉ số hóa học của nước, nhưng không thể hiện đánh giá rộng hơn hoặc chỉ số sinh học. |
| Nghiên cứu độ bền của mô hình ngôn ngữ trước tấn công đối kháng | “Neural networks for classifying protein sequences” | `0` | Title nêu rõ bài toán khác; không có chủ đề về mô hình ngôn ngữ hay tấn công đối kháng. |
| Giải trình tự RNA đơn bào để phân tích biểu hiện gene khác biệt | “A framework for analyzing cell-level measurements” | `U` | Title quá chung; không xác nhận RNA-seq, biểu hiện gene hay nội dung trái với nhu cầu. |

Không sao chép các ví dụ vào tệp qrels. Khi chấm thật, lưu căn cứ từ title đã hiển thị và lý do ngắn cho `0`, `1`, `U`.

## Chứng cứ được phép và cách chấm mù

1. Mặc định chỉ hiển thị `query_text`, `information_need`, `category` và title sạch `title_clean`. Title là trường corpus được chọn trước khi retrieval; hiện chưa có abstract đã đăng ký làm nguồn đánh giá.
2. Ẩn `normalized_doi`, `source_file`, `record_number`, trạng thái/kết quả parser, tên hệ thống, `run_id`, pool source, model, rank, score/cosine và mọi nhãn của người khác trong màn hình chấm ban đầu. Dùng `blind_item_id` để ghép kết quả với DOI sau khi chấm.
3. Không mở raw citation hoặc tra cứu web tùy ý trong lúc chấm. Nếu chủ dự án sau này cho phép abstract hay nguồn ngoài, cần chốt nguồn, trường, phiên bản/ngày truy cập và quy tắc dùng thống nhất trước khi bắt đầu; phải lưu nguồn cụ thể cho từng nhãn.
4. Nếu title thiếu thông tin cần thiết, gán `U` theo quy tắc; không đoán dựa trên tác giả, venue, năm, từ khóa query, feature coverage hay các title khác của cùng DOI.
5. Giữ tách biệt bản chấm và bảng ánh xạ `blind_item_id → pool_id, query_id, normalized_doi`. Chỉ người quản lý qrels mở bảng ánh xạ sau khi đợt chấm được lưu.

## Vai trò đã được chủ dự án xác nhận

- Chủ dự án tạo nhãn ban đầu và chịu trách nhiệm quyết định nhãn cuối.
- `lsa-reviewer-2` chỉ đọc các nhãn đã có, kiểm tra quy tắc/chứng cứ, rồi gửi review read-only với một trong các kết luận `không thấy vấn đề`, `cần chủ dự án xem lại` hoặc `không đủ chứng cứ để kiểm tra`. Agent không sửa CSV, không gán `rel_rater2`, không thay `rel_final`, không tạo bộ nhãn riêng; chủ dự án ghi nhận kết quả review vào audit trail nếu cần.
- Nếu dùng các cột review trong mẫu, `reviewer2_status` lưu `no_issue`, `owner_review_needed` hoặc `insufficient_evidence`; đây là trạng thái kiểm tra, không phải mức relevance. Chủ dự án nhập các trường này sau khi nhận review read-only.
- Đây là sai khác đã xác nhận so với v6, vốn yêu cầu hai người gán nhãn độc lập và phân xử. Vì vậy không được báo inter-annotator agreement hoặc tuyên bố EV-08/EV-09 đạt đầy đủ theo v6. Cần công khai giới hạn này khi review G7 và trong báo cáo.

## Mẫu và trạng thái

`qrels/qrels_template_draft.csv` hiện chỉ có dòng header theo các trường tối thiểu v6 cùng các trường lưu review read-only; không có query, DOI hoặc nhãn. Sau khi bắt đầu, `rel_rater1` là nhãn ban đầu của chủ dự án; `rel_rater2` sẽ để trống theo quyết định không có annotator thứ hai; `rel_final` do chủ dự án quyết định sau khi xem review. `reviewer2_status`, `reviewer2_comment`, `reviewed_by`, `reviewed_at` ghi lại trạng thái và nội dung review mà chủ dự án nhận được, không phải nhãn agent tạo. Hiện tất cả trường đều trống. Mẫu chưa sẵn sàng sử dụng trước khi query được duyệt/khóa, pool hợp lệ được tạo, và chủ dự án xác nhận quy trình blind.

Sau khi có qrels thật, mỗi dòng phải là duy nhất theo `pool_id–query_id–normalized_doi`; lưu phiên bản, lý do nếu nhãn đổi sau review và provenance chứng cứ. Không ghi đè bản đã lưu; mọi sửa đổi cần log/audit trail.
