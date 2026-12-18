# Bằng chứng EDA sample trên GIANT current_14

- **Phạm vi:** các bản ghi hợp lệ trong 14 CSV đã xác nhận; không lấy mẫu từ pilot hoặc prefix một tệp.
- **Lệnh:** `python3 scripts/sample_giant_eda.py --sample-size 100000 --seed 42`.
- **Thời điểm UTC:** `2026-12-18T09:07:04+00:00`.
- **Kết quả:** quần thể `63,364,642` bản ghi hợp lệ; lấy `100,000` bản ghi; bỏ qua `0` dòng invalid; row count theo manifest `PASS`.
- **Thiết kế:** reservoir sample một lượt, không hoàn lại, đồng đều theo bản ghi CSV hợp lệ, seed `42`; không phân tầng và không ước lượng tổng thể nên không dùng trọng số.
- **Mô tả chuỗi tham khảo trong sample (ký tự Unicode):** min `7`, median `383`, p90 `578`, p95 `644`, p99 `798`, max `23900`.
- Sample quan sát `1564` mã citationStyle, `21` mã articleType và có bản ghi từ `14/14` tệp.
- SHA-256 của sample cấp bản ghi local: `c9e41ff9691fe3b546a993421aa0968e21c825abedd9a25e17f41d5b80524eb6`; `eda_sample.csv` bị Git bỏ qua. Chỉ các tần suất/độ dài tổng hợp được lưu trong `audit/`.
- Kết quả là mô tả sample, không phải kết luận parser/title hoặc chất lượng retrieval.
