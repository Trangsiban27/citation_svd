# G7 — Hướng dẫn qrels `QREL-ONE-HUMAN-AUDIT-v1.0`

> **Đã cập nhật:** dùng [hướng dẫn v1.1](G7-huong-dan-qrels-v1.1.md) cho form hiện hành; v1.1 bỏ ô nhập `label_note`. Quy tắc còn lại của v1.0 tiếp tục áp dụng.

- **Trạng thái:** Giao thức được chủ dự án duyệt ngày 2026-12-18; hướng dẫn vận hành chính thức.
- **Người gán nhãn duy nhất:** `Trangsiban27`.
- **Kiểm toán:** `lsa-reviewer-2`, chỉ read-only sau khi qrels đã được lưu.
- **Phạm vi:** qrels G7; parser gold G2 không thuộc phụ lục này.
- **Phụ lục phương pháp:** [QREL-ONE-HUMAN-AUDIT-v1.0](../proposal/Phu_luc_giao_thuc_qrels_v1.0.md).

## Đơn vị và trường được xem

Đơn vị là một cặp query đã khóa – DOI thuộc pool development hoặc test tương ứng. Giao diện chỉ hiện `blind_item_id`, `query_text`, `information_need` và `title_clean`. Chứng cứ được phép là title sạch trong corpus GIANT. Không mở raw citation hoặc web; không dùng tác giả, venue, năm, DOI, rank, score/cosine, tên model/run, coverage, trạng thái parser hay vector để gán/sửa nhãn. DOI và bảng mapping được lưu riêng khỏi màn hình chấm.

## Nhãn và ranh giới `0/U`

| Nhãn | Quy tắc |
|---|---|
| `2` | Title nêu chứng cứ trực tiếp cho nhu cầu thông tin chính. |
| `1` | Title chứng minh một khía cạnh liên quan nhưng thiếu phần cần thiết để đáp ứng toàn bộ nhu cầu; ghi rõ khía cạnh. |
| `0` | Title nêu cụ thể một chủ đề khác, đủ chứng cứ dương để kết luận không liên quan; ghi lý do. Không suy ra `0` từ việc thiếu từ khóa. |
| `U` | Title quá ngắn, thiếu, hoặc mơ hồ nên không thể xác nhận hay bác bỏ liên quan; ghi thông tin còn thiếu. |

Ví dụ giả lập với nhu cầu “đánh giá chất lượng nước bằng chỉ số hóa học và sinh học”:

| Title giả lập | Nhãn ví dụ | Lý do |
|---|---:|---|
| “Chemical and microbial indicators of lake water quality” | `2` | Nêu hai nhóm chỉ số gắn với chất lượng nước. |
| “Lead levels in river water following industrial discharge” | `1` | Chỉ chứng minh một chỉ số hóa học, không thấy đầy đủ phạm vi còn lại. |
| “Neural networks for protein sequence classification” | `0` | Nêu rõ bài toán khác, có bằng chứng để bác bỏ liên quan. |
| “Environmental monitoring in lake systems” | `U` | Chưa rõ có đo chất lượng nước hay chỉ quan sát môi trường. |

Đây là ví dụ hướng dẫn, không phải tài liệu hoặc nhãn GIANT. Thiếu từ trùng query tự nó không phải lý do gán `0`; ngược lại, không dùng `U` nếu title đã đủ cụ thể để kết luận `0/1/2`.

## Chấm mù và nguồn chứng cứ

1. Xáo thứ tự hàng và dùng `blind_item_id`; màn hình không hiện split/category nếu không cần cho nhiệm vụ chấm.
2. Ẩn DOI, source file, query–DOI mapping, run/model, nguồn pool, rank, score/cosine và nhãn đã có.
3. Không dùng feature coverage, OOV, vector khác 0, similarity hoặc ranking làm căn cứ nhãn.
4. Chỉ sử dụng `query_text`, `information_need` và `title_clean` theo giao thức title-only. Nếu title không đủ chứng cứ, gán `U`; không tự mở nguồn ngoài.

## Tách nhãn, audit và thay đổi

- Chủ dự án tự điền `rel_rater1` và `rel_final`. `rel_rater2` để trống tuyệt đối.
- Không tính hoặc tuyên bố inter-annotator agreement.
- `lsa-reviewer-2` chỉ đọc qrels đã lưu cùng title/chứng cứ; ghi `no_issue`, `owner_review_needed` hoặc `insufficient_evidence` và nhận xét trong review log. Không ghi nhãn, không sửa qrels và không biến nhận xét thành nhãn thứ hai.
- Chủ dự án quyết định có cập nhật `rel_final` hay không. Mọi sửa đổi phải được thêm vào change log append-only với giá trị cũ/mới, lý do, chứng cứ, người thực hiện và thời điểm. Không xóa lịch sử.
- Qrels chính thức ghi `qrels_protocol_version=QREL-ONE-HUMAN-AUDIT-v1.0`; audit log và change log tách biệt.

## Giới hạn

Kết quả phản ánh judgments của một người. Kiểm toán agent kiểm tra quy trình/chứng cứ và không phải rater độc lập. Báo cáo phải công khai việc không có agreement và giới hạn khái quát hóa từ nhãn này. Metrics, H1, ngưỡng, quy tắc chọn k trên development và khóa test không đổi.

## Mở giao diện gán nhãn development

Pool development hiện có 393 cặp query–DOI và đã được xuất thành 393 `blind_item_id`. Để mở giao diện trên máy local:

```bash
docker compose up -d gan_qrels
```

Mở `http://127.0.0.1:8766`. Dịch vụ chỉ bind trên loopback máy local, chỉ mount file chạy giao diện và thư mục `owner_annotation`; thư mục `restricted_mapping` không được mount vào container hoặc phục vụ qua API. Màn hình chỉ trả về `blind_item_id`, query, nhu cầu thông tin và title. Nút lưu ghi judgments mù vào `data_processed/g7_dev_pool_current_14_q40_v1/owner_annotation/owner_judgments.csv`; đổi nhãn đã lưu yêu cầu lý do và ghi `owner_change_log_blinded.csv`.

Khi hoàn tất hoặc muốn dừng, chạy `docker compose stop gan_qrels`. Chưa có judgment ban đầu trong các tệp hiện tại. Không sửa tay mapping; chỉ mở mapping sau khi owner đã lưu các lượt chấm để ghép vào qrels và audit.

## Biểu mẫu chính thức

- [`qrels_template_qrel_one_human_audit_v1.csv`](../../qrels/qrels_template_qrel_one_human_audit_v1.csv) — chỉ header, không có nhãn.
- [`qrels_review_log_template_qrel_one_human_audit_v1.csv`](../../qrels/qrels_review_log_template_qrel_one_human_audit_v1.csv) — ý kiến audit tách khỏi qrels.
- [`qrels_change_log_template_qrel_one_human_audit_v1.csv`](../../qrels/qrels_change_log_template_qrel_one_human_audit_v1.csv) — lịch sử append-only cho mọi lần sửa.

Chưa có nhãn thật trong các biểu mẫu. Pool, mapping mù và giao diện đã được chuẩn bị; xem [bằng chứng pool development](G7-dev-pool-current-14-q40-v1.md) để biết số cặp và ngân sách kế hoạch.
