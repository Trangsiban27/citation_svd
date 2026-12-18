# Rà soát G8 — development, chọn k và khóa test

- **Ngày:** 2026-12-18.
- **Đề cương nền:** v6, giữ nguyên.
- **Quyết định:** `KEEP`.
- **Trạng thái gate:** G8 **PASS**; `k=50` đã khóa cho E1 test. G9 có thể bắt đầu bằng xếp hạng 30 test query theo cấu hình khóa; chưa chạy test trong thời điểm lập biên bản.
- **Người duyệt lựa chọn development:** Trangsiban27 (đã phản hồi “duyệt”; thời điểm chính xác không có trong log hệ thống).

## Đối chiếu protocol với bằng chứng

1. **Lựa chọn k:** pooled nDCG@10 trên cùng hai query complete-case `DEV-S-02`, `DEV-S-03`, IDCG từ toàn bộ pool frozen. Mean lần lượt: TF-IDF `0.956022`; LSA k25 `0.033127`, k50 `0.097595`, k100 `0`, k200 `0`. Theo quy tắc v6, chọn `k=50` trong các LSA candidate.
2. **Độ ổn định:** leave-one-query-out chọn k50 ở một fold và k25 ở fold còn lại. Đây là rủi ro lớn do chỉ có hai complete-case query; nDCG development không hỗ trợ kết luận LSA tốt hơn TF-IDF. Giới hạn này được công bố và không đổi protocol.
3. **Tình trạng nhãn:** 2/10 dev query complete-case; 8/10 còn U; không có missing label hay empty pool. Cả hai complete-case thuộc S, nên chưa có bằng chứng chọn k cho L/P.
4. **Độ nhạy U:** `U→0/1/2` được báo riêng, không retune k. TF-IDF cao hơn mọi LSA candidate ở cả ba kịch bản.
5. **Khóa trước test:** corpus DOI, TF-IDF, SVD, query set, qrels dev, Pool A, cách xử lý U, metrics, bootstrap, H1 và run IDs được lưu trong [`experiment_config.lock.json`](../../config/experiment_config.lock.json). Test chưa được xếp hạng, chọn mẫu hay dùng để sửa query/k.

## Quyết định và giới hạn

Giữ nguyên RQ2, H1, metrics và ngưỡng v6. Chấp nhận `k=50` theo đúng quy tắc đã đăng ký, đồng thời ghi rõ bất ổn lựa chọn do chỉ có hai query đủ điều kiện. Kết quả development không phải kiểm định H1. Đánh giá test chỉ được kết luận theo ngưỡng v6; nếu không đủ 24/30 complete-case hoặc CI/độ nhạy U không đạt, ghi “chưa đủ bằng chứng” hoặc “phụ thuộc giả định”.

Pool B/C không được đăng ký cho lần này; chưa chọn 9 query pooling sau khi xem ranking. Qrels test chỉ do chủ dự án tạo; `lsa-reviewer-2` audit read-only sau khi nhãn được lưu, không tạo nhãn thứ hai.

## Bằng chứng

- Chi tiết lựa chọn và giới hạn: [`G8-development-selection-current-14-q40-v1.md`](../evidence/G8-development-selection-current-14-q40-v1.md).
- Config lock: [`config/experiment_config.lock.json`](../../config/experiment_config.lock.json).
- Bản lock đầu được supersede trước test sau khi pipeline dừng ở kiểm tra đường dẫn, không ghi ranking; lock hiện hành `v1_1` khóa cùng k/phương pháp và ghi đúng commit sửa lỗi `3590d92`.
- Development summary local (không commit DOI/qrels): `data_processed/g7_dev_pool_current_14_q40_v1/development_metrics_v1/development_metrics_summary.json`, SHA-256 `e97e1df89daab9c47cb2942256660ccaf18011ae59ba0ab55cab11b2f4b9a56f`.
- Test ranking/metrics: chưa chạy khi lập biên bản.

Không sửa đề cương hoặc giả thuyết; không có AMEND mới ở G8.
