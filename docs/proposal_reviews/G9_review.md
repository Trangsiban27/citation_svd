# Rà soát G9 — Pool A test và qrels

> **Bản dự thảo, chưa được reviewer độc lập xác nhận.** Không dùng bản ghi này để tuyên bố Gate G9 đã đóng.

## Thông tin

- **Giai đoạn:** G9 — test E1, pooling, qrels và trạng thái truy vấn.
- **Ngày:** 2026-12-19.
- **Người chuẩn bị:** Codex; **chủ dự án:** Trangsiban27.
- **Reviewer độc lập:** Chưa thực hiện.
- **Đề cương nền:** v6; không sửa RQ2, H1, metrics hay ngưỡng.
- **Cấu hình đã khóa:** `E1_current_14_q40_v1_k50_lock_v1_1`, SHA-256 `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57`.
- **Issue/PR:** Không có; thay đổi được push trực tiếp lên `main` theo chỉ dẫn chủ dự án.

## Đầu ra và bằng chứng

- Ranking test bất biến: 30 query L/P/S, 600 dòng Top-10 cho `E1_T0` và `E1_T1_k50`; Pool A có 585 cặp query–DOI, đủ cả 30 query.
- Qrels `qrels_test_current_14_q40_v1_2026-12-19`: 585 cặp; SHA-256 `ebe552fe29c7e8ac04626c6516ce28fa7ef377a671bb6e2f239a0b334921aa34`. Manifest ghi rằng phản hồi “Tiếp tục” được diễn giải là cho phép đóng băng và tính metrics; không ghi nhận như câu “duyệt” tường minh.
- Metrics đã tính trong Docker service `lsa` bằng script [`evaluate_g9_test.py`](../../scripts/evaluate_g9_test.py), commit `cac323b`. Báo cáo tóm tắt local: `data_processed/g9_test_pool_current_14_q40_v1/final_metrics_docker/test_metrics_summary.json`, SHA-256 `2b9566948c397106d6936519572d2206b288c2e4f373507632297f515d56ca26`. Qrels và metrics theo dòng không được commit.
- Chi tiết pooling, audit read-only, change log, checksums và metrics: [bằng chứng G9](../evidence/G9-test-pool-current-14-q40-v1.md).

## Đối chiếu đề cương và giao thức

| Phần đối chiếu | Bằng chứng / sai khác | Nhận định |
|---|---|---|
| Dữ liệu và phạm vi | 30 query, 585 cặp Pool A, 585 qrels; phạm vi corpus trong lock là `current_14_files`. | Đủ cho phép so sánh nội bộ trên pool đã khóa; không khái quát ra toàn bộ GIANT. |
| Thuật toán, công thức, tham số | `E1_T0` và `E1_T1_k50`; config lock và ranking hashes hợp lệ; `k=50` được chọn ở development. | Không có dấu hiệu dùng test để đổi k, truy vấn, corpus hay phương pháp. |
| Đánh giá, nhãn và test | 428 nhãn 0, 39 nhãn 1, 62 nhãn 2, 56 nhãn U; 7/30 complete-case, 23/30 unresolved-U; không có missing label/empty pool. Một người gán nhãn; reviewer chỉ audit read-only, không có inter-annotator agreement. | Qrels đủ 585 cặp và trạng thái query rõ; khả năng kết luận bị hạn chế bởi số complete-case và nhãn U. Phản hồi “Tiếp tục” được diễn giải để đóng băng, căn cứ này đã ghi trong manifest. |
| Metrics và giả thuyết | Complete-case nDCG@10: TF-IDF 0,7442; LSA 0,1564; Δ −0,5878, CI 95% [−0,8128; −0,3236]. Các Δ `U→0/1/2` đều âm; span 0,2222. | Không đạt tiêu chí H1 nội bộ v6 (24/30 complete-case, CI cận dưới dương, ba Δ U dương và span ≤0,02). Không tuyên bố H1 được hỗ trợ. |
| Nguồn lực và rủi ro | Review độc lập G9 chưa xong. G10 evidence hiện có M-09, M-11–M-14; M-10 còn thiếu thời gian audit/parser G1 đầy đủ và review G10 độc lập chưa thực hiện. | Không đóng Gate G9/G10 trong bản dự thảo này. |

## Quyết định dự thảo

**`BLOCK` — chưa đóng Gate G9.** Cần reviewer độc lập rà soát protocol, script tính điểm, hash đầu vào và diễn giải kết quả; các mục TE-08 cùng G10 còn lại phải được đánh dấu hoàn thành hoặc ghi rõ vì sao không áp dụng. Đây là trạng thái chặn thủ tục rà soát, không phải yêu cầu thay query, nhãn, `k` hay giả thuyết.

Giữ nguyên v6 và lock G8. Không có căn cứ để `AMEND` phương pháp sau khi xem test; kết quả bất lợi được báo đúng giao thức. Kết luận thực nghiệm hiện tại là chưa đủ bằng chứng hỗ trợ H1; trong các qrels/Pool A hiện có, TF-IDF đạt kết quả cao hơn LSA k=50.

## Khóa test và thay đổi hậu kiểm

- Lock G8 không thay đổi. Test không được dùng để chọn `k`, sửa query hay thay ngưỡng.
- Không ghi posthoc method change. Nếu sau này đề xuất thay đổi phương pháp, phải thêm vào `posthoc_changes.md` và chỉ coi kết quả mới là exploratory.
- Commit mã nguồn đã push: `11016e4` (ghi căn cứ freeze), `cac323b` (bộ tính metrics). Biên bản này là bản dự thảo; chưa có quyết định review chính thức.

## Việc cần hoàn tất

1. Reviewer độc lập đối chiếu G9 review với lock, script và summary; chỉ dùng qrels đã frozen, không tạo hoặc sửa nhãn.
2. Hoàn tất hoặc ghi rõ trạng thái TE-08; M-09, M-11–M-14 đã có evidence G10, còn M-10 và review độc lập G10 theo checklist.
3. Sau khi review độc lập, cập nhật quyết định chính thức `KEEP / AMEND / BLOCK` và trạng thái gate; không sửa hồi tố ranking, qrels hay giả thuyết.
