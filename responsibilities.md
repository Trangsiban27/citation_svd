# Phân công và kiểm tra chéo

Các vai trò agent dưới đây dùng theo quy tắc trong thư mục `../agents/`. Đây là phân công công việc dự kiến; không được hiểu là đã có người thật được chỉ định cho các thao tác cần đánh giá độc lập.

| Trách nhiệm | Thực hiện dự kiến | Kiểm tra chéo | Tình trạng cần xác nhận |
|---|---|---|---|
| Data steward: phạm vi, manifest, CSV, DOI và lineage | `lsa-builder` | `lsa-tester`, `lsa-reviewer`, `lsa-reviewer-2` | Chủ dự án xác nhận dùng đủ 14 CSV hiện có (`current_14`); `lsa-builder` lập manifest/audit, chủ dự án xác nhận phạm vi |
| Parser và QA | `lsa-builder` triển khai parser; chủ dự án tạo nhãn parser ban đầu | `lsa-tester` kiểm tra tính toán; `lsa-reviewer-2` chỉ review nhãn đã có | Chủ dự án xác nhận tự tạo nhãn ban đầu; không tìm annotator con người thứ hai. Đây là sai khác so với yêu cầu hai người trong v6. |
| Thuật toán TF-IDF/SVD/retrieval | `lsa-builder` | `lsa-tester`, `lsa-reviewer`, `lsa-reviewer-2` | Người chịu trách nhiệm chính thức chưa xác nhận |
| Query set, qrels và đánh giá | `lsa-reviewer` soạn protocol; chủ dự án tạo nhãn qrels ban đầu; `lsa-reviewer-2` chỉ review nhãn đã có, không tự tạo nhãn | `lsa-tester` kiểm tra tính toán | Chủ dự án bỏ qua annotator con người thứ hai; đây là sai khác so với v6, không thể báo inter-annotator agreement hay gọi là hai người chấm độc lập. Nhãn qrels phải blind, không hiển thị model/rank/cosine. |
| Báo cáo và nghiệm thu | `lsa-docs` | `lsa-reviewer`, `lsa-reviewer-2`, `lsa-tester` cung cấp bằng chứng | Người nộp/reviewer con người chưa xác nhận |
| Nhật ký, quyết định và bằng chứng | `lsa-history` | `lsa-reviewer` và `lsa-reviewer-2` khi liên quan phương pháp | Áp dụng theo từng task |

**G0-03:** chủ dự án là người tạo nhãn ban đầu cho parser gold và qrels; `lsa-reviewer` phụ trách protocol; `lsa-reviewer-2` chỉ review nhãn đã có, không tự tạo nhãn. Chủ dự án chỉ đạo không tìm annotator con người thứ hai. Đây là sai khác có chủ đích so với v6, vốn yêu cầu hai người gán nhãn độc lập. Không được tuyên bố có hai người chấm hoặc tính inter-annotator agreement.
