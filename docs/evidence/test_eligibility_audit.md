# Đối soát số query đủ điều kiện ở test

Bảng 30 dòng tạo từ hồ sơ G9 và diagnostics gốc ở local `data_processed/posthoc/hc10_test_eligibility.csv`, SHA-256 `b6f539d7d91fd8b9e7d8694de48c78f6a77011afc5e73f083747598923a6693b`. Các trường kịch bản ghi `idcg_zero`. `NA` là query nằm ngoài complete-case.

23/30 query không thuộc complete-case đều còn ít nhất một U. Có 0 query thiếu nhãn, 0 pool rỗng và 0 vector query rỗng ở hai hệ thống. Chia L/P/S cho complete-case là 2/1/4. Mẫu số primary là 7, mẫu số mỗi kịch bản gán đồng nhất là 30. IDCG bằng 0 ở 9 query trong U→0 và 0 query ở các kịch bản còn lại. Đối chiếu tại [hồ sơ G9](G9-test-pool-current-14-q40-v1.md).
