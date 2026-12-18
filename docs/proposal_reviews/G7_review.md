# Rà soát G7 — query set và giao thức qrels

- **Ngày cập nhật:** 2026-12-18
- **Đề cương nền:** v6, giữ nguyên bản gốc.
- **Quyết định giao thức:** `AMEND`; hiện áp dụng `QREL-ONE-HUMAN-AUDIT-v1.2` (thêm dịch title tùy chọn theo yêu cầu chủ dự án; title gốc vẫn là căn cứ).
- **Trạng thái gate:** G7 đã **PASS để chuyển G8**; 393 nhãn đã qua audit read-only, cả 20 outcome bị gắn cờ có owner action, qrels được chủ dự án duyệt và đóng băng. G8 chỉ được dùng development để chọn k; chưa dùng test.
- **Nhánh:** `main`; theo yêu cầu chủ dự án, commit trực tiếp, không tạo PR.

## Bằng chứng và quyết định đã có

- Chủ dự án đã duyệt nội dung 40 query hiện tại, gồm các bản sửa cuối của `DEV-L-03`, `DEV-P-03`, `TEST-P-04`. Bản khóa là [`queries_current_14_v1.csv`](../../queries/queries_current_14_v1.csv), `query_set_id=current_14_q40_v1`; thông tin duyệt và SHA-256 ở [manifest](../../queries/query_set_current_14_v1_manifest.json). Query text và metadata nguồn gốc không bị viết lại. Các trạng thái review/approval đã đồng bộ.
- Phân bổ là 10 development (`4 L/3 P/3 S`) và 30 test (`10 L/10 P/10 S`); tổng 27 `information_need_id`, không có nhu cầu qua split. Query set được biên tập thủ công, nên seed không áp dụng.
- Chủ dự án duyệt phương án B; các phụ lục [`v1.0`](../proposal/Phu_luc_giao_thuc_qrels_v1.0.md), [`v1.1`](../proposal/Phu_luc_giao_thuc_qrels_v1.1.md) và [`v1.2`](../proposal/Phu_luc_giao_thuc_qrels_v1.2.md) điều chỉnh có chủ ý v6 §§6.2.2, 6.2.3 và ngân sách qrels §6.5. `Trangsiban27` là người gán nhãn duy nhất; `lsa-reviewer-2` chỉ audit read-only; `rel_rater2` trống; không tính/tuyên bố agreement; review log và change log tách biệt. v1.1 bỏ rationale tự do từng nhãn nhưng giữ lý do bắt buộc cho mọi lần sửa `rel_final`. v1.2 thêm trợ giúp dịch title tùy chọn; chỉ gửi title đang xem sau thao tác bấm, title gốc mới là căn cứ.
- Hướng dẫn vận hành hiện hành: [G7-huong-dan-qrels-v1.2.md](../evidence/G7-huong-dan-qrels-v1.2.md). Không lưu lý do tự do cho nhãn ban đầu; báo cáo phải nêu giới hạn giảm khả năng truy lại lập luận từng dòng. Bản dịch không được ghi vào qrels hoặc dùng làm chứng cứ.
- Đã chạy development với baseline TF-IDF và LSA `k=25,50,100,200`; hợp Top-10 theo DOI thành pool `POOL_DEV_current_14_q40_v1_tfidf_lsa_k25_50_100_200_top10`. Pool có 393 cặp query–DOI duy nhất (500 dòng nguồn trước gộp), cả 10 query đều có ứng viên. Rank/DOI/title giữ cục bộ trong `data_processed/`; không đưa artifact cấp bản ghi vào Git. Chi tiết tại [bằng chứng pool và ngân sách](../evidence/G7-dev-pool-current-14-q40-v1.md).
- Đã xuất 393 `blind_item_id`, bảng chấm mù và mapping riêng; giao diện local chỉ mount file UI và thư mục annotation, không thấy đường dẫn mapping; API không trả DOI, query ID, rank hoặc model. `owner_judgments.csv` hiện có 393/393 nhãn; không thiếu/trùng mã, nhãn hợp lệ, `rel_rater2` trống và `evidence_source=title_clean`. Không có giá trị nhãn nào được tạo hoặc sửa bởi audit.
- `lsa-reviewer-2` hoàn tất audit read-only trên đủ 393 cặp theo query, information need, title gốc và rubric; kết quả ban đầu: 373 `no_issue`, 11 `owner_review_needed`, 9 `insufficient_evidence`. Chủ dự án đã đổi nhãn vị trí 22 từ `0` sang `U`; lý do và old/new được ghi trong change log. Chủ dự án xác nhận giữ nguyên nhãn ở vị trí 187, 190, 218, 222 và 258. Theo chỉ dẫn tiếp theo, vị trí 307, 315 và 379 đổi từ `0` sang `U` do title không đủ ngữ cảnh; từng lý do và old/new đều được ghi trong change log. Cả 20/20 outcome bị gắn cờ đã có owner action: 15 thay đổi nhãn có change event và 5 xác nhận giữ nguyên. Review log, change log và manifest nằm cục bộ trong `data_processed/g7_dev_pool_current_14_q40_v1/owner_annotation/`; không commit dòng nhãn/ghi chú. `independence=limited`: reviewer có ngữ cảnh dự án/pilot trước đó nhưng chưa xem judgments trước audit này. Audit không phải lượt chấm độc lập và không tạo nhãn thứ hai.
- Qrels development đã được chủ dự án duyệt và đóng băng: 393/393 cặp query–DOI duy nhất, nhãn hợp lệ, `rel_rater2` trống, change log nối tiếp với nhãn cuối. Tệp chính thức giữ local: `data_processed/g7_dev_pool_current_14_q40_v1/qrels_frozen/qrels_dev_current_14_q40_v1_2026-12-18.csv`; SHA-256 `f9baf838c2b025103f492ee5a2ed69f283bb0c73d8a4b16e270c02e6e5360720`. Bản nháp được giữ làm provenance với SHA-256 `61d41b38836a8c140a654e86646bee49be1408782733b34843a8535d78cfe7a7`. Manifest ghi `approved_by=Trangsiban27`, `status=approved_frozen`; không đưa DOI/qrels cấp bản ghi lên Git. Có 26 nhãn `U`: 8/10 dev query `unresolved_u`, 2/10 `complete_case` (cả hai thuộc nhóm S). Ba dòng ghi protocol v1.1 được giữ nguyên provenance; 390 dòng là v1.2.
- Theo yêu cầu của chủ dự án, form qrels bỏ ô nhập chứng cứ/rationale cho nhãn ban đầu; áp dụng phụ lục `QREL-ONE-HUMAN-AUDIT-v1.1`. Lý do sửa `rel_final` vẫn bắt buộc và được lưu append-only. Hạn chế không có rationale từng dòng được ghi rõ.
- Theo yêu cầu tiếp theo, áp dụng `QREL-ONE-HUMAN-AUDIT-v1.2`: nút dịch title tùy chọn qua MyMemory, chỉ gửi title hiện tại sau khi bấm; dịch vụ lưu segment dài hạn và có thể chia sẻ với đối tác dịch máy. Bản dịch chỉ hỗ trợ đọc, title tiếng Anh gốc vẫn là căn cứ duy nhất. Không đổi schema nhãn, giao thức chứng cứ, người gán nhãn/audit, RQ2/H1/metrics hay khóa test.
- RQ2, H1, metrics, ngưỡng kết luận, lựa chọn k trên development và quy tắc khóa test giữ nguyên. G8 đã chọn và khóa `k=50` trên development; xem [biên bản G8](G8_review.md). Không dùng test ranking để chọn k hoặc sửa query.
- Dữ liệu được xác nhận gồm đủ 14 CSV hiện tại trong phạm vi `current_14`; nguồn có thể được bổ sung sau nhưng cần scope/corpus version mới. Việc này không thay đổi query set đã khóa.

