# Sửa kiểm tra fingerprint trong audit G1

- **Ngày:** 2026-12-18; phạm vi thay đổi `scripts/audit_giant.py` và hướng dẫn Docker.
- **Vấn đề:** phiên bản cũ của audit kiểm tra tập tên tệp, định dạng SHA-256 và kích thước, nhưng không tự tính lại hash nguồn trong chính lượt audit. Vì vậy `manifest_fingerprints_match_assignment` ở log cũ không chứng minh hash được tính lại ở bước audit. Lượt đối soát độc lập trước đó đã tính lại và xác nhận 14/14 hash nguồn khớp; xem `G1-doi-soat-lai.md`.
- **Thay đổi:** trước khi đọc CSV mỗi tệp, tính SHA-256 theo luồng và so với fingerprint đầu vào. Nếu hash hoặc kích thước khác, dừng với mã lỗi; đối chiếu metadata tệp trước/sau tính hash và sau audit để phát hiện tệp thay đổi trong lúc đọc. Ghi kết quả kiểm tra hash và hash của mã fingerprint trong log. Không nhận fingerprint có tên tệp trùng hoặc SHA-256 sai định dạng.
- **Bảo vệ kết quả:** script không ghi đè khi thư mục đầu ra đã có tệp audit; mỗi lượt dùng thư mục mới. Khi script dừng, cần xem mã thoát và log, không dùng đầu ra dở dang.

## Kiểm tra bằng mẫu nhỏ

Chạy qua `docker compose run --rm lsa` với CSV giả lập chứa trường có dấu phẩy, dấu nháy và xuống dòng, cùng fingerprint của tệp mẫu:

| Kiểm tra | Kết quả |
|---|---|
| Hash khớp; CSV nhiều dòng được đọc theo bản ghi | PASS; một bản ghi ở lượt cuối |
| Chạy lại vào thư mục có kết quả | Bị chặn, không ghi đè |
| Đổi nội dung nhưng giữ nguyên kích thước | Bị chặn vì SHA-256 không khớp; không xuất báo cáo đạt |
| Ghi hash mã fingerprint vào validation | PASS |

Trong lượt kiểm tra đầu tiên, lỗi trùng tên biến khiến audit mẫu dừng `UnboundLocalError`. Đã sửa tên tham chiếu module và chạy lại các kiểm tra trên thành công. Mẫu kiểm tra nằm trong thư mục tạm của container, không chứa dữ liệu GIANT.

## Chạy lại toàn bộ 14 tệp

Sau kiểm tra mẫu, đã chạy phiên bản mã commit `2f93658` trên Docker với fingerprint đã lưu, ghi kết quả mới vào `data_processed/g1_audit_xac_minh_sha_20261218/`:

```bash
docker compose run --rm lsa python scripts/audit_giant.py \
  --data-root /data/giant \
  --fingerprints /workspace/audit/file_fingerprints.csv \
  --output-dir /data/processed/g1_audit_xac_minh_sha_20261218
```

- Thời điểm manifest: `2026-12-18T09:55:46+00:00`; đọc đủ `14/14` tệp; `current_sha256_matches_fingerprints=true` và `passed=true`.
- `63.364.642` bản ghi hợp lệ, `0` bản ghi invalid, `0` lỗi CSV/schema, `40.505` DOI hợp lệ duy nhất; tổng tần suất style và tổng manifest đều khớp số bản ghi.
- Đối chiếu với lượt audit cũ: các trường nội dung chính trong 14 hàng manifest và toàn bộ `file_audit.csv`, `doi_audit.csv`, `style_counts.csv`, `sample_trace.csv` khớp; thời điểm và hash mã trong manifest mới khác do lần chạy và phiên bản mã khác.
- Hash mã fingerprint được ghi trong log mới: `b901b1c04ab49cf853eb253222489b6d6b26b678840e77484aefa1aeb5aa9176`. Đầu ra cấp bản ghi được giữ cục bộ trong `data_processed/`, không commit.

Kiểm tra này không đánh giá tính đúng của title bằng nhãn, không hoàn thành D-09, D-11 hay D-13, và chưa thay kiểm định độc lập `lsa-tester`. G1 vẫn mở.
