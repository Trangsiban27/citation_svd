# Rà soát G7 — query set và giao thức qrels

- **Ngày cập nhật:** 2026-12-18
- **Đề cương nền:** v6, giữ nguyên bản gốc.
- **Quyết định giao thức:** `AMEND`; hiện áp dụng `QREL-ONE-HUMAN-AUDIT-v1.1` (cập nhật form theo yêu cầu chủ dự án).
- **Trạng thái gate:** G7 vẫn **OPEN/BLOCK chuyển G8**; pool và giao diện/mapping đã sẵn sàng, còn chờ owner labeling, audit read-only và nghiệm thu.
- **Nhánh:** `main`; theo yêu cầu chủ dự án, commit trực tiếp, không tạo PR.

## Bằng chứng và quyết định đã có

- Chủ dự án đã duyệt nội dung 40 query hiện tại, gồm các bản sửa cuối của `DEV-L-03`, `DEV-P-03`, `TEST-P-04`. Bản khóa là [`queries_current_14_v1.csv`](../../queries/queries_current_14_v1.csv), `query_set_id=current_14_q40_v1`; thông tin duyệt và SHA-256 ở [manifest](../../queries/query_set_current_14_v1_manifest.json). Query text và metadata nguồn gốc không bị viết lại. Các trạng thái review/approval đã đồng bộ.
- Phân bổ là 10 development (`4 L/3 P/3 S`) và 30 test (`10 L/10 P/10 S`); tổng 27 `information_need_id`, không có nhu cầu qua split. Query set được biên tập thủ công, nên seed không áp dụng.
- Chủ dự án duyệt phương án B; các phụ lục [`v1.0`](../proposal/Phu_luc_giao_thuc_qrels_v1.0.md) và [`v1.1`](../proposal/Phu_luc_giao_thuc_qrels_v1.1.md) điều chỉnh có chủ ý v6 §§6.2.2, 6.2.3 và ngân sách qrels §6.5. `Trangsiban27` là người gán nhãn duy nhất; `lsa-reviewer-2` chỉ audit read-only; `rel_rater2` trống; không tính/tuyên bố agreement; review log và change log tách biệt. v1.1 bỏ rationale tự do từng nhãn nhưng giữ lý do bắt buộc cho mọi lần sửa `rel_final`.
- Hướng dẫn vận hành chính thức: [G7-huong-dan-qrels-v1.1.md](../evidence/G7-huong-dan-qrels-v1.1.md). Template v1.1 chỉ có header, chưa có nhãn. Không lưu lý do tự do cho nhãn ban đầu; báo cáo phải nêu giới hạn giảm khả năng truy lại lập luận từng dòng.
- Đã chạy development với baseline TF-IDF và LSA `k=25,50,100,200`; hợp Top-10 theo DOI thành pool `POOL_DEV_current_14_q40_v1_tfidf_lsa_k25_50_100_200_top10`. Pool có 393 cặp query–DOI duy nhất (500 dòng nguồn trước gộp), cả 10 query đều có ứng viên. Rank/DOI/title giữ cục bộ trong `data_processed/`; không đưa artifact cấp bản ghi vào Git. Chi tiết tại [bằng chứng pool và ngân sách](../evidence/G7-dev-pool-current-14-q40-v1.md).
- Đã xuất 393 `blind_item_id`, bảng chấm mù và mapping riêng; giao diện local chỉ mount file UI và thư mục annotation, không thấy đường dẫn mapping; API không trả DOI, query ID, rank hoặc model. `owner_judgments.csv` chưa tồn tại; chưa có nhãn hoặc qrels thật.
- Theo yêu cầu mới của chủ dự án, form qrels bỏ ô nhập chứng cứ/rationale cho nhãn ban đầu; áp dụng phụ lục `QREL-ONE-HUMAN-AUDIT-v1.1`. Lý do sửa `rel_final` vẫn bắt buộc và được lưu append-only. Hạn chế không có rationale từng dòng được ghi rõ.
- RQ2, H1, metrics, ngưỡng kết luận, lựa chọn k trên development và quy tắc khóa test giữ nguyên. Không dùng test ranking để chọn k hoặc sửa query.
- Dữ liệu được xác nhận gồm đủ 14 CSV hiện tại trong phạm vi `current_14`; nguồn có thể được bổ sung sau nhưng cần scope/corpus version mới. Việc này không thay đổi query set đã khóa.

## Quyết định REV-G7

**AMEND giao thức; G7 chưa đóng.** Chấp nhận một người gán nhãn và audit read-only như phương án đã duyệt. Đây không phải hai annotator độc lập, không cho phép báo inter-annotator agreement, và hạn chế phải được công bố trong báo cáo. Giữ nguyên phần còn lại của v6.

Các bước đã hoàn thành và việc còn lại:

1. Hoàn tất và khóa query set; ban hành AMEND `QREL-ONE-HUMAN-AUDIT-v1.1`.
2. Chạy 10 development query trên baseline TF-IDF và LSA `k ∈ {25,50,100,200}`; tạo pool chung 393 cặp DOI.
3. Xuất screen/mapping mù và khởi chạy giao diện local `http://127.0.0.1:8766`.
4. Chủ dự án tự chấm 393 cặp. Thời lượng dự trù theo kịch bản ở evidence; thay bằng trung vị thực đo sau lô đầu tiên.
5. Sau khi judgments được lưu, `lsa-reviewer-2` audit read-only; hoàn thành change/review logs và bằng chứng nghiệm thu. G7 chỉ đóng sau bước này.

Chưa chạy ranking test, chưa chọn k cuối, chưa tạo qrels thật và chưa có nhãn relevance. Đề xuất cũ được giữ làm lịch sử; trạng thái được cập nhật trong [CHANGELOG](../proposal/CHANGELOG.md). Phần đánh giá khả thi dựa vào title phrase vẫn chỉ là khảo sát ứng viên, không phải qrels.
