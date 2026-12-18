# Phụ lục giao thức qrels v1.0 — một người gán nhãn, kiểm toán read-only

> **Phiên bản hiện hành:** v1.1 sửa riêng biểu mẫu ghi nhãn, bỏ `label_note` tự do và giữ lý do change log khi sửa `rel_final`. Xem [Phụ lục v1.1](Phu_luc_giao_thuc_qrels_v1.1.md). Các quy tắc khác tại v1.0 vẫn áp dụng.

- **Mã giao thức:** `QREL-ONE-HUMAN-AUDIT-v1.0`
- **Trạng thái:** Đã được chủ dự án duyệt ngày 2026-12-18; áp dụng cho qrels G7 từ thời điểm ban hành.
- **Quyết định rà soát:** `AMEND` so với đề cương v6.
- **Tài liệu gốc:** [`De_cuong_de_xuat_nghien_cuu_LSA_GIANT_v6.md`](De_cuong_de_xuat_nghien_cuu_LSA_GIANT_v6.md) được giữ nguyên để bảo toàn lịch sử.
- **Phạm vi:** qrels G7 của thực nghiệm E1/E2. Không thay giao thức parser gold G2.

Phụ lục này là văn bản chính thức thay thế các phần được nêu dưới đây cho quy trình qrels G7. Nếu nội dung v6 khác với phụ lục về số người chấm, audit hoặc ngân sách qrels, áp dụng phụ lục này. Các nội dung khác của v6 vẫn giữ nguyên.

## Điều chỉnh §6.2.2 — Pooling, chấm mù và nhãn relevance

### Tạo pool

- **Development E1/E2:** với 10 query development, lấy hợp Top-10 theo DOI từ baseline `E1_T0` và `E1_T1` tại từng mức `k ∈ {25, 50, 100, 200}` hợp lệ. Mọi mức k dùng chung một pool development; trùng DOI trong cùng query chỉ được chấm một lần. Lưu tất cả `source_run_id` và `source_rank`.
- **Test E1:** chỉ sau khi khóa k mới lấy hợp Top-10 của `E1_T0` và `E1_T1`. Không chạy hoặc xem ranking test trong bước chọn k.
- **E3:** nếu thực hiện, tạo pool riêng trên corpus giao và các run E3.

### Trường được xem và mức nhãn

Giao diện mù chỉ hiển thị `blind_item_id`, `query_text`, `information_need` và `title_clean`. Chỉ `title_clean` trong corpus GIANT là chứng cứ được phép dùng. Không tra cứu web/raw citation hoặc dùng tác giả, venue, năm, DOI, rank, score/cosine, tên hệ thống, thứ tự retrieval, trạng thái parser, coverage hay vector để gán/sửa nhãn. DOI và bảng mapping được giữ tách khỏi màn hình chấm.

| Nhãn | Quy tắc |
|---|---|
| `2` | Title cung cấp chứng cứ trực tiếp cho nhu cầu thông tin chính. |
| `1` | Title đáp ứng rõ một phần/khía cạnh của nhu cầu nhưng không đủ toàn bộ phạm vi; ghi khía cạnh được đáp ứng. |
| `0` | Title đủ cụ thể để xác nhận chủ đề khác và bác bỏ liên quan; ghi chứng cứ dương về chủ đề khác. Không gán 0 chỉ vì thiếu từ khóa. |
| `U` | Title thiếu hoặc mơ hồ, không đủ căn cứ kết luận 0, 1 hay 2; ghi thông tin còn thiếu. |

Ví dụ ranh giới: với nhu cầu đánh giá chất lượng nước bằng chỉ số hóa học và sinh học, title “Neural networks for protein sequence classification” có thể là `0` vì nêu rõ một bài toán khác; “Environmental monitoring in lake systems” là `U` vì chưa nói rõ có đo chất lượng nước hay không. Ví dụ “Lead levels in river water following industrial discharge” là `1` nếu chỉ chứng minh một chỉ số hóa học trong nhu cầu rộng hơn. Đây là ví dụ giả lập, không phải nhãn GIANT.

### Người gán nhãn và kiểm toán

1. `Trangsiban27` là người duy nhất tạo nhãn relevance. Người này điền `rel_rater1` và quyết định `rel_final` trên giao diện mù.
2. `rel_rater2` luôn để trống. Không tạo nhãn thứ hai bằng agent; không tính hoặc tuyên bố inter-annotator agreement.
3. Sau khi nhãn được lưu, `lsa-reviewer-2` chỉ kiểm toán read-only quy tắc/chứng cứ đã ghi, theo mặc định trên toàn bộ qrels. Agent không sửa qrels, không điền nhãn, không đưa khuyến nghị dưới dạng điểm relevance. Kết quả audit chỉ dùng `no_issue`, `owner_review_needed`, `insufficient_evidence` và lưu trong review log riêng.
4. Chủ dự án xem nhận xét và tự quyết định có sửa `rel_final` hay không. Nhận xét audit không phải nhãn độc lập, phân xử hay bằng chứng agreement. Nếu cần đổi nhãn, tạo sự kiện change log append-only có `old_value`, `new_value`, lý do, chứng cứ, thời điểm và người thực hiện; giữ bản cũ/trạng thái lịch sử.
5. Không sửa/xóa dòng lịch sử; mỗi dòng qrels phải truy được về query set, pool, protocol version và `blind_item_id`.

