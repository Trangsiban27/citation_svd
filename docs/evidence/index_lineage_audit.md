# Truy vết từ chỉ mục TF-IDF cuối

Lấy 30 hàng không lặp từ 39.021 hàng index bằng `random.Random(42).sample` theo thứ tự file index map. Tra DOI → corpus → tệp → số bản ghi CSV (đếm record từ 1) → trường `citationStringAnnotated` và đọc lại bằng parser của pipeline gốc. So khớp DOI chuẩn hóa, style, title chuẩn hóa và parser status với corpus. Đã đọc từ 13 CSV nguồn và kiểm tra 30/30 khớp. Trạng thái parser trên mẫu: {'parse_ok': 29, 'recovered': 1}.

Bảng chi tiết chỉ lưu local ở `data_processed/posthoc/hc05_index_lineage.csv`, SHA-256 `9f1119474002a41671dc35c7598db64c9c8bb3019411d33fedde914edc492429`. Giá trị thử là khả năng truy vết và nhất quán với parser đang dùng. Độ đúng title theo nhãn gold chưa đo.

Funnel kiểm tra kỹ thuật: 63.364.642 bản ghi → 40.505 DOI → 39.816 dòng style 0 có title ứng viên → 39.800 DOI fit → 39.021 DOI index. Trên các DOI fit có 37.371 `parse_ok` và 2.429 `recovered`, 705 DOI bị loại vì thiếu title. G1 ghi 2.454 lỗi strict XML ở bản ghi style 0, gồm dữ liệu phục hồi và bản ghi không trích được. Giữ riêng số lỗi parse với lỗi trích title cần gold.
