# Review nghiệm thu G12 — 2026-12-19

> **Kết quả:** `BLOCK` đóng G12 ở trạng thái hiện tại. Đây là kết luận review; chưa phải phê duyệt cuối của chủ dự án, không sửa đề cương hoặc phương pháp.

## Thông tin review

- **Reviewer:** `lsa-reviewer-2`, chỉ đọc; không sửa file, không tạo/chỉnh nhãn, không chạy Docker, ranking hoặc evaluator.
- **Mức độc lập:** `limited`, do reviewer đã có ngữ cảnh dự án và từng rà G7/G9/G10 cùng bản nháp G12.
- **Người ghi biên bản:** Codex, ghi lại kết quả review read-only của reviewer.
- **Phạm vi:** Đề cương v6, nhất là §5.2.4 và §§9–13; checklist G12; báo cáo dự thảo; phụ lục tái lập; G12 draft review; các quyết định chủ dự án đã ghi trong repo.
- **Tài liệu chính:** [đề cương v6](../proposal/De_cuong_de_xuat_nghien_cuu_LSA_GIANT_v6.md), [checklist](../proposal/Checklist_trien_khai_LSA_GIANT_v6_GitHub_Author_v2.md), [báo cáo](../../report/bao_cao_lsa_giant_v6_du_thao.md), [phụ lục](../../report/phu_luc_tai_lap_G12.md).
- **Phạm vi thực nghiệm:** Không chạy lại truy vấn, ranking hay metrics; không thay đổi query, qrels, nhãn, k, RQ2, H1 hoặc ngưỡng.

## Kết quả đối chiếu

1. **RPT-07 — chưa đạt.** Theo chỉ dẫn chủ dự án, chưa tạo parser gold và chưa đo accuracy/CI. Đây là ngoại lệ so với đề cương v6 (§5.2.4, §9, §10, §11), nơi chất lượng parser được nêu là yêu cầu. Báo cáo cần giữ RQ1 mở và giới hạn kết luận vào corpus title đã trích; không xem title là đã được kiểm định độc lập.
2. **RPT-13 — một phần.** Manifest, config, hashes và lệnh đã được ghi. Corpus/index/model, rankings, qrels và mapping vẫn local; hash không cấp quyền truy cập hay giúp người clone sạch khôi phục artifact. Không đưa qrels/mapping/nhãn vào Git.
3. **RPT-14 — chủ dự án yêu cầu bỏ qua; chưa nghiệm thu.** Không có lượt replay độc lập. Checklist, báo cáo và phụ lục hiện ghi nhất quán rằng khả năng tái lập độc lập chưa được xác minh. Không gọi đây là kết quả đã tái lập.
4. **G11 — tạm hoãn.** Chưa phải quyết định `SKIP_OPTIONAL`; các mở rộng chưa chạy và không ảnh hưởng đến kết quả E1 đã khóa.
5. **Cách mô tả reviewer.** Dùng `reviewer, independence=limited`; không mô tả review này là hoàn toàn độc lập.

Không phát hiện sai lệch phương pháp hoặc kết quả mới trong phạm vi tài liệu được rà. Những thiếu sót trên là giới hạn đã công bố, không phải căn cứ để đánh dấu các yêu cầu tương ứng hoàn thành.

## Quyết định

**`BLOCK` đóng G12 hiện tại.** Tại thời điểm review, giữ báo cáo ở trạng thái dự thảo. RPT-07 chưa có parser gold; RPT-13 chưa bàn giao đầy đủ artifact; RPT-14 được chủ dự án yêu cầu bỏ qua nên chưa xác minh tái lập độc lập. Không thay đổi RQ2, H1, metrics, ngưỡng, query set, qrels, nhãn hay kết quả. Không tự sửa phiên bản đề cương.

Muốn xem xét lại gate, chủ dự án cần quyết định cách chấp nhận các ngoại lệ RPT-07/RPT-14 và giới hạn artifact của RPT-13; nếu sau này yêu cầu thay đổi phương pháp, phải lập AMEND và changelog riêng trước khi thực hiện.

## Cập nhật sau review

Ngày 19/12/2026, chủ dự án chọn chuẩn bị **bản nộp cuối có giới hạn**, công khai các mục chưa đạt và không tuyên bố G12 `PASS`. [Bản nộp](../../report/bao_cao_lsa_giant_v6_ban_nop.md) đã được tạo riêng; quyết định này không thay đổi kết luận review `BLOCK`, không đóng các checkbox còn thiếu và không sửa phương pháp hoặc kết quả.

## Cập nhật hậu kiểm theo checklist v2.1

Hậu kiểm nội bộ đối chiếu 89 artifact, xác minh 30/30 mẫu DOI từ index cuối về bản ghi CSV và tái tính metrics từ qrels/rankings gốc. Kết quả metrics khớp bản Docker đã khóa. Có thêm bảng đối chiếu yêu cầu Bài 1.6 và manifest công bố. [Snapshot](../evidence/posttest_original_snapshot.md) · [Lineage](../evidence/index_lineage_audit.md) · [Metrics](../evidence/metric_reproduction.md) · [Bằng chứng nộp bài](../evidence/assignment_evidence_map.md).

Quyết định G12 tiếp tục là `BLOCK`. Chưa có parser gold, bàn giao những tệp bị hạn chế chưa đầy đủ và RPT-14 vẫn bỏ qua theo chỉ đạo. Đây là hậu kiểm nội bộ từ artifact cố định, không phải lượt tái lập độc lập. Không đổi kết luận H1 hay giao thức E1.
