# G7 — Pool development `current_14_q40_v1`

- **Trạng thái tại lúc tạo pool G7:** Pool chung và giao diện mù đã được chuẩn bị; khi ấy chưa tạo qrels hoặc nhãn. Trạng thái hiện tại được cập nhật trong các phần sau và biên bản G8 riêng.
- **Query set:** `current_14_q40_v1`, SHA-256 `5f284ac6bb81370b1b4766c75384903b8f0660a64cc35b2f849622d37714d7e5`.
- **Pool ID:** `POOL_DEV_current_14_q40_v1_tfidf_lsa_k25_50_100_200_top10`.
- **Phạm vi dữ liệu:** `current_14_files`, gồm 14 CSV; corpus có 39.021 DOI được index trong TF-IDF.
- **Split đã chạy:** chỉ 10 development query; không đọc hoặc xếp hạng 30 query test.
- **Thời điểm chạy pool (UTC):** `2026-12-18T12:31:35.623589+00:00`.
- **Mã nguồn chạy pool:** commit `a77471e076e0b9261e3bfcc8beae1d66538d9b6b`.
- **Các commit liên quan đã push lên `main`:** `695f0aa` (khóa query và AMEND), `da7a772` (cấu hình/script pool), `a77471e` (sửa schema diagnostics), `1afa3da` (UI), `9ee0fe4` (giới hạn mount để UI không đọc mapping), `74da6c9` (bằng chứng pool và ngân sách), `c03fdb1` (bỏ rationale input, giao thức v1.1), `fd39bd6` (thêm nút dịch title và giao thức v1.2), `0e620be` (ghi kết quả audit read-only), `e004ce8` (cập nhật owner action), `f587b40` (cập nhật nhãn và phản hồi audit development), `337233a` (ghi nhận commit audit đã đẩy), `cd1ed1e` (hoàn tất phản hồi các nhãn cần kiểm tra), `9d74ffc` (ghi nhận commit cập nhật phản hồi nhãn), `528773a` (xuất qrels development dạng nháp), `516c75a` (ghi nhận commit xuất qrels), `ee86419` (đóng băng qrels đã duyệt). Author/Committer của các commit đã có đều là `Trangsiban27 <trangsiban4481@gmail.com>`.

## Ranking và gộp DOI

Đã fit các ứng viên LSA `k={25,50,100,200}` trên cùng ma trận TF-IDF CSR (`39021 × 21559`, float32; SHA-256 `6ab744b253e12df631b75afd75c658d93dc7f59fe01dd6005a4b36ddf0aebf63`), cùng random seed 42, randomized solver, 7 iterations và 10 oversamples. Các giá trị k đều hợp lệ và vẫn ở trạng thái **chưa chọn**.

Với 10 development query, mỗi hệ thống trả Top-10: baseline TF-IDF `E1_T0` và bốn candidate `E1_T1_k25/k50/k100/k200`. Có 500 dòng ranking/source (100 mỗi hệ thống), hợp DOI trong từng query tạo thành **393 cặp query–DOI duy nhất**; 107 dòng nguồn là các DOI lặp giữa các run đã được gộp vào pool. Pool có ứng viên cho cả 10 query.

| Query | Cặp query–DOI cần owner chấm |
|---|---:|
| `DEV-L-01` | 49 |
| `DEV-L-02` | 23 |
| `DEV-L-03` | 30 |
| `DEV-L-04` | 41 |
| `DEV-P-01` | 39 |
| `DEV-P-02` | 45 |
| `DEV-P-03` | 40 |
| `DEV-S-01` | 45 |
| `DEV-S-02` | 40 |
| `DEV-S-03` | 41 |
| **Tổng** | **393** |

Tại lúc tạo pool, các điểm số/rank chỉ được lưu cục bộ để truy vết nguồn pool, chưa có qrels, chưa tính metrics và chưa chọn k. Những bước sau khi qrels được duyệt được ghi thành mục riêng bên dưới.

## Bảng chấm mù và mapping

