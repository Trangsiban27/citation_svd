# Rà soát G9 — Pool A test và qrels

> **Quyết định review độc lập: `KEEP` — duyệt có ghi chú (`APPROVE_WITH_NOTES`).** Các artifact qrels và metrics nhất quán về kỹ thuật. Ghi chú dưới đây giới hạn cách diễn giải và không thay đổi ranking, qrels, nhãn, metrics hay giả thuyết.

## Thông tin review

- **Giai đoạn:** G9 — test E1, pooling, qrels và trạng thái truy vấn.
- **Ngày:** 2026-12-19.
- **Người chuẩn bị:** Codex; **chủ dự án:** Trangsiban27.
- **Reviewer:** `lsa-reviewer-2`; chỉ rà soát read-only, không tạo/sửa nhãn hoặc qrels.
- **Mức độc lập:** `limited`; reviewer từng audit read-only các nhãn G9 trước lượt rà soát này. Không coi đây là đánh giá độc lập hoàn toàn mới.
- **Đề cương:** v6, cùng phụ lục giao thức qrels đã được AMEND trước khi chạy test. Không sửa RQ2, H1, metrics hay ngưỡng.
- **Cấu hình khóa:** `E1_current_14_q40_v1_k50_lock_v1_1`, SHA-256 `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57`.
- **Hash qrels được duyệt:** `ebe552fe29c7e8ac04626c6516ce28fa7ef377a671bb6e2f239a0b334921aa34`.

## Phạm vi và căn cứ

Reviewer đối chiếu phụ lục qrels v1.0, CHANGELOG, G7 protocol amendment, G8 lock, G9 evidence, script và metrics summary cùng các hash đầu vào. Phụ lục `QREL-ONE-HUMAN-AUDIT-v1.0` được phê duyệt trước ranking test; giao thức một người gán nhãn và audit read-only là AMEND có chủ ý so với v6, không được mô tả như hai người chấm độc lập.

Xác nhận tường minh của chủ dự án “Xác nhận đúng hash này” được nhận lúc `2026-12-19T04:30:27Z`, sau metrics summary tạo lúc `2026-12-19T01:06:10.591426Z`. Biên nhận bổ sung có SHA-256 `e3868ca84b47548c24eeda9db8051ecf2c748c235eb1aa269cb890a53faf7a0c`. Xác nhận này ratify đúng artifact sau khi có kết quả; không ghi lùi ngày và không được diễn đạt thành phê duyệt tường minh trước metrics. Qrels không đổi nên không cần tính lại metrics.

## Kết quả kiểm tra

- 30 query test, 600 dòng Top-10 và 585 cặp qrels khớp pool đã đóng băng. Qrels có 428 nhãn `0`, 39 `1`, 62 `2`, 56 `U`; `rel_rater2` để trống. Không có nhãn được tạo hoặc sửa trong lượt review.
- Reviewer kiểm tra hash config, qrels, rankings, eligibility và summary; không phát hiện sai lệch tính toán hoặc dấu hiệu dùng test để chọn `k`, thay query hay đổi ngưỡng.
- Eligibility: 7/30 `complete_case`, 23/30 `unresolved_u`, 0 `missing_label`, 0 `empty_pool`. H1 không được hỗ trợ theo ngưỡng đã đăng ký; đây là kết quả nghiên cứu, không phải lỗi tính toán.
- Parser gold đã được chủ dự án yêu cầu bỏ qua. Vì vậy G1 vẫn chưa xác nhận chất lượng trích xuất title; G9 chỉ kết luận về corpus title đã chọn và không chứng minh toàn bộ title đúng.
- Phạm vi 14 CSV là xác nhận của chủ dự án rằng đây là các file giảng viên giao; bản chỉ dẫn gốc của giảng viên không có trong repo. Kết quả không đại diện toàn bộ GIANT.
- Chênh lệch sơ bộ 39.765 DOI có title trong v6 so với 39.800 trong corpus hiện hành được công khai nhưng chưa giải thích đầy đủ. Số liệu trong lock, corpus và metrics hiện hành nhất quán.

## Quyết định và ảnh hưởng

**`KEEP` — duyệt có ghi chú.** Không cần AMEND thêm phương pháp sau khi xem test. G9 được nghiệm thu về tính nhất quán kỹ thuật, với điều kiện báo cáo ghi rõ đây là kết quả *owner-ratified after results* và giữ các giới hạn trên. Không tuyên bố H1 được hỗ trợ, không tuyên bố có agreement, và không khái quát ngoài corpus/query/pool/qrels này.

Ghi nhận lượt rà soát trong checklist là hoàn tất. Các giới hạn parser G1, provenance phạm vi dữ liệu và sai khác 39.765/39.800 tiếp tục mở cho giai đoạn tương ứng; chúng không làm thay đổi kết quả metrics G9 đã đối chiếu.

## Khóa test và provenance

- Qrels: 585 cặp; SHA-256 `ebe552fe29c7e8ac04626c6516ce28fa7ef377a671bb6e2f239a0b334921aa34`.
- Owner ratification receipt: SHA-256 `e3868ca84b47548c24eeda9db8051ecf2c748c235eb1aa269cb890a53faf7a0c`; giữ local trong `data_processed/`, không commit qrels hay dữ liệu cấp DOI.
- Metrics summary local: `data_processed/g9_test_pool_current_14_q40_v1/final_metrics_docker/test_metrics_summary.json`, SHA-256 `2b9566948c397106d6936519572d2206b288c2e4f373507632297f515d56ca26`.
- Không sửa ranking, qrels, labels, lock, metrics, RQ2, H1 hoặc ngưỡng trong lượt review này.
