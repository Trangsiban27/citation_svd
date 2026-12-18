# Phân công và kiểm tra chéo

Các vai trò agent dưới đây dùng theo quy tắc trong thư mục `../agents/`. Đây là phân công công việc dự kiến; không được hiểu là đã có người thật được chỉ định cho các thao tác cần đánh giá độc lập.

| Trách nhiệm | Thực hiện dự kiến | Kiểm tra chéo | Tình trạng cần xác nhận |
|---|---|---|---|
| Data steward: phạm vi, manifest, CSV, DOI và lineage | `lsa-builder` | `lsa-tester`, `lsa-reviewer`, `lsa-reviewer-2` | Chủ dự án xác nhận dùng đủ 14 CSV hiện có (`current_14`); `lsa-builder` lập manifest/audit, chủ dự án xác nhận phạm vi |
| Parser và QA | `lsa-builder` triển khai parser; chủ dự án tạo nhãn parser ban đầu | `lsa-tester` kiểm tra tính toán; `lsa-reviewer-2` chỉ review nhãn đã có | Chủ dự án xác nhận tự tạo nhãn ban đầu; không tìm annotator con người thứ hai. Đây là sai khác so với yêu cầu hai người trong v6. |
| Thuật toán TF-IDF/SVD/retrieval | `lsa-builder` | `lsa-tester`, `lsa-reviewer`, `lsa-reviewer-2` | Người chịu trách nhiệm chính thức chưa xác nhận |
| Query set, qrels và đánh giá | Protocol v6 yêu cầu hai người thật chấm độc lập. Phương án nhân sự dự kiến là chủ dự án tạo nhãn và `lsa-reviewer-2` chỉ review nhãn đã có; phương án này chưa được duyệt để triển khai qrels. | `lsa-tester` kiểm tra tính toán; `lsa-reviewer-2` chỉ review read-only khi đã có nhãn | G7 giữ BLOCK. Chỉ bắt đầu qrels sau khi chủ dự án bố trí người chấm thứ hai theo v6 hoặc duyệt đề xuất `QREL-ONE-HUMAN-AUDIT-v1.0-proposed` và ghi quyết định AMEND. Nếu duyệt một người chấm, `rel_rater2` để trống và không báo inter-annotator agreement. Nhãn phải blind, không hiển thị model/rank/cosine. |
| Báo cáo và nghiệm thu | `lsa-docs` | `lsa-reviewer`, `lsa-reviewer-2`, `lsa-tester` cung cấp bằng chứng | Người nộp/reviewer con người chưa xác nhận |
| Nhật ký, quyết định và bằng chứng | `lsa-history` | `lsa-reviewer` và `lsa-reviewer-2` khi liên quan phương pháp | Áp dụng theo từng task |

**G0-03:** với parser gold, chủ dự án tạo nhãn ban đầu và `lsa-reviewer-2` chỉ review nhãn đã có. Với qrels G7, lựa chọn nhân sự một người + reviewer agent chưa đủ để thay protocol hai người của v6; giữ G7 ở trạng thái BLOCK cho đến khi chủ dự án duyệt đề xuất điều chỉnh hoặc bố trí người thứ hai theo v6. `lsa-reviewer` phụ trách protocol; `lsa-reviewer-2` không tự tạo nhãn ở bất kỳ quy trình nào. Không được tuyên bố hai người chấm độc lập hoặc tính inter-annotator agreement nếu không có hai rater thật.
