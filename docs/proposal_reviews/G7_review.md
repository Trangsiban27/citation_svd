# Rà soát đề cương sau G7 — truy vấn và qrels

- **Ngày:** 2026-12-18
- **Đề cương trước rà:** v6
- **Issue/PR:** không có; chủ dự án yêu cầu làm trực tiếp trên `main`.
- **Phạm vi/cấu hình khóa:** corpus title `current_14` (39.800 DOI); query set chưa được chủ dự án duyệt/khóa; không có `query_set_id` đã freeze, pool, qrels hay `k` đã chọn.
- **Người thực hiện/người kiểm tra chéo:** tổng hợp bằng chứng và đối chiếu checklist G7; chưa có review độc lập lần hai cho hướng dẫn này. `lsa-reviewer-2` chưa review nhãn vì hiện chưa có nhãn nào.

## Đầu ra và bằng chứng hiện có

- CSV có 40 query theo đúng tỷ lệ v6: 10 development (`4 L/3 P/3 S`) và 30 test (`10 L/10 P/10 S`). Structural audit cho thấy 27 `information_need_id`, không có ID nào xuất hiện ở cả hai split. Query CSV đang chờ chủ dự án review lại sau sửa.
- Đã cập nhật ba ID Specialized và mười paraphrase theo yêu cầu. Provenance cho biết nháp do AI tạo, chỉnh sửa được ghi riêng, chủ dự án đã review và yêu cầu thay đổi; chưa có người phê duyệt.
- Khảo sát 39.800 title: 11/13 Specialized có ít nhất một anchor phrase; 3/13 có title khớp các nhóm từ khóa ghép. Đây là tìm ứng viên literal, không xác nhận relevance. Title corpus không có abstract; số 0 không chứng minh không có tài liệu phù hợp.
- Ghi nhận rủi ro chủ đề gần nhau: Machine Learning / Neural Networks / Deep Learning / Computer Vision có quan hệ bao hàm hoặc ứng dụng; Solar Energy là một phần của Renewable Energy. Phrase overlap bằng 0 không chứng minh độc lập ngữ nghĩa.
- Có [hướng dẫn gán nhãn và chứng cứ](../evidence/G7-huong-dan-qrels-ban-nhap.md) với ví dụ giả lập, quy tắc `0/1/2/U`, chấm mù title-only và [mẫu qrels chỉ có header](../../qrels/qrels_template_draft.csv). Chưa có pool hoặc nhãn thật.
- Bằng chứng bổ sung: [query draft và khảo sát title](../evidence/G7-query-draft-current-14.md), `scripts/audit_query_draft.py`, `scripts/survey_query_topics.py`, ADR-001 và `responsibilities.md`.

## Đối chiếu đề cương v6

| Hạng mục | Bằng chứng | Sai khác/rủi ro | Ảnh hưởng |
|---|---|---|---|
| Dữ liệu và phạm vi | 39.800 title trong corpus `current_14` đã dựng; chỉ title được dùng trong khảo sát này | Không có abstract đã đăng ký; title search không đủ xác nhận semantic relevance của mọi Specialized | Khả năng chấm một số Specialized chưa thể kết luận; không loại query chỉ dựa vào vector hay ranking |
| Query và split | 40 query, đúng số lượng/category/split; 27 information needs, không qua split | Set hiện vẫn là draft; quan hệ khái niệm giữa ML/NN/DL/CV và solar/renewable energy cần chủ dự án cân nhắc | Chưa được chạy đánh giá hoặc đóng query set |
| Thuật toán và tham số | Không tạo ranking, không chọn `k` | Chưa có query set khóa, pool hay qrels development | Chưa thể sang bước chọn `k`; điều này phù hợp thứ tự G7→G8 |
| Nhãn và chứng cứ | Hướng dẫn dự thảo quy định title-only, `U` khi thiếu chứng cứ và blind fields | V6 yêu cầu hai người gán độc lập; chủ dự án đã chọn tự tạo nhãn và `lsa-reviewer-2` chỉ review nhãn có sẵn. Đây là ngoại lệ, không tạo nhãn thứ hai hoặc inter-annotator agreement | Không được tuyên bố EV-08/EV-09 đã đáp ứng đầy đủ v6. Ngoại lệ phải được công khai trong báo cáo |
| Nguồn lực và ngân sách | Chưa có pool nên chưa biết số DOI cần gán nhãn hoặc thời gian | Ngân sách thực tế không thể tính từ số query; cách làm một người gán + agent review khác ngân sách hai annotator độc lập trong v6 | Ước lượng sau khi query được duyệt/khóa và development pool được tạo; không dùng ranking test để chọn query |

## REV-G7-01 — Đối chiếu đề cương

Giữ v6 làm tài liệu tham chiếu; chưa có căn cứ để sửa nội dung v6 thành phiên bản mới. Phân bổ query và split khớp dự kiến. Hướng dẫn nhãn dự thảo bám các mức `0/1/2/U` và đã nêu giới hạn title-only. Tuy nhiên, query set chưa được owner duyệt, qrels chưa có, tính khả thi relevance của phần lớn Specialized chưa được xác nhận bằng đánh giá nhãn, và lựa chọn một người gán nhãn là sai khác đã xác nhận so với yêu cầu hai người của v6. Không có ngân sách nhãn thực tế trước khi có pool.

## REV-G7-02 — Quyết định

**Quyết định: BLOCK việc đóng G7 và chuyển sang G8.** Không khóa query set, không chạy ranking test, không chọn `k` và không lập kết quả cuối ở trạng thái hiện tại.

Điều kiện để tiếp tục theo thứ tự an toàn:

1. Chủ dự án duyệt hoặc sửa CSV hiện tại; chỉ sau đó mới đóng phiên bản query và ghi `query_set_id`/`frozen_at`.
2. Khi query đã khóa, tạo pool development theo v6 và xác định số lượng nhãn thực tế; không dùng test để chọn query hoặc `k`.
3. Chủ dự án tạo nhãn; `lsa-reviewer-2` chỉ review các nhãn đã có và gửi nhận xét read-only. Ghi rõ đây không phải chấm độc lập lần hai; không điền `rel_rater2` bằng nhận xét của agent, không báo inter-annotator agreement.
4. Trước G8, xác nhận và công khai giới hạn đánh giá do một người gán nhãn; chỉ chọn `k` trên development theo quy tắc đã đăng ký. Test vẫn để nguyên tới khi cấu hình được khóa.

Không sửa đề cương v6 và không tạo changelog vì quyết định hiện tại là `BLOCK`, không phải `AMEND`. G7 chưa đóng; các hạn chế cần theo dõi ở báo cáo cuối.

**Commit bằng chứng:** [e3aad9d](https://github.com/Trangsiban27/citation_svd/commit/e3aad9d45e2488ea400414b0aaf40adc8564c2d2), đã push lên `main`; Author/Committer là `Trangsiban27 <trangsiban4481@gmail.com>`.
