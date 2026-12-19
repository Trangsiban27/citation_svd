# Review bản dự thảo G12 — 2026-12-19

> **Kết quả:** `AMEND_DRAFT` — bản dự thảo phù hợp để tiếp tục hoàn thiện; **không phải** quyết định nghiệm thu cuối G12 và không phải AMEND phương pháp/đề cương.

## Thông tin

- **Tài liệu:** [`report/bao_cao_lsa_giant_v6_du_thao.md`](../../report/bao_cao_lsa_giant_v6_du_thao.md).
- **Reviewer:** `lsa-reviewer-2`; rà soát read-only, không sửa file, không tạo/sửa relevance labels, không chạy evaluator hoặc ranking.
- **Mức độc lập:** `limited`, do reviewer đã có ngữ cảnh dự án và từng rà G7/G9/G10.
- **Phạm vi:** checklist G12, toy TF-IDF/SVD, số liệu G10, Top-5 DEV-L-01 và nguồn DOI/SJR.

## Kết quả kiểm tra

- RPT-01–06 có nội dung dự thảo; ví dụ TF-IDF và SVD đối chiếu khớp G4–G5. Các ma trận SVD U/V trực chuẩn trong sai số làm tròn; A₁/A₂, năng lượng giữ lại và sai số khớp.
- DOI, title và cosine Top-5 của DEV-L-01 khớp `data_processed/g7_dev_pool_current_14_q40_v1/rankings.csv` khi chuẩn hóa title và làm tròn điểm 4 chữ số.
- RPT-08–12 có nội dung dự thảo; metrics, OOV, chi phí, mẫu số, cách diễn giải H1 và trạng thái ratification khớp evidence G9/G10. Nguồn DOI/SJR 2025 đã đối chiếu; reviewer không phát hiện sai liên kết trong phạm vi đã đọc.
- Không phát hiện lỗi P0 về toán hoặc số liệu trong phần đã kiểm tra.

## Việc còn mở

- **RPT-07:** chưa có parser gold hoặc độ chính xác/CI; báo cáo đã ghi rõ là chưa đo và giữ RQ1 mở.
- **RPT-13:** mới dẫn một phần artifact/hash; qrels, mapping và outputs cấp DOI giữ local theo quy tắc dự án. Báo cáo đã bổ sung đường dẫn/hash ranking development Top-5 và manifest liên quan.
- **RPT-14:** chưa có người khác chạy lại từ môi trường sạch; reviewer không chạy evaluator/ranking.
- **REV-G12-01/02:** chỉ hoàn tất sau khi báo cáo và phụ lục đạt trạng thái cuối; chưa đánh dấu checklist.

## Quyết định

**`AMEND_DRAFT` — tiếp tục sửa bản dự thảo; giữ G12 mở.** Không thay đổi RQ2, H1, metrics, ngưỡng, qrels hoặc kết quả. RPT-07 là giới hạn đã công bố; RPT-14 và review G12 cuối là điều kiện nghiệm thu còn thiếu. Independence của review có giới hạn như đã nêu; đây không phải review hoàn toàn độc lập mới.

## Cập nhật sau lượt review

Sau review trên, chủ repo bổ sung [phụ lục tái lập G12](../../report/phu_luc_tai_lap_G12.md), bảng hash/đường dẫn cho artifact local và lệnh chạy lại query; `scripts/generate_toy_math.py` được bổ sung đầu ra ma trận U/Σ/Vᵀ. Reviewer đã rà riêng các cập nhật này theo phần ghi nhận bên dưới. Chúng không tự hoàn tất RPT-13 hoặc RPT-14.

### Lượt rà phần phụ lục và script

- **Reviewer:** `lsa-reviewer-2`, read-only; independence vẫn `limited` như trên.
- **Kết quả:** 33 SHA-256 trong phụ lục được tính lại và đều khớp; các link nội bộ trỏ tới file hiện có; các cờ CLI/path khớp `compose.yaml`; ba trường output toy trỏ tới `U`, `diag(Σ)` và `Vᵀ` từ `np.linalg.svd`.
- Reviewer xác nhận artifact LSA k=50 được dùng cho ví dụ DEV-L-01 trùng byte với artifact development k=50. Không chạy query/Docker, nên cosine tolerance trong hướng dẫn chưa được thực nghiệm ở lượt này.
- **RPT-13:** tiến bộ nhưng vẫn một phần: parser gold chưa có; processed index/model, ranking, qrels và mapping vẫn local, nên hash không làm artifact truy cập được cho người clone sạch.
- **RPT-14:** vẫn mở; chưa có người khác chạy lại từ môi trường sạch.
- **Quyết định:** giữ `AMEND_DRAFT`, không đóng G12 và không thay đổi phương pháp, qrels, nhãn hoặc kết quả.
