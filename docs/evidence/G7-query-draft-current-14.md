# G7 — Bộ query nháp `current_14` sau góp ý

- **Ngày cập nhật:** 2026-12-18
- **Trạng thái:** Đây là CSV duy nhất gửi chủ dự án duyệt vòng cuối; vẫn chưa được phê duyệt, **chưa khóa**.
- **Tệp query:** `queries/queries_draft_current_14.csv`.
- **ID hiện tại:** `current_14_queries_draft_v1` chỉ là định danh bản nháp; `frozen_at` để trống, không dùng như `query_set_id` đã khóa.
- **Không thực hiện:** không tạo qrels/nhãn relevance, không chạy retrieval ranking trên test, không chọn `k`, không tạo kết quả đánh giá cuối.
- **Tài liệu quy trình:** [Hướng dẫn qrels/chứng cứ (bản nháp)](G7-huong-dan-qrels-ban-nhap.md); [đề xuất điều chỉnh phương pháp (chờ duyệt)](../proposal_reviews/G7_protocol_amendment_proposal.md); các mẫu qrels/change/audit log chỉ có header. Ví dụ trong hướng dẫn là giả lập, không phải nhãn GIANT.

## Sửa theo góp ý

Ba `information_need_id` Specialized đã được tách khỏi nhu cầu rộng hơn:

| Query | ID cũ | ID mới |
|---|---|---|
| `DEV-S-02` | `DEV-N02` | `DEV-S02` |
| `DEV-S-03` | `DEV-N04` | `DEV-S03` |
| `TEST-S-08` | `TEST-N04` | `TEST-S08` |

Đã sửa các paraphrase: `DEV-L-01`, `DEV-P-01`, `DEV-P-03`, `TEST-P-02`, `TEST-P-03`, `TEST-P-04`, `TEST-P-05`, `TEST-P-08`, `TEST-P-09`, `TEST-P-10`. Ở bản gửi duyệt này, `DEV-L-03` và `DEV-P-03` dùng cùng một `information_need` về chất lượng nước qua chỉ số hóa học và sinh học; P03 diễn đạt lại cùng phạm vi, không thêm thuộc tính “vật lý” hoặc giới hạn freshwater. `TEST-P-04` được sửa thành “research on the process of finding new medicines for therapeutic use”, cùng nhu cầu drug discovery, không giới hạn vào một loại thuốc hay giai đoạn ứng dụng cụ thể. Các cặp L/P vẫn cùng split và cùng ID.

## Tác giả, biên tập và phê duyệt

- `author=Codex (AI-generated draft)` ghi đúng nguồn tạo bản nháp; không gán nội dung AI tạo cho chủ dự án.
- `editor` phân biệt dòng được AI sửa theo góp ý với dòng chỉ giữ bản nháp ban đầu.
- `reviewed_by=Trangsiban27` và `review_status=changes_requested` lưu lần review trước; `approval_status=awaiting_owner_approval` chỉ trạng thái hiện tại của bản gửi duyệt. Trường người/ngày phê duyệt để trống.
- Đã kiểm tra metadata commit `556b3c2` và `22ff404`: cả `Author` lẫn `Committer` đều là `Trangsiban27 <trangsiban4481@gmail.com>`.

## Kiểm tra cấu trúc CSV

Chạy trong Docker:

```bash
docker compose run --rm lsa python scripts/audit_query_draft.py
```

Kết quả audit gần nhất trước lần sửa ba query xác nhận 40 query; phân bổ development `4 L / 3 P / 3 S`, test `10 L / 10 P / 10 S`; 27 `information_need_id`; không có nhu cầu qua split. Sau bản sửa hiện tại, chưa chạy lại audit vector hóa; chỉ kiểm tra cấu trúc CSV. Bất kỳ vector/coverage nào cũng **không phải** bằng chứng có tài liệu liên quan.

## Khảo sát title cho nhu cầu Specialized

Đã quét trực tiếp title của 39.800 DOI trong `corpus_title_current_14_v1/corpus_manifest.csv`; không dùng similarity hay thứ hạng retrieval. Script `scripts/survey_query_topics.py` dò cụm title theo đúng thứ tự từ. Hai số đếm dưới đây có ý nghĩa khác nhau:

- **Một cụm bất kỳ:** số DOI có ít nhất một anchor phrase của query.
- **Đủ nhóm khái niệm:** số DOI có title khớp ít nhất một phrase trong *mỗi* nhóm khái niệm bắt buộc (OR trong nhóm, AND giữa các nhóm). Đây là phép dò literal để tìm ứng viên đọc tiếp, không phải phán quyết liên quan.

