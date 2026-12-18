# Rà soát G7 — query set và giao thức qrels

- **Ngày cập nhật:** 2026-12-18
- **Đề cương nền:** v6, giữ nguyên bản gốc.
- **Quyết định giao thức:** `AMEND`; áp dụng phụ lục `QREL-ONE-HUMAN-AUDIT-v1.0`.
- **Trạng thái gate:** G7 vẫn **OPEN/BLOCK chuyển G8** cho đến khi pool development, giao diện/mapping, gán nhãn của chủ dự án, audit và nghiệm thu hoàn tất.
- **Nhánh:** `main`; theo yêu cầu chủ dự án, commit trực tiếp, không tạo PR.

## Bằng chứng và quyết định đã có

- Chủ dự án đã duyệt nội dung 40 query hiện tại, gồm các bản sửa cuối của `DEV-L-03`, `DEV-P-03`, `TEST-P-04`. Bản khóa là [`queries_current_14_v1.csv`](../../queries/queries_current_14_v1.csv), `query_set_id=current_14_q40_v1`; thông tin duyệt và SHA-256 ở [manifest](../../queries/query_set_current_14_v1_manifest.json). Query text và metadata nguồn gốc không bị viết lại. Các trạng thái review/approval đã đồng bộ.
- Phân bổ là 10 development (`4 L/3 P/3 S`) và 30 test (`10 L/10 P/10 S`); tổng 27 `information_need_id`, không có nhu cầu qua split. Query set được biên tập thủ công, nên seed không áp dụng.
- Chủ dự án duyệt phương án B. Phụ lục chính thức [`QREL-ONE-HUMAN-AUDIT-v1.0`](../proposal/Phu_luc_giao_thuc_qrels_v1.0.md) điều chỉnh có chủ ý v6 §§6.2.2, 6.2.3 và ngân sách qrels §6.5. `Trangsiban27` là người gán nhãn duy nhất; `lsa-reviewer-2` chỉ audit read-only; `rel_rater2` trống; không tính/tuyên bố agreement; review log và change log tách biệt.
- Hướng dẫn vận hành chính thức: [G7-huong-dan-qrels-v1.0.md](../evidence/G7-huong-dan-qrels-v1.0.md). Các template chính thức chỉ có header, chưa có nhãn.
- RQ2, H1, metrics, ngưỡng kết luận, lựa chọn k trên development và quy tắc khóa test giữ nguyên. Không dùng test ranking để chọn k hoặc sửa query.
- Dữ liệu được xác nhận gồm đủ 14 CSV hiện tại trong phạm vi `current_14`; nguồn có thể được bổ sung sau nhưng cần scope/corpus version mới. Việc này không thay đổi query set đã khóa.

## Quyết định REV-G7

**AMEND giao thức; G7 chưa đóng.** Chấp nhận một người gán nhãn và audit read-only như phương án đã duyệt. Đây không phải hai annotator độc lập, không cho phép báo inter-annotator agreement, và hạn chế phải được công bố trong báo cáo. Giữ nguyên phần còn lại của v6.

Thứ tự tiếp tục:

1. Query set và giao thức đã được phê duyệt, khóa/ban hành.
2. Chỉ chạy retrieval trên 10 development query: baseline TF-IDF và `k ∈ {25,50,100,200}` nếu hợp lệ. Lưu run lineage và dùng Top-10 union chung theo DOI.
3. Tạo pool, màn hình chấm mù và bảng mapping `blind_item_id`. Không xuất dữ liệu pool hoặc mapping chứa DOI/title thô vào Git.
4. Báo số cặp query–DOI duy nhất và ngân sách theo số đếm thực tế; thời lượng chỉ ước lượng sau khi chủ dự án tự chấm một lô đầu tiên.
5. Chờ chủ dự án tự tạo nhãn; sau khi nhãn lưu mới giao `lsa-reviewer-2` audit read-only. G7 chỉ đóng khi có bằng chứng nghiệm thu.

Chưa chạy ranking test, chưa chọn k cuối, chưa tạo qrels thật và chưa có nhãn relevance. Đề xuất cũ được giữ làm lịch sử; trạng thái được cập nhật trong [CHANGELOG](../proposal/CHANGELOG.md). Phần đánh giá khả thi dựa vào title phrase vẫn chỉ là khảo sát ứng viên, không phải qrels.
