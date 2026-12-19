# Kiểm toán provenance của qrels

Đối chiếu [AMEND v1.0–v1.2](../proposal/CHANGELOG.md), frozen qrels, owner judgments, change log và review log ở cả hai split. Bảng ghi số đếm, còn nhãn cấp bản ghi và mapping được giữ local.

| Split | Số cặp | Phân bố nhãn | Phiên bản theo dòng | Lần sửa rel_final |
|---|---:|---|---|---:|
| development | 393 | 0=269, 1=61, 2=37, U=26 | v1.1: 3, v1.2: 390 | 16 |
| test | 585 | 0=428, 1=39, 2=62, U=56 | v1.2: 585 | 39 |

Tất cả dòng frozen khớp judgments, `rel_rater2` trống và `title_clean` là nguồn chứng cứ. Chỉ chủ dự án xuất hiện ở trường người gán nhãn. Tất cả lần sửa có old/new, actor, giờ và lý do, chuỗi phát lại từ rel_rater1 khớp rel_final. Review log chứa ID của `lsa-reviewer-2` và được lưu riêng. Manifest ghi audit không tạo/chỉnh nhãn hoặc truy cập ranking/mapping. Git ignore áp dụng cho qrels, judgments và mapping local. Không có inter-annotator agreement. Qrels test và mốc xác nhận muộn ghi ở [timeline](experiment_timeline.md).