| Query | Một cụm bất kỳ | Đủ nhóm khái niệm |
|---|---:|---:|
| `DEV-S-01` | 2 | 0 |
| `DEV-S-02` | 32 | 0 |
| `DEV-S-03` | 20 | 0 |
| `TEST-S-01` | 47 | 0 |
| `TEST-S-02` | 1 | 0 |
| `TEST-S-03` | 1 | 0 |
| `TEST-S-04` | 1 | 0 |
| `TEST-S-05` | 0 | 0 |
| `TEST-S-06` | 0 | 0 |
| `TEST-S-07` | 11 | 0 |
| `TEST-S-08` | 6 | 3 |
| `TEST-S-09` | 9 | 1 |
| `TEST-S-10` | 14 | 1 |

Có 3 query có title khớp đủ các nhóm từ khóa: `TEST-S-08`, `TEST-S-09`, `TEST-S-10`. Các ví dụ title được lưu cục bộ, không đưa DOI/title vào Git:

- `TEST-S-08`: title về ensemble docking/molecular dynamics, ligand–receptor docking và docking để nghiên cứu chất ức chế. Đây là ứng viên có thuật ngữ phương pháp gần nhu cầu; title vẫn chưa đủ để gán nhãn relevance.
- `TEST-S-09`: title khớp là về spectral graph theory, chưa nêu rõ phân cụm/cấu trúc cộng đồng.
- `TEST-S-10`: title khớp là về microRNA expression profiles của ung thư thực quản, chưa xác nhận phân loại phân nhóm ung thư.

`TEST-S-05` và `TEST-S-06` không có title khớp các anchor đã khai báo. Những số 0 ở cột “đủ nhóm” cũng **không chứng minh không tồn tại** tài liệu liên quan: title có thể dùng thuật ngữ đồng nghĩa khác, và corpus manifest không có abstract để xác minh ngữ nghĩa. Vì vậy, mức khả thi relevance của Specialized vẫn chưa thể kết luận từ khảo sát này; không tạo nhãn hay qrels để lấp khoảng trống.

Các bảng chi tiết được tạo cục bộ trong `data_processed/query_topic_survey_current_14_v1/` (bị Git bỏ qua): `specialized_topic_candidates.csv`, `specialized_anchor_counts.csv`, `specialized_title_samples.csv`, `specialized_compound_title_samples.csv`, `query_theme_overlap.csv`.

## Độ đa dạng chủ đề

Đếm DOI có chứa chính xác cụm title (không phải chủ đề ngữ nghĩa):

| Cụm | DOI |
|---|---:|
| Machine learning | 12 |
| Neural networks | 32 |
| Deep learning | 2 |
| Computer vision | 2 |
| Renewable energy | 7 |
| Solar energy | 3 |

Không có DOI nào chứa đồng thời hai cụm trong danh sách; điều này chỉ phản ánh phép dò phrase hẹp, không chứng minh các chủ đề độc lập. Xét về nghĩa, machine learning là phạm vi rộng bao gồm neural networks; deep learning là một nhánh của neural networks và thường được dùng trong computer vision. Hai nhu cầu energy cũng gần nhau vì solar energy thuộc renewable energy. Đây là rủi ro trùng lặp chủ đề cần chủ dự án cân nhắc khi duyệt; các query này chưa tự ý bị đổi.

## Trạng thái tiếp theo

- Giữ nguyên phân bổ L/P/S và development/test theo v6; giữ `query_set_id` ở dạng draft và `frozen_at` trống.
- EV-06/EV-07 đã có hướng dẫn và quy tắc chứng cứ. EV-03, EV-08–EV-10 vẫn mở; mẫu qrels chưa có dữ liệu nhãn. G7 chưa đóng.
- Đề xuất `QREL-ONE-HUMAN-AUDIT-v1.0-proposed` đang chờ duyệt; chưa áp dụng và chưa thay v6. Nếu được duyệt, đây là phương pháp khác, không tương đương với hai annotator độc lập; nếu không, cần người chấm thứ hai theo v6.
- Rà soát REV-G7-01/02 ghi quyết định `BLOCK`; xem [biên bản review G7](../proposal_reviews/G7_review.md).
- Chờ chủ dự án duyệt CSV và chọn phương án giao thức. Chỉ sau khi query set được duyệt/khóa và phương pháp nhãn được chốt mới sang development; test ranking và đánh giá cuối vẫn chưa chạy.