### Tính điểm và khóa test

Định nghĩa `empty_pool`, `missing_label`, `unresolved_u`, `complete_case`, complete-case nDCG@10, các kịch bản `U→0/1/2`, IDCG chung, metrics, H1, ngưỡng kết luận và thứ tự chọn k vẫn theo v6. Chọn k chỉ bằng development. Không dùng test để chọn k, sửa query, đổi nhãn, ngưỡng hoặc giao thức. Báo rõ mọi kết quả dựa trên judgments của một người; không diễn giải độ tin cậy như đồng thuận giữa annotator.

## Điều chỉnh §6.2.3 — Schema và audit trail

Các schema qrels áp dụng có `qrels_protocol_version=QREL-ONE-HUMAN-AUDIT-v1.0`. Tệp nhãn riêng chứa `query_id`, DOI chuẩn hóa, `blind_item_id`, `rel_rater1`, trường `rel_rater2` để trống, `rel_final`, ghi chú chứng cứ và thời điểm. Review log riêng lưu reviewer, thời điểm, outcome và nhận xét audit; không có cột nhãn relevance. Change log append-only lưu old/new value, lý do, nguồn chứng cứ, người và thời điểm thay đổi. Các trường kết quả audit không được đưa vào qrels như `rel_rater2` hoặc `adjudication_reason`.

Mapping giữa `blind_item_id` và `query_id–normalized_doi` được lưu riêng và không cấp cho người chấm trước khi lưu lượt nhãn. Bản xuất cho người chấm không chứa DOI, run/model, nguồn pool, rank, score/cosine hoặc nhãn khác. Lưu hash và phiên bản cho query, pool, qrels, protocol, form chấm và mapping.

## Điều chỉnh §6.5 — Ngân sách nhãn

Mỗi cặp query–DOI duy nhất trong pool cần **một lượt gán nhãn của chủ dự án**. Kiểm toán read-only là một lượt kiểm tra quy tắc/chứng cứ, không phải lượt gán nhãn thứ hai. Với kế hoạch E1/E2 trước khi gộp DOI trùng, trần development là `10 × 5 × 10 = 500` ứng viên query–DOI; sau khi khóa k, trần test là `30 × 2 × 10 = 600`; trần tổng là 1.100 lượt nhãn người trước khi gộp DOI trùng (so với 2.200 lượt nhãn hai người trong v6). Đây là trần lý thuyết, không phải số thực tế.

Ngân sách thực tế được tính từ số cặp DOI duy nhất trong pool đã dựng. Thời lượng được báo bằng công thức `N_pool × thời gian trung vị mỗi cặp`; đo thời gian trên một lô đầu tiên do chủ dự án tự chấm, không gán trước thời lượng giả định. Báo riêng số cặp trong pool, số lượt audit read-only, tổng thời gian đo/ước lượng, và số nhãn `U`/cần owner review. Không bắt đầu gán nhãn trước khi giao diện, mapping, hướng dẫn và số cặp được kiểm tra.

Với pool development `POOL_DEV_current_14_q40_v1_tfidf_lsa_k25_50_100_200_top10`, số thực tế trước khi chấm là **393 cặp query–DOI duy nhất**; do đó cần 393 judgment của chủ dự án và tối đa 393 lượt audit read-only khi giao audit toàn bộ. Thời gian chưa đo vì chủ dự án chưa bắt đầu gán nhãn. Các mốc 30/60/120 giây mỗi cặp tương ứng khoảng 3 giờ 17 phút / 6 giờ 33 phút / 13 giờ 6 phút, chỉ là phép tính kịch bản để dự trù, không phải thời lượng đo hoặc nhãn đã tạo. Sau lô đầu tiên do chủ dự án tự chấm, thay kịch bản bằng thời gian trung vị thực tế.

## Giữ nguyên và giới hạn

- Giữ nguyên RQ2, H1, metric, ngưỡng kết luận, tiêu chí complete-case, k ứng viên, quy tắc hòa k nhỏ hơn, lựa chọn k chỉ trên development và quy tắc khóa test.
- Chỉ thay quy trình qrels G7 tại §§6.2.2, 6.2.3 và ngân sách qrels tại §6.5. Bản v6 gốc không bị sửa đè.
- Công bố hạn chế: qrels do một người tạo; không có đánh giá đồng thuận độc lập; audit AI là read-only và không thể thay thế một rater. Kết quả metrics chỉ được diễn giải so với judgments của người gán nhãn này.
- Checklist EV-08/EV-09, TE-04 và các mục báo cáo liên quan phải dùng đúng giao thức này. Việc ban hành phụ lục không tự đóng G7: pool development, giao diện/mapping, gán nhãn của chủ dự án, audit và nghiệm thu vẫn là các điều kiện mở.

## Quyết định phê duyệt

Chủ dự án duyệt phương án B ngày **2026-12-18**: một người gán nhãn duy nhất là `Trangsiban27`; `lsa-reviewer-2` audit read-only sau khi nhãn được lưu; `rel_rater2` để trống; không báo agreement. Quyết định này là AMEND có chủ ý so với v6, không phải tuyên bố đã đáp ứng giao thức hai annotator độc lập.