- Bản chấm mù có 393 dòng, trường hiển thị gồm `blind_item_id`, `query_text`, `information_need`, `title_clean`.
- Mapping riêng gồm `blind_item_id`, `pool_id`, `query_id`, `information_need_id`, `normalized_doi`; SHA-256 `37e26c3e334d4214d46e192ed4d65a8066bf81e8944da663351f507add6dfdaa`.
- Bản chấm mù SHA-256: `37b5471961be38252b35231b9875db826a54784f19fd1feee0f93ce0caff0ccb`.
- Hai file cùng có đúng 393 `blind_item_id` duy nhất và tập ID khớp nhau. Mapping nằm trong `data_processed/g7_dev_pool_current_14_q40_v1/restricted_mapping/`; Docker service chỉ mount thư mục `owner_annotation`, không mount mapping.
- **Snapshot khi triển khai UI v1.2 (2026-12-18):** sau khi khởi động lại container, `/api/items` trả 393 mục với protocol `QREL-ONE-HUMAN-AUDIT-v1.2`, không có DOI, `query_id`, rank, score hoặc model; trang HTML có nút dịch MyMemory và cảnh báo title gốc là căn cứ. Cả 393 title đều dưới giới hạn API 500 byte (dài nhất 252 byte). Tại snapshot này API status ghi 9/393 nhãn; đọc `owner_judgments.csv` xác nhận 9 dòng có protocol v1.1, `rel_rater2` trống, chưa có review/change log. Task cập nhật UI không tạo hoặc sửa các dòng đó. Thử API MyMemory bằng title giả lập nhận HTTP/API 200, có bản dịch và CORS `*`; không gửi title pool thật trong thử nghiệm. Container chỉ mount file UI và thư mục annotation; mapping không truy cập được.

## Cập nhật gán nhãn và audit read-only

- **Ngày:** 2026-12-18. `owner_judgments.csv` hiện có đủ 393/393 cặp; 393 mã mù duy nhất khớp screen, mọi nhãn thuộc `0/1/2/U`, `rel_rater2` trống và metadata bắt buộc có. Có 9 dòng theo protocol v1.1 và 384 theo v1.2.
- `lsa-reviewer-2` đã audit read-only đủ 393 cặp: 373 `no_issue`, 11 `owner_review_needed`, 9 `insufficient_evidence`. Reviewer không tạo nhãn, không dùng bản dịch làm chứng cứ và không truy cập mapping/ranking. `independence=limited`: reviewer có ngữ cảnh dự án/pilot nhưng chưa xem judgment hiện tại trước khi audit.
- Review log mù, change log và manifest chi tiết được giữ local (Git bỏ qua) trong `owner_annotation/`. Audit ID `REV-G7-20261218T140925Z-d6f937ca`; SHA-256 judgments tại audit `a9dcf4dd52dc49730e08011f9569391edb8ba73f8d93da143763647c4930f7da`; review log ban đầu `2da516e53088428a7affb5a1827e449c2ec194b842f97f294338d0a0f75d2d9f`. Chủ dự án đã đổi nhãn vị trí 22, 307, 315 và 379 từ `0` sang `U`, lưu lý do và old/new trong change log; xác nhận giữ nhãn ở vị trí 187, 190, 218, 222 và 258. Tổng cộng có 16 change event (15 mục bị audit gắn cờ, một mục vị trí 19 không bị gắn cờ), 20/20 owner action đã ghi nhận: 15 thay đổi và 5 xác nhận giữ nguyên, không còn outcome chờ. Phân bố nhãn hiện tại: 269 `0`, 61 `1`, 37 `2`, 26 `U`. SHA-256 review log hiện tại `5a0077c90e673508b493dc726a6d235f87f9f886206e3efc678dd835a6ff2004`, judgments hiện tại `fd7ba3a5436cbce4cf3f084436da9c38a3b5f38f78d5512aa49aaeb96963fa77`, change log hiện tại `60b39d5450444b0a7d4b69666a692de009a33464f5152c0b7ddf39ea891615ab`. Qrels development đã được xuất nháp và kiểm tra; xem phần bên dưới. Bản nháp chưa được duyệt hoặc đóng băng; chưa tính metrics.

