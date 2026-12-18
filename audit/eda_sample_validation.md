# EDA sample trên GIANT current_14

- Thời điểm UTC: `2026-12-18T09:07:04+00:00`.
- Tổng bản ghi hợp lệ trong manifest: `63,364,642`; số lấy mẫu: `100,000`.
- Phương pháp: reservoir sample một lượt, không hoàn lại, seed `42`; đơn vị lấy mẫu là bản ghi CSV hợp lệ.
- Không phân tầng và không ước lượng tổng thể trong báo cáo này; vì vậy không dùng trọng số. Tần suất style/articleType chỉ mô tả mẫu.
- Đọc đủ 14 file và đối soát row count theo manifest: `PASS`.
- SHA-256 sample nội bộ: `c9e41ff9691fe3b546a993421aa0968e21c825abedd9a25e17f41d5b80524eb6`; sample cấp bản ghi ở `data_processed/g1_audit_current_14/eda_sample.csv` và bị Git bỏ qua.
- Kết quả thao tác sample: `PASS`.
