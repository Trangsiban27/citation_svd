# Dòng thời gian thực nghiệm khóa E1

Tổng hợp ngày 2026-12-19T09:47:05+00:00 từ các manifest và [snapshot](posttest_original_snapshot.md). Các mốc dưới đây ghi UTC.

| UTC | Sự kiện | Nguồn |
|---|---|---|
| 2026-12-18T12:23:19Z | Duyệt và khóa 40 query | Query set manifest. Giờ duyệt ghi theo +07:00, trùng giờ freeze khi đổi sang UTC. |
| 2026-12-18T12:31:35.623589+00:00 | Tạo thứ hạng và pool development | Pool manifest, commit `a77471e`. |
| 2026-12-18T14:09:25.227487+00:00 | Audit nhãn development đã lưu | Review manifest development. |
| 2026-12-18T14:56:33Z | Duyệt qrels development | Manifest frozen development. |
| 2026-12-18T14:56:50.214448+00:00 | Đóng băng qrels development | Manifest frozen development. |
| 2026-12-18T15:16:05Z | Khóa E1 test k=50 | Config lock v1_1, `b4e19af`. Chọn k trên hai query development; chưa có giờ chọn riêng. |
| 2026-12-18T15:17:31.841053+00:00 | Tạo thứ hạng test và Pool A | Pool manifest test, commit `b4cf98a`. |
| 2026-12-18T16:15:17+00:00 | Audit nhãn test đã lưu | Review manifest test. |
| 2026-12-19T00:50:27.853971+00:00 | Hồ sơ xử lý các mục gắn cờ | Review manifest test. |
| 2026-12-19T00:58:10.617319+00:00 | Đóng băng qrels test | Manifest frozen test. Căn cứ lúc này là diễn giải chỉ dẫn “Tiếp tục”. |
| 2026-12-19T01:06:10.591426+00:00 | Tạo metrics test Docker | Metrics summary, evaluator `cac323b`. |
| 2026-12-19T04:30:27Z | Chủ dự án xác nhận tường minh đúng hash qrels test | Biên nhận riêng, sau metrics. |

Manifest qrels test có trường phê duyệt dùng lúc thao tác freeze. Trường này ghi cách hiểu lời “Tiếp tục” và không xác nhận một câu duyệt tường minh trước metrics. Thời điểm nhận tin “Tiếp tục” chưa có log riêng. Biên nhận sau metrics trỏ đúng SHA-256 của qrels đã chạy. Trình tự này giữ nguyên cả kết quả test lẫn giới hạn do xác nhận muộn.

## Truy vết

- [G7](G7-query-set-current-14-v1.md), [G8](G8-development-selection-current-14-q40-v1.md) và [G9](G9-test-pool-current-14-q40-v1.md) giải thích mốc chuẩn bị, chọn k, freeze và metrics.
- Commit `6f3ef71` chốt cấu hình ban đầu. `b4e19af` cập nhật khóa sau lượt kiểm tra đường dẫn chưa tạo ranking. `11016e4` ghi công cụ freeze. `9212477` ghi bằng chứng G9. `e1c80da` ghi rà soát G9/G10. Timestamp commit là thời gian ghi mã/hồ sơ, không thay mốc thao tác trong bảng.