## Qrels development đã duyệt và đóng băng

- Script xuất qrels: [`scripts/export_g7_qrels.py`](../../scripts/export_g7_qrels.py); script đóng băng bản được duyệt: [`scripts/freeze_g7_qrels.py`](../../scripts/freeze_g7_qrels.py). Qrels/manifest giữ local, không commit, trong `data_processed/g7_dev_pool_current_14_q40_v1/qrels_frozen/`; bản nháp gốc còn nguyên trong `unblinded_draft/`.
- Qrels frozen có 393/393 cặp pool; mapping khớp đầy đủ với `pool.csv`, không trùng query–DOI, mọi nhãn hợp lệ, `rel_rater2` trống. Change log khớp chuỗi `rel_rater1` → `rel_final`; cả 20 outcome audit có owner action.
- Qrels SHA-256 `f9baf838c2b025103f492ee5a2ed69f283bb0c73d8a4b16e270c02e6e5360720`; bản nháp được duyệt SHA-256 `61d41b38836a8c140a654e86646bee49be1408782733b34843a8535d78cfe7a7`. Chủ dự án `Trangsiban27` đã duyệt; manifest ghi `approved_frozen`. Tại lúc đóng băng chưa tính metrics và chưa dùng test.
- Phân bố nhãn: 269 `0`, 61 `1`, 37 `2`, 26 `U`. Tám trong 10 development query còn `U` (`unresolved_u`); hai query `complete_case`. Chưa chọn k; khi được duyệt, phân tích chính và mọi k phải dùng cùng hai query complete-case theo v6. Độ nhạy `U→0/1/2` được báo riêng.

## Ngân sách owner và audit

- Cần **393 lượt gán nhãn của chủ dự án** cho development. Theo giao thức audit toàn bộ, `lsa-reviewer-2` sẽ thực hiện tối đa **393 lượt kiểm tra read-only** sau khi judgments được lưu; đây không phải nhãn thứ hai.
- Chưa đo thời gian gán nhãn. Kịch bản dự trù: 30 giây/cặp = 3 giờ 17 phút; 60 giây/cặp = 6 giờ 33 phút; 120 giây/cặp = 13 giờ 6 phút. Đây chỉ là phép tính theo thời lượng giả định, không phải cam kết hoặc số đo. Thay bằng trung vị thực tế sau lô đầu tiên chủ dự án tự chấm.
- **Tại thời điểm dựng pool:** chưa có file `owner_judgments.csv`, audit log hoặc nhãn. Trạng thái cập nhật về sau được ghi tại mục “Cập nhật UI v1.2” phía trên.

## Vị trí dữ liệu và thao tác

Toàn bộ ranking, pool, mapping và bảng chấm được giữ trong `data_processed/g7_dev_pool_current_14_q40_v1/` (bị Git bỏ qua), không commit DOI/title hoặc artifact cấp bản ghi. Manifest/hashes đầy đủ nằm ở `pool_manifest.json` và `owner_annotation/blind_manifest.json` trong thư mục đó.

Giao diện local đã được kiểm tra và hiện chạy ở `http://127.0.0.1:8766`; nếu đã dừng, khởi động bằng `docker compose up -d gan_qrels`. Lưu ý: không cung cấp mapping cho tới khi chủ dự án hoàn tất và lưu lượt chấm. Dừng giao diện bằng `docker compose stop gan_qrels`.

## Giới hạn và trạng thái tiếp

Pool chỉ bao phủ Top-10 của năm hệ thống development đã đăng ký; không khẳng định là toàn bộ tài liệu liên quan của corpus. Không suy ra độ liên quan từ việc một DOI xuất hiện trong pool. Tại thời điểm dựng pool, G7 còn mở; phần qrels frozen và việc G7 PASS được ghi ở trên. G8 đã chọn/khóa k=50; chưa có test ranking trong evidence G7. Xem biên bản G8 riêng để biết trạng thái tiếp theo.
