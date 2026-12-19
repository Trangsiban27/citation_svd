# Rà soát G10 — Metrics, độ nhạy và hiệu năng

> **Quyết định review độc lập: `KEEP` — duyệt có ghi chú (`APPROVE_WITH_NOTES`).** Các bảng kết quả và số đo hiệu năng đã được rà soát, các sai khác trước đó đã sửa. Không thay đổi phương pháp, metrics, ngưỡng hay kết quả.

## Thông tin review

- **Giai đoạn:** G10 — metrics, thống kê, độ nhạy, OOV và hiệu năng.
- **Ngày:** 2026-12-19.
- **Người chuẩn bị:** Codex; **chủ dự án:** Trangsiban27.
- **Reviewer:** `lsa-reviewer-2`; rà soát read-only, không chạy lại evaluator/benchmark và không tạo hoặc sửa nhãn.
- **Mức độc lập:** `limited`; reviewer từng audit read-only nhãn G9 và đã rà G9 trong cùng đợt.
- **Đề cương:** v6 và AMEND qrels đã phê duyệt; không thay RQ2, H1, metrics, ngưỡng hoặc quy tắc khóa test.
- **Evidence:** [G10 metrics và hiệu năng](../evidence/G10-metrics-performance-current-14-q40-v1.md).

## Phạm vi và căn cứ

Reviewer kiểm tra bảng A/A0/B/C1/C3/C4/D/D2/E, số mẫu và mẫu số, diễn giải H1, OOV/coverage, bộ nhớ, độ trễ, thời gian offline và provenance. Các sửa đã được xác nhận trong artifact hiện hành:

- Bổ sung unique-unigram coverage ở D2.
- So sánh bộ nhớ theo `array.nbytes`, tách riêng byte header của file `.npy`.
- Ghi rõ p50/p95 được tính trên 1.200 lượt đo mỗi hệ thống và báo thêm percentile của trung vị theo query.
- Tách tổng thời gian tham chiếu của E1_T0 (khoảng 700,940 giây) và E1_T1 (khoảng 701,505 giây).
- Ghi rõ CPU model cụ thể và cold-start chưa được đo.
- Nêu nguồn xác nhận phạm vi 14 CSV, giới hạn không có artifact gốc của giảng viên, và sai khác 39.765/39.800 chưa được giải quyết.

## Nhận định

- Các metric G9 được đối chiếu với evidence và qrels hash đã ratify sau khi có kết quả. Kết quả cần được mô tả là *owner-ratified after results*; qrels không đổi và việc xác nhận muộn không đòi hỏi tính lại.
- H1 không được hỗ trợ: chỉ có 7/30 query complete-case, CI của Δ nDCG không có cận dưới dương, các kịch bản U đều bất lợi cho LSA và độ trải vượt ngưỡng. Không có dấu hiệu tính sai được phát hiện.
- Lựa chọn `k=50` chỉ dựa trên hai query development complete-case, nên bất định lớn; cần giữ hạn chế này trong mọi diễn giải.
- OOV/coverage và vector khác 0 là chẩn đoán biểu diễn, không phải bằng chứng tài liệu liên quan.
- Parser gold bị bỏ qua theo chỉ dẫn chủ dự án; G1 chưa xác nhận độ chính xác title. Kết quả G10 chỉ mô tả corpus title được chọn từ phạm vi 14 CSV, không đại diện toàn bộ GIANT.
- CPU model và cold-start chưa đo; các số latency/RSS chỉ mô tả môi trường Docker và cách đo đã ghi trong evidence.

## Quyết định và ảnh hưởng

**`KEEP` — duyệt có ghi chú.** Không có lý do sửa phương pháp sau khi xem test. G10 được nghiệm thu về evidence và báo cáo số đo; cần giữ giới hạn mẫu, parser, phạm vi corpus và thời điểm ratification trong báo cáo cuối. Không tuyên bố LSA tốt hơn TF-IDF hoặc H1 được hỗ trợ.

Checklist REV-G10 được đánh dấu hoàn tất. G11/G12 và các giới hạn G1 còn lại vẫn theo checklist; kết quả G10 không tự đóng các giai đoạn đó.
