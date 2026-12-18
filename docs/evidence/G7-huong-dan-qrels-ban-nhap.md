# G7 — Hướng dẫn gán nhãn qrels (bản dự thảo)

- **Trạng thái:** chờ chủ dự án duyệt; chưa có pool hoặc nhãn thật.
- **Giao thức hiện hành:** v6 yêu cầu hai người chấm độc lập và phân xử. Không triển khai phương án một người chấm cho tới khi chủ dự án duyệt đề xuất điều chỉnh.
- **Đề xuất thay đổi (chưa áp dụng):** [QREL-ONE-HUMAN-AUDIT-v1.0-proposed](../proposal_reviews/G7_protocol_amendment_proposal.md).
- **Phạm vi:** ví dụ dưới đây là giả lập, không lấy từ GIANT và không phải nhãn qrels.

## Đơn vị và mục tiêu đánh giá

Đơn vị đánh giá là một cặp **query đã được duyệt – DOI trong pool đã tạo theo split tương ứng**. Gán nhãn dựa trên mức title đáp ứng `information_need`; không chấm mức trùng từ giữa query và title, không đánh giá model hay chất lượng parser.

| Nhãn | Quy tắc |
|---|---|
| `2` | Title cung cấp bằng chứng trực tiếp cho nhu cầu thông tin chính. |
| `1` | Title liên quan rõ tới một phần hoặc khía cạnh hẹp của nhu cầu, nhưng không đáp ứng đầy đủ phạm vi nhu cầu. Ghi rõ phần được đáp ứng. |
| `0` | Title có nội dung đủ cụ thể để kết luận chủ đề không liên quan tới nhu cầu. Cần có bằng chứng dương cho một chủ đề khác; không gán `0` chỉ vì thiếu từ khóa query. |
| `U` | Title thiếu hoặc quá mơ hồ để xác nhận `0`, `1` hay `2`. Ghi rõ thiếu thông tin nào; không suy đoán. |

### Ranh giới `0` và `U`

- Dùng `0` khi title nói rõ một chủ đề khác, nên có căn cứ để bác bỏ liên quan. Ví dụ: nhu cầu về chất lượng nước; title “Neural networks for protein sequence classification” mô tả một bài toán khác rõ ràng.
- Dùng `U` khi title không đủ thông tin để xác nhận hoặc bác bỏ liên quan. Ví dụ: cùng nhu cầu chất lượng nước; title “Environmental monitoring in lake systems” không nói rõ có đo/đánh giá chất lượng nước hay không.
- Không đồng nhất “không thấy từ query” với “không liên quan”. Title ngắn, khái quát hoặc thiếu khía cạnh cần thiết thường là `U`, không phải `0`.
- Không dùng `U` nếu title đã đủ cụ thể để kết luận `0`, `1` hoặc `2`; ghi lý do ngắn để người review kiểm tra được.

## Ví dụ ranh giới (tất cả đều giả lập)

Nhu cầu thông tin giả lập cho các dòng dưới đây: **nghiên cứu đánh giá chất lượng nước bằng các chỉ số hóa học và sinh học**.

| Title giả lập | Nhãn minh họa | Vì sao |
|---|---:|---|
| “Chemical and microbial indicators of lake water quality” | `2` | Có cả chỉ số hóa học và sinh học gắn trực tiếp với chất lượng nước. |
| “Lead levels in river water following industrial discharge” | `1` | Có một chỉ số hóa học liên quan, nhưng title không cho thấy phạm vi đánh giá đủ rộng hoặc khía cạnh sinh học. |
| “Neural networks for protein sequence classification” | `0` | Title mô tả rõ chủ đề khác, đủ căn cứ để bác bỏ liên quan. |
| “Environmental monitoring in lake systems” | `U` | Chỉ nêu giám sát môi trường hồ; chưa cho biết có đo chất lượng nước hay các chỉ số liên quan. |

Không sao chép ví dụ vào bất kỳ tệp nhãn nào. Đây chỉ là ví dụ quy tắc, không đại diện cho tài liệu trong corpus.

## Nguồn chứng cứ và chấm mù

