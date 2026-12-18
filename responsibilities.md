# Phân công và kiểm tra chéo

Các vai trò agent dưới đây dùng theo quy tắc trong thư mục `../agents/`. Đây là phân công công việc dự kiến; không được hiểu là đã có người thật được chỉ định cho các thao tác cần đánh giá độc lập.

| Trách nhiệm | Thực hiện dự kiến | Kiểm tra chéo | Tình trạng cần xác nhận |
|---|---|---|---|
| Data steward: phạm vi, manifest, CSV, DOI và lineage | `lsa-builder` | `lsa-tester`, `lsa-reviewer`, `lsa-reviewer-2` | Chủ dự án xác nhận dùng đủ 14 CSV hiện có (`current_14`); `lsa-builder` lập manifest/audit, chủ dự án xác nhận phạm vi |
| Parser và QA | `lsa-builder` triển khai parser; chủ dự án tạo nhãn parser ban đầu | `lsa-tester` kiểm tra tính toán; `lsa-reviewer-2` chỉ review nhãn đã có | Chủ dự án xác nhận tự tạo nhãn ban đầu; không tìm annotator con người thứ hai. Đây là sai khác so với yêu cầu hai người trong v6. |
| Thuật toán TF-IDF/SVD/retrieval | `lsa-builder` | `lsa-tester`, `lsa-reviewer`, `lsa-reviewer-2` | Người chịu trách nhiệm chính thức chưa xác nhận |
| Query set, qrels và đánh giá | Chủ dự án (`Trangsiban27`) là người gán nhãn duy nhất theo `QREL-ONE-HUMAN-AUDIT-v1.2`; `lsa-reviewer-2` chỉ audit read-only nhãn đã lưu. | `lsa-tester` kiểm tra tính toán; `lsa-reviewer-2` kiểm tra quy tắc/title và ghi review log riêng | Phương án B được AMEND; `rel_rater2` luôn trống, không tính agreement. Form không lưu rationale từng nhãn ban đầu; audit so sánh nhãn với query/need/title gốc. Dịch title là tùy chọn qua MyMemory khi bấm nút; bản dịch không phải căn cứ và không lưu vào qrels. Mọi sửa `rel_final` vẫn có lý do trong change log append-only. 393/393 nhãn đã được gán và audit; 11 owner action đã ghi, 9 outcome còn chờ xác nhận. G7 vẫn mở chờ owner action, qrels export và nghiệm thu. Chấm mù title-only; không hiện model/rank/cosine. |
| Báo cáo và nghiệm thu | `lsa-docs` | `lsa-reviewer`, `lsa-reviewer-2`, `lsa-tester` cung cấp bằng chứng | Người nộp/reviewer con người chưa xác nhận |
| Nhật ký, quyết định và bằng chứng | `lsa-history` | `lsa-reviewer` và `lsa-reviewer-2` khi liên quan phương pháp | Áp dụng theo từng task |

**G0-03:** với parser gold G2, chủ dự án tạo nhãn ban đầu và `lsa-reviewer-2` chỉ review nhãn đã có. Với qrels G7, chủ dự án đã duyệt AMEND `QREL-ONE-HUMAN-AUDIT-v1.2`: chỉ chủ dự án tạo nhãn; `lsa-reviewer-2` audit read-only; không ghi nhãn thứ hai, không tính inter-annotator agreement. Form không có rationale tự do từng dòng; thay đổi `rel_final` vẫn phải có lý do. Có nút dịch title qua MyMemory theo lựa chọn của chủ dự án; chỉ title đang xem được gửi khi bấm và title gốc vẫn là căn cứ. Qrels đã được audit; 9 outcome cần chủ dự án xác nhận trước khi xuất/khóa qrels. `lsa-reviewer` phụ trách rà soát phương pháp.
