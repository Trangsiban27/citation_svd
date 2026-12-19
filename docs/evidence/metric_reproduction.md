# Tái tính nội bộ metrics E1 đã khóa

Lượt đối soát đọc Pool A, rankings, qrels frozen, queries và config lock cũ. Evaluator checkout khớp `cac323b`. Chạy bằng Python 3.14.5 ở máy local, với đầu ra riêng `data_processed/posthoc/hc16_e1_internal_replay`. Lượt gốc chạy Docker Python 3.13.18.

- Toàn bộ 89 checksum của snapshot vẫn khớp sau chạy.
- Eligibility, đầu vào, kết luận H1 và **toàn bộ giá trị số** trong 4 kịch bản khớp JSON gốc. So sánh gồm pooled nDCG@10, P@5, MRR@10, bootstrap percentile CI 95% ghép theo `information_need_id` (10.000 lần, seed 42) và IDCG từ toàn Pool A theo từng kịch bản.
- Bảng kết quả cấp query khớp từng byte. SHA-256 `2e54c525cbe72fe9fc1d3ab6d15c64ae0a6fb09215e9033c378b3f8b051a6ad1`.
- Trường JSON khác ở cấp cao nhất: created_at_utc, metric_protocol. Tương ứng là giờ tạo và thông tin phiên bản PRNG. SHA-256 summary mới `b60833805698afc1dc72d03ed91ec143c76aa43097e033468df9645702e0ffc2`.
- Đây là chạy lại evaluator trên dữ liệu đóng băng, dưới giao thức cũ. RPT-14 vẫn tạm bỏ qua. Kết quả E1 chính thức tiếp tục dùng output Docker gốc.

Lệnh thực hiện:

```bash
base=data_processed/g9_test_pool_current_14_q40_v1
python3 scripts/evaluate_g9_test.py --base-dir "$base" \
  --qrels "$base/qrels_frozen/qrels_test_current_14_q40_v1_2026-12-19.csv" \
  --qrels-manifest "$base/qrels_frozen/qrels_test_current_14_q40_v1_2026-12-19_manifest.json" \
  --output-dir data_processed/posthoc/hc16_e1_internal_replay \
  --code-commit cac323b20ad1199803ab22707174eacd019bd9d8
```
