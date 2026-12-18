# LSA trên GIANT — citation_svd

Dự án nghiên cứu LSA dùng TF-IDF và Truncated SVD để truy xuất tiêu đề tài liệu tương tự trên phạm vi GIANT được giảng viên xác nhận.

## Trạng thái

- Đề cương tham chiếu: [`docs/proposal/De_cuong_de_xuat_nghien_cuu_LSA_GIANT_v6.md`](docs/proposal/De_cuong_de_xuat_nghien_cuu_LSA_GIANT_v6.md).
- Checklist triển khai: [`docs/proposal/Checklist_trien_khai_LSA_GIANT_v6_GitHub_Author_v2.md`](docs/proposal/Checklist_trien_khai_LSA_GIANT_v6_GitHub_Author_v2.md).
- Phạm vi hiện tại theo xác nhận của chủ dự án: đủ 14 CSV đang có trong `1 Billion Citation Dataset/` (`scope_version=current_14`); xem [`audit/assigned_files.csv`](audit/assigned_files.csv). Audit CSV, checksum và manifest đã có; G1 còn mở theo [`biên bản rà soát`](docs/proposal_reviews/G1_review.md). Dữ liệu bổ sung về sau cần đăng ký phiên bản phạm vi mới.
- Mô hình bắt buộc: baseline `E1_T0` (TF-IDF + cosine) và `E1_T1` (TF-IDF + Truncated SVD/LSA + cosine). E3/E4/BM25 và Pool B/C là mở rộng tùy nguồn lực.

## Cấu trúc

| Đường dẫn | Mục đích |
|---|---|
| `data_raw/`, `data_processed/` | Dữ liệu cục bộ; bị loại khỏi Git |
| `audit/`, `parser_gold/` | Audit GIANT và bằng chứng kiểm định parser |
| `src/`, `scripts/`, `tests/`, `config/` | Mã, lệnh tái lập, kiểm tra và cấu hình |
| `models/`, `runs/`, `results/` | Mô hình và kết quả thực nghiệm; không lưu embedding lớn trong Git |
| `queries/`, `qrels/` | Query set và nhãn đánh giá có kiểm soát |
| `report/` | Báo cáo và bảng kết quả |
| `docs/` | Đề cương gốc, quyết định, biên bản và bằng chứng |

## Môi trường chạy cục bộ bằng Docker

Môi trường Python được đóng gói trong Docker; không cần cài NumPy, SciPy hay scikit-learn trực tiếp lên máy. Xem cấu hình và số đo hiện tại trong [`environment.md`](environment.md). Pilot Colab trước đây chỉ là bằng chứng lịch sử, không còn là nơi chạy dự án.

Yêu cầu: Docker Desktop đang chạy; thư mục repo `citation_svd/` nằm cùng cấp với thư mục dữ liệu `1 Billion Citation Dataset/` và có đủ 14 CSV được ghi trong `audit/assigned_files.csv`. Dữ liệu nguồn được bind mount chỉ đọc; mọi tệp cấp bản ghi và đầu ra được ghi vào `data_processed/` đã bị Git bỏ qua.

Từ thư mục repo, dựng image và xác nhận môi trường:

```bash
docker compose build
docker compose run --rm lsa
```

Tính lại checksum/manifest vào một thư mục mới bị Git bỏ qua (đổi hậu tố `01` cho mỗi lần chạy):

```bash
docker compose run --rm lsa python scripts/fingerprint_assigned_files.py \
  --data-root /data/giant \
  --output /data/processed/g1_docker_reaudit_01/file_fingerprints.csv \
  --manifest-output /data/processed/g1_docker_reaudit_01/fingerprint_manifest.csv
```

Audit toàn bộ 14 CSV theo luồng. Trước khi audit từng tệp, script đọc lại tệp để tính SHA-256 và so khớp fingerprint; vì vậy sẽ đọc dữ liệu hai lượt và mất thêm thời gian. Script từ chối ghi đè kết quả audit đã có:

```bash
docker compose run --rm lsa python scripts/audit_giant.py \
  --data-root /data/giant \
  --fingerprints /data/processed/g1_docker_reaudit_01/file_fingerprints.csv \
  --output-dir /data/processed/g1_docker_reaudit_01
```

Các bước tiếp theo dùng cùng mount và thư mục đầu ra:

