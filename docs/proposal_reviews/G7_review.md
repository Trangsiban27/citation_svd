# Rà soát đề cương sau G7 — truy vấn và qrels

- **Ngày:** 2026-12-18
- **Đề cương trước rà:** v6
- **Issue/PR:** không có; chủ dự án yêu cầu làm trực tiếp trên `main`.
- **Phạm vi/cấu hình khóa:** corpus title `current_14` (39.800 DOI); CSV duy nhất đang gửi chủ dự án duyệt vòng cuối; không có query set đã freeze, pool, qrels hay `k` đã chọn.
- **Người thực hiện/người kiểm tra chéo:** tổng hợp bằng chứng và đối chiếu checklist G7; chưa có review độc lập lần hai cho hướng dẫn này. `lsa-reviewer-2` chưa review nhãn vì hiện chưa có nhãn nào.

## Đầu ra và bằng chứng hiện có

- CSV có 40 query theo đúng tỷ lệ v6: 10 development (`4 L/3 P/3 S`) và 30 test (`10 L/10 P/10 S`). Audit trước lần sửa query cuối cho thấy 27 `information_need_id`, không có ID nào xuất hiện ở cả hai split; sau sửa ba query chỉ kiểm tra cấu trúc, chưa chạy lại phép chiếu query. CSV hiện đặt `approval_status=awaiting_owner_approval` và chưa có người/ngày phê duyệt.
- Đã cập nhật ba ID Specialized và các paraphrase theo yêu cầu. `DEV-L-03`/`DEV-P-03` hiện cùng phạm vi water quality qua chỉ số hóa học và sinh học; `TEST-P-04` giữ drug discovery ở phạm vi rộng. Provenance phân biệt AI draft/editor với review của chủ dự án.
- Khảo sát 39.800 title: 11/13 Specialized có ít nhất một anchor phrase; 3/13 có title khớp các nhóm từ khóa ghép. Đây là tìm ứng viên literal, không xác nhận relevance. Title corpus không có abstract; số 0 không chứng minh không có tài liệu phù hợp.
- Ghi nhận rủi ro chủ đề gần nhau: Machine Learning / Neural Networks / Deep Learning / Computer Vision có quan hệ bao hàm hoặc ứng dụng; Solar Energy là một phần của Renewable Energy. Phrase overlap bằng 0 không chứng minh độc lập ngữ nghĩa.
- Có [hướng dẫn gán nhãn và chứng cứ](../evidence/G7-huong-dan-qrels-ban-nhap.md) với ví dụ giả lập, ranh giới `0/U`, chấm mù title-only; [mẫu qrels](../../qrels/qrels_template_draft.csv), [review log](../../qrels/qrels_review_log_template_draft.csv) và [change log](../../qrels/qrels_change_log_template_draft.csv) chỉ có header. Chưa có pool hoặc nhãn thật.
- Đã soạn [đề xuất điều chỉnh phương pháp](G7_protocol_amendment_proposal.md), mã dự thảo `QREL-ONE-HUMAN-AUDIT-v1.0-proposed`. Đề xuất chưa được duyệt và chưa áp dụng; v6 vẫn là giao thức tham chiếu.
- Bằng chứng bổ sung: [query draft và khảo sát title](../evidence/G7-query-draft-current-14.md), `scripts/audit_query_draft.py`, `scripts/survey_query_topics.py`, ADR-001 và `responsibilities.md`.

## Đối chiếu đề cương v6