1. Bản chấm chỉ hiển thị `query_text`, `information_need` và `title_clean`. Không hiển thị category/split nếu không cần cho người chấm.
2. Giữ DOI chuẩn hóa và bảng nối `blind_item_id → pool_id, query_id, normalized_doi` tách riêng; mở bảng nối sau khi lượt chấm đã lưu.
3. Ẩn hệ thống/model, `run_id`, nguồn pool, rank, score/cosine, thứ tự retrieval, trạng thái parser và nhãn của người chấm khác. Xáo thứ tự các hàng và dùng mã mù.
4. Mặc định chỉ dùng title sạch từ corpus GIANT. Không tra cứu web tùy ý, không mở raw citation trong lúc chấm. Tác giả, venue, năm, DOI và mức phủ từ vựng không phải căn cứ nhãn trong giao thức title-only này.
5. Nếu chủ dự án muốn dùng abstract hoặc nguồn ngoài, phải duyệt và khóa nguồn, phiên bản/ngày truy cập, trường hiển thị và cách lưu chứng cứ trước khi chấm; dùng cùng quy tắc cho mọi ứng viên. Khi chứng cứ title-only không đủ, dùng `U`.
6. Không dùng feature coverage, OOV, vector TF-IDF/LSA, rank, score hay kết quả của bất kỳ model nào để gán hoặc sửa nhãn.

## Gán nhãn, review và audit trail

### Theo v6 — hai người chấm độc lập

Hai người thật nhận cùng bản chấm mù nhưng không xem nhãn/ghi chú của nhau, tự gán `0/1/2/U`, rồi mới so sánh. Giữ cả hai nhãn; bất đồng do người có trách nhiệm phân xử và ghi `adjudication_reason`. `lsa-reviewer-2` không thay một người chấm.

### Nếu chủ dự án duyệt phương án một người chấm

Phương án này chưa được duyệt và chưa áp dụng. Nếu được chấp thuận theo đề xuất `QREL-ONE-HUMAN-AUDIT-v1.0`:

- Chủ dự án tạo `rel_rater1`; `rel_rater2` để trống cho mọi dòng. Nhận xét kiểm toán không được chép vào trường nhãn này.
- `lsa-reviewer-2` chỉ đọc nhãn đã lưu cùng title/chứng cứ, rồi gửi kết quả kiểm toán read-only: `no_issue`, `owner_review_needed` hoặc `insufficient_evidence`. Agent không sửa CSV và không đưa ra mức relevance thứ hai.
- Chủ dự án quyết định `rel_final`. Nếu đổi nhãn sau review, ghi old/new, lý do, chứng cứ, người đổi, thời gian và mã sự kiện vào change log append-only. Bản qrels đang dùng có thể phản ánh giá trị mới nhất nhưng không được xóa lịch sử.
- `review_outcome` và nhận xét là metadata kiểm toán, không phải nhãn hay phân xử độc lập. Không tuyên bố hai rater độc lập hoặc agreement.

Mọi thay đổi phương pháp phải chờ chủ dự án duyệt đề xuất; khi được duyệt mới cập nhật phiên bản giao thức và changelog. Trước đó, v6 là tham chiếu và G7 tiếp tục `BLOCK`.

## Tệp mẫu (đều rỗng dữ liệu)

- [`qrels_template_draft.csv`](../../qrels/qrels_template_draft.csv): chỉ header v6 và `blind_item_id`; chưa có query, DOI hay nhãn. `adjudication_reason` chỉ dùng nếu có phân xử giữa hai nhãn độc lập.
- [`qrels_review_log_template_draft.csv`](../../qrels/qrels_review_log_template_draft.csv): lưu kết quả kiểm toán read-only và phản hồi của chủ dự án; không chứa mức relevance do agent tạo.
- [`qrels_change_log_template_draft.csv`](../../qrels/qrels_change_log_template_draft.csv): lưu từng lần thay đổi trường, gồm `rel_final`, với giá trị cũ/mới và lý do.

Tất cả tệp trên hiện chỉ có header. Chưa tạo pool, chưa có qrels thật và chưa bắt đầu gán nhãn.
