# Hướng dẫn gán nhãn tiêu đề — tập chỉnh style 0

## Việc bạn cần làm

Bạn có thể gán nhãn trên trang chạy ngay trên máy, mỗi lần một mẫu:

1. Mở Docker Desktop, vào thư mục `citation_svd` và chạy `docker compose up -d gan_nhan`. Nếu máy chưa có image dự án, chạy `docker compose build lsa` trước.
2. Mở [trang gán nhãn trên máy](http://127.0.0.1:8765). Đọc trích dẫn và chọn một câu trả lời.
3. Nếu tìm thấy tên bài viết, nhập tên vào ô bên dưới. Sau đó bấm **Lưu câu trả lời**; trang sẽ chuyển sang mẫu tiếp theo. Có thể dừng và tiếp tục sau.

Trang chỉ hiện một mẫu tập chỉnh và lưu câu trả lời bạn chọn vào tệp CSV cục bộ. Trang không tạo nhãn. Để dừng trang, chạy `docker compose stop gan_nhan`.

Bạn cũng có thể mở trực tiếp `data_processed/parser_gold_style0_v1/nhan_tap_chinh.csv` và điền ba cột `loai_nhan`, `tieu_de`, `ghi_chu`. Tệp chứa dữ liệu nguồn và đã được Git bỏ qua. Có thể lưu dần theo nhiều đợt; giữ nguyên tên cột, mã mẫu, chuỗi trích dẫn và định dạng CSV UTF-8. Nếu sửa tệp CSV trong khi trang đang mở, hãy tải lại trang trước khi lưu tiếp.

Đọc `chuoi_trich_dan` và xác định tiêu đề dựa trên thông tin có trong chuỗi, không xem kết quả trích của parser. Điền đúng một trong các giá trị sau:

| `loai_nhan` | Khi nào dùng | `tieu_de` |
|---|---|---|
| `title_text` | Xác định được tiêu đề công trình trong chuỗi | Ghi nội dung tiêu đề, không ghi các thẻ đánh dấu |
| `not_present` | Xác định được chuỗi không chứa tiêu đề công trình | Để trống |
| `unrecoverable` | Chuỗi thiếu, hỏng hoặc mơ hồ khiến bạn không thể xác định chắc tiêu đề | Để trống, giải thích ngắn trong `ghi_chu` |

Ví dụ minh họa tự đặt: nếu chuỗi có `<title>Learning with matrices</title>` thì điền `title_text` và `Learning with matrices`. Nếu chỉ có tên tạp chí trong `<container-title>Journal of Examples</container-title>`, tên tạp chí không tự động là tiêu đề công trình. Khi không chắc đó có phải tiêu đề, dùng `unrecoverable` và ghi lý do.

Sau khi lưu, báo lại để kiểm tra định dạng và chuyển **các nhãn đã được bạn điền** cho `lsa-reviewer-2` review. Agent không tạo nhãn ban đầu. Không cần điền hết trong một lần.

## Mẫu đã chuẩn bị

- Tập chỉnh có 75 bản ghi style 0, mỗi bản ghi thuộc một DOI khác nhau. Đã giữ riêng 75 DOI cho holdout, chưa xuất chuỗi nguồn của holdout. Hai tập không có DOI chung.
- Chọn 25 DOI cho mỗi tập trong mỗi trạng thái parser (`parse_ok`, `recovered`, `missing_or_failed`) từ inventory style 0, seed 42. Tệp cho người gán nhãn đã xáo và không chứa trạng thái hay kết quả parser; danh sách phân tầng/địa chỉ nguồn được lưu riêng trong `phan_chia_noi_bo.json`. Không mở tệp này trong lúc gán nhãn.
- Mẫu này mới gồm **style 0**: chưa kiểm kê đủ style dự phòng, chưa hoàn thành mẫu 300 bản ghi và chưa đánh dấu P-04–P-08. Khi bổ sung style dự phòng phải loại các DOI đã được giữ ở tập còn lại, để một DOI không xuất hiện ở cả hai tập.
- Đây là lấy mẫu DOI theo tầng và chọn một bản ghi đại diện theo thứ tự file/dòng. Số bản ghi và số DOI trong một tầng có thể khác nhau; chưa dùng tỷ lệ mẫu để ước lượng chất lượng toàn tập. Cần xác định trọng số/xác suất phù hợp trước khi báo kết quả gộp.
- Khóa phiên bản parser sau khi chỉnh bằng tập chỉnh **trước khi** xuất chuỗi nguồn và gán nhãn tập holdout. Không sửa parser theo kết quả holdout; nếu cần sửa sau đó phải có holdout DOI mới độc lập.

## Tạo lại trên Docker

Inventory `data_processed/g1_audit_current_14/title_audit.csv` phải có sẵn và khớp dữ liệu nguồn. Tạo vào một thư mục mới để tránh ghi đè nhãn đã làm:

```bash
docker compose run --rm lsa python scripts/prepare_parser_gold_style0.py \
  --inventory /data/processed/g1_audit_current_14/title_audit.csv \
  --data-root /data/giant \
  --output-dir /data/processed/parser_gold_style0_v1
```

Thư mục `parser_gold_style0_v1` đã tồn tại sau lần tạo mẫu; lệnh sẽ từ chối ghi đè. Danh sách DOI, vị trí nguồn, hash inventory và mã tạo mẫu nằm trong metadata nội bộ ở cùng thư mục bị Git bỏ qua. Việc đối chiếu này kiểm tra DOI/style của 75 bản ghi tập chỉnh với dữ liệu nguồn, không tính lại hash 14 CSV.