```bash
docker compose run --rm lsa python scripts/audit_titles.py \
  --data-root /data/giant \
  --audit-log /data/processed/g1_docker_reaudit_01/audit_log.jsonl \
  --output-dir /data/processed/g1_docker_reaudit_01

docker compose run --rm lsa python scripts/sample_giant_eda.py \
  --data-root /data/giant \
  --manifest /data/processed/g1_docker_reaudit_01/manifest.csv \
  --output-dir /data/processed/g1_docker_reaudit_01 \
  --sample-size 100000 --seed 42
```

Mỗi lệnh có thể chạy lại với `--rm`; dữ liệu nguồn vẫn chỉ đọc và kết quả giữ trên máy host. Không chạy huấn luyện toàn corpus trước khi chốt dtype/cấu hình SVD, ước lượng dung lượng index và hoàn tất nhãn gold/review parser ở các gate tương ứng.

Mẫu tập chỉnh để chủ dự án gán nhãn tiêu đề được chuẩn bị trong `data_processed/parser_gold_style0_v1/nhan_tap_chinh.csv`. Chạy `docker compose up -d gan_nhan`, rồi mở [trang gán nhãn](http://127.0.0.1:8765) trên máy; xem [hướng dẫn](docs/evidence/G2-huong-dan-nhan-style0.md). Tập holdout được giữ riêng theo DOI và chưa xuất nội dung để gán nhãn.

Pool gán relevance development hiện có 393 ứng viên đã gộp theo query–DOI. Mở giao diện chấm mù bằng `docker compose up -d gan_qrels`, rồi vào `http://127.0.0.1:8766`; dừng bằng `docker compose stop gan_qrels`. Giao diện không nhận mapping DOI, thứ hạng hay điểm mô hình; có nút dịch title tùy chọn, chỉ gửi title cho MyMemory khi bấm. MyMemory lưu segment đã gửi dài hạn; title gốc vẫn là căn cứ. Xem [hướng dẫn qrels G7](docs/evidence/G7-huong-dan-qrels-v1.2.md). Nhãn đã nhập được giữ trong thư mục local bị Git bỏ qua; không commit dữ liệu nhãn.

## Tái lập và quản lý thí nghiệm

- Mọi lựa chọn ngẫu nhiên phải có seed tường minh trong cấu hình; seed và cấu hình phải được khóa trước khi xem kết quả test.
- Ghi thời điểm `run_utc` theo ISO 8601 UTC. `run_id` phải mã hóa experiment/model và các tham số cần phân biệt, ví dụ `E1_T1_k100_seed42`.
- Gắn mỗi kết quả với `code_commit`, `corpus_id`, hash danh sách DOI, hash cấu hình TF-IDF/SVD, `query_set_id`, `pool_id` và `qrels_version` theo schema v6.
- Không sửa giao thức test sau G8 để cải thiện kết quả. Mọi chạy thêm sau khóa phải được ghi là exploratory trong `posthoc_changes.md`.

## Kiểm tra trước khi đóng task

1. Ghi mã checklist trong tài liệu theo dõi công việc; không đưa mã task vào tiêu đề commit.
2. Chạy kiểm tra liên quan đến task; ghi lệnh, ngưỡng kỳ vọng và kết quả thực tế.
3. Chạy `git diff --cached --check`; rà staged diff thủ công và kiểm tra `.gitignore`.
4. Chỉ đánh dấu checklist hoàn thành khi có bằng chứng thật, review chéo và commit/push hợp lệ. Nếu chưa push, ghi `pending_push`.
5. Definition of Done: đầu ra đúng phạm vi; kiểm tra đạt hoặc có trạng thái BLOCKED/SKIPPED trung thực; bằng chứng và lịch sử được lưu; review giai đoạn có quyết định; Git Author đã được chủ repo xác nhận trước commit.

## Quy ước Git

- Làm việc và đẩy commit trực tiếp lên nhánh `main`; không tạo PR.
- Mỗi commit ghi ngắn gọn bằng tiếng Việt việc đã làm; không đưa mã task checklist vào tiêu đề commit.
- Không tạo empty commit và không dùng `git add .` trước khi kiểm tra staged diff.
- Không commit dữ liệu thô/dẫn xuất, `.env`, token, khóa riêng hoặc file `.npy`/`.npz` trong `models/` và `runs/`.
- Chưa xác nhận danh tính GitHub của chủ repo thì không commit.
