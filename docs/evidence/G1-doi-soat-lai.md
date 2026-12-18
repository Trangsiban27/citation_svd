# Đối soát lại dữ liệu và truy vết G1

- **Ngày:** 2026-12-18; **phạm vi:** `current_14`.
- **Môi trường:** Docker Compose cục bộ, image dự án Python 3.13.18. Dữ liệu nguồn mount chỉ đọc.
- **Giới hạn:** đây là kiểm tra lại checksum và sự nhất quán của đầu ra đã có; không chạy lại toàn bộ audit CSV 63 triệu bản ghi, không đánh giá độ đúng title bằng gold, và không thay kiểm định độc lập `lsa-tester`.

## SHA-256 dữ liệu nguồn

Lệnh chạy trong container:

```bash
docker compose run --rm lsa python scripts/fingerprint_assigned_files.py \
  --data-root /data/giant \
  --output /data/processed/g1_recheck_20261218/file_fingerprints.csv \
  --manifest-output /data/processed/g1_recheck_20261218/fingerprint_manifest.csv
```

Thời điểm bắt đầu ghi fingerprint: `2026-12-18T09:39:46+00:00`. Script đọc 14 tệp theo luồng; tổng kích thước `28.104.963.125` byte. Đối chiếu theo tên tệp: SHA-256 và kích thước mới **khớp 14/14** dòng trong `audit/file_fingerprints.csv` và `audit/manifest.csv`. Script kiểm tra kích thước và thời gian sửa trước/sau khi đọc từng tệp; hash và danh sách phạm vi này không tự bao gồm các tệp sẽ được thêm sau.

## Đối soát đầu ra audit

Đọc `data_processed/g1_audit_current_14/doi_audit.csv` và các bảng `audit/manifest.csv`, `audit/file_audit.csv`, `audit/style_counts.csv` bằng Python trong container:

- Danh sách DOI có **40.505 khóa**, không trùng, đều hợp lệ theo hàm hiện tại và khớp khóa được chuẩn hóa từ `doi_raw` đại diện.
- Tổng `record_count` theo DOI là **63.364.642**; bằng tổng dòng trong manifest, tổng dòng và số dòng hợp lệ trong bảng audit theo tệp. Tổng dòng không hợp lệ là **0**.
- Tổng tần suất `citationStyle` và tổng tần suất `articleType` đều là **63.364.642**.
- Các phép cộng này kiểm tra sự nhất quán giữa đầu ra, không thay cho đọc lại và đếm độc lập từng bản ghi CSV nguồn.

## Truy vết mẫu

Đọc `sample_trace_with_title.csv` và truy xuất lại vị trí trong các CSV nguồn: **30/30** mẫu ở 13 tệp khớp DOI chuẩn hóa, `citationStringAnnotated`, `title_normalized` và trạng thái khi áp dụng `extract_title` hiện tại; **0** sai khác. Đây là kiểm tra tái hiện bằng cùng parser, không chứng minh title trích đúng. Mẫu đã được chọn trước khi có danh sách index cuối, nên D-13 vẫn mở.

Kết quả fingerprint mới và tệp truy vết cấp bản ghi nằm trong `data_processed/` trên máy, không đưa vào Git. G1 vẫn BLOCK vì D-09, D-11, D-13 và kiểm định độc lập còn thiếu.