| Hạng mục | Bằng chứng | Sai khác/rủi ro | Ảnh hưởng |
|---|---|---|---|
| Dữ liệu và phạm vi | 39.800 title trong corpus `current_14` đã dựng; chỉ title được dùng trong khảo sát này | Không có abstract đã đăng ký; title search không đủ xác nhận semantic relevance của mọi Specialized | Khả năng chấm một số Specialized chưa thể kết luận; không loại query chỉ dựa vào vector hay ranking |
| Query và split | 40 query, đúng số lượng/category/split; 27 information needs, không qua split | Set hiện vẫn là draft; quan hệ khái niệm giữa ML/NN/DL/CV và solar/renewable energy cần chủ dự án cân nhắc | Chưa được chạy đánh giá hoặc đóng query set |
| Thuật toán và tham số | Không tạo ranking, không chọn `k` | Chưa có query set khóa, pool hay qrels development | Chưa thể sang bước chọn `k`; điều này phù hợp thứ tự G7→G8 |
| Nhãn và chứng cứ | Hướng dẫn dự thảo quy định title-only, ranh giới `0/U`, blind fields và audit log | V6 yêu cầu hai người gán độc lập; đề xuất một người chấm + audit read-only của `lsa-reviewer-2` là thay đổi phương pháp, chưa được chủ dự án duyệt | G7 giữ BLOCK; trước khi gán nhãn phải duyệt phương án A (hai người thật theo v6) hoặc duyệt AMEND phương án B; không tuyên bố audit là rater thứ hai |
| Nguồn lực và ngân sách | Chưa có pool nên chưa biết số DOI cần gán nhãn hoặc thời gian | Ngân sách thực tế không thể tính từ số query; cách làm một người gán + agent review khác ngân sách hai annotator độc lập trong v6 | Ước lượng sau khi query được duyệt/khóa và development pool được tạo; không dùng ranking test để chọn query |

## REV-G7-01 — Đối chiếu đề cương

Giữ v6 làm tài liệu tham chiếu. Phân bổ query/split khớp dự kiến; ba query cần xác nhận cuối đã được sửa và CSV đang chờ duyệt. Hướng dẫn nhãn quy định `0/1/2/U`, phân biệt `0/U`, title-only và audit trail. Phương án một người chấm cùng agent audit đã được soạn thành đề xuất riêng, nhưng chưa được phê duyệt nên chưa thể triển khai. Qrels/pool chưa có; tính khả thi relevance của phần lớn Specialized chưa thể kết luận từ title phrase. Ngân sách nhãn thực tế chưa tính được trước khi có pool.

## REV-G7-02 — Quyết định

**Quyết định hiện tại: BLOCK việc đóng G7 và chuyển sang G8.** Không khóa query set, không chạy ranking test, không chọn `k` và không lập kết quả cuối ở trạng thái hiện tại. Đề xuất phương pháp `QREL-ONE-HUMAN-AUDIT-v1.0-proposed` chưa được duyệt, nên chưa phải quyết định `AMEND`.

Điều kiện để tiếp tục theo thứ tự an toàn:

1. Chủ dự án duyệt hoặc sửa CSV hiện tại; chỉ sau đó mới đóng phiên bản query và ghi `query_set_id`/`frozen_at`.
2. Chủ dự án chọn A (bố trí người thứ hai để giữ v6) hoặc B (duyệt AMEND phương pháp một người chấm + audit). Nếu chọn B, cập nhật quyết định G7 thành `AMEND`, ban hành phiên bản giao thức và changelog trước khi gán nhãn; giữ nguyên giả thuyết, metric, ngưỡng và quy tắc khóa test.
3. Khi query và giao thức được duyệt/khóa, tạo pool development; xác định số lượng nhãn thực tế. Không dùng test để chọn query hoặc `k`.
4. Nếu chọn B, giữ `rel_rater2` trống; ghi review của agent riêng và log mọi chỉnh sửa `rel_final`. Không tính agreement. Nếu chọn A, hai người chấm độc lập và ghi phân xử theo v6.
5. Chỉ chọn `k` trên development theo quy tắc đã đăng ký; test vẫn để nguyên tới khi cấu hình được khóa.

Chưa sửa đề cương v6 và chưa tạo changelog vì phương án B chưa được duyệt; quyết định hiện tại vẫn `BLOCK`. Nếu chủ dự án chọn B, cập nhật review thành `AMEND`, ghi các mục ảnh hưởng và phiên bản giao thức trước khi triển khai. G7 chưa đóng.

**Commit bằng chứng:** [14b5f6f](https://github.com/Trangsiban27/citation_svd/commit/14b5f6fb64be3ddf864bfeb4997f6f6c24100196), đã push lên `main`; Author/Committer là `Trangsiban27 <trangsiban4481@gmail.com>`.