## Quyết định REV-G7

**AMEND giao thức; G7 đã PASS.** Chấp nhận một người gán nhãn và audit read-only như phương án đã duyệt. Đây không phải hai annotator độc lập, không cho phép báo inter-annotator agreement, và hạn chế phải được công bố trong báo cáo. Giữ nguyên phần còn lại của v6.

Các bước đã hoàn thành và việc còn lại:

1. Hoàn tất và khóa query set; ban hành AMEND `QREL-ONE-HUMAN-AUDIT-v1.2`.
2. Chạy 10 development query trên baseline TF-IDF và LSA `k ∈ {25,50,100,200}`; tạo pool chung 393 cặp DOI.
3. Xuất screen/mapping mù và khởi chạy giao diện local `http://127.0.0.1:8766`.
4. Chủ dự án đã gán nhãn đủ 393 cặp. Hiện có 26 nhãn `U`; xử lý theo kịch bản đã đăng ký khi tính metrics.
5. `lsa-reviewer-2` đã audit read-only. Review log ghi 20 owner action: 15 thay đổi nhãn có change event và 5 xác nhận giữ nguyên. Nhận xét audit không được chuyển thành nhãn.
6. Chủ dự án đã duyệt và đóng băng qrels v`qrels_dev_current_14_q40_v1_2026-12-18`; manifest nối với đúng hash bản nháp được duyệt. Kiểm tra đủ 393 cặp, DOI/query khớp, nhãn hợp lệ và provenance.

Tại thời điểm đóng băng qrels, metrics chưa được tính và test chưa chạy. Sau đó G8 đã tính nDCG development theo cùng hai query complete-case, chọn và khóa `k=50`, có độ nhạy U và leave-one-query-out; chi tiết ở [biên bản G8](G8_review.md). Test chưa chạy. Đề xuất cũ được giữ làm lịch sử; trạng thái giao thức được cập nhật trong [CHANGELOG](../proposal/CHANGELOG.md). Phần đánh giá khả thi dựa vào title phrase vẫn chỉ là khảo sát ứng viên, không phải qrels.
