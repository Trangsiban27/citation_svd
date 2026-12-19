# Phụ lục tái lập G12 — cấu hình, hashes và lệnh

> Phụ lục này ghi cách nhận diện nguồn và artifact cho `current_14_q40_v1`. Các file CSV nguồn được bind-mount từ thư mục bên cạnh repo; ranking/qrels, DOI mapping và ma trận/model dẫn xuất giữ trong `data_processed/` bị Git ignore. Hash nhận diện artifact nhưng không thay cho quyền truy cập artifact.

## 1. Phạm vi dữ liệu

- `scope_version=current_14`: toàn bộ 14 CSV hiện có trong `1 Billion Citation Dataset/`, theo xác nhận của chủ dự án ngày 2026-12-18; `record_scope=all_csv_records`.
- Danh sách và provenance: [`audit/assigned_files.csv`](../audit/assigned_files.csv), SHA-256 `8acf36d513cb56ec0d4113b66497c4724b6877654da7942a816eb3b1c29f98dd`.
- Fingerprint/checksum và số dòng từng file: [`audit/manifest.csv`](../audit/manifest.csv), SHA-256 `807eb72a6fc24165828cf191608c765019eb43d2565b74354060aff9636fec68`.
- Kết quả audit CSV/title đầy đủ được profile local `data_processed/g10_offline_profile_current_14_v1/g1_audit_title_profile_20261219_full.json`, SHA-256 `d943f8568f94894f208e70b159b57ac1c12b2bdeababcc76393b62effa2108f9`; phần tóm tắt đã dẫn trong G10 evidence.
- Bản giao việc gốc của giảng viên không nằm trong repo; provenance là xác nhận của chủ dự án. Không có file GIANT thô được commit.

## 2. Môi trường và pipeline

Compose service `lsa`, Python 3.13.18, NumPy 2.4.6, SciPy 1.16.3, scikit-learn 1.6.1, ARM64. Xem [`environment.md`](../environment.md) và [`compose.yaml`](../compose.yaml). Nguồn repo và GIANT mount read-only; `/data/processed` trỏ tới `data_processed/` trên host.

Pipeline: 14 CSV → audit DOI/title → trích `<title>` từ `citationStringAnnotated` → khử trùng theo DOI → fit TF-IDF (`N_fit=39.800`, `N_index=39.021`, 21.559 features, float32) → SVD randomized k=50, 7 iterations, 10 oversamples, seed 42 → project query bằng cùng TF-IDF/SVD → cosine → Top-K.

Parser gold không có: chủ dự án yêu cầu bỏ kiểm tra thủ công; độ chính xác parser chưa đo. Trạng thái parse không được hiểu là nhãn chính xác.

## 3. Artifact/config khóa và checksums

| Artifact | Đường dẫn | SHA-256 |
|---|---|---|
| Query set 40 câu | `queries/queries_current_14_v1.csv` | `5f284ac6bb81370b1b4766c75384903b8f0660a64cc35b2f849622d37714d7e5` |
| Query manifest (40; 10 dev/30 test; seed không áp dụng) | `queries/query_set_current_14_v1_manifest.json` | `0af51cd466b40d36766c2084d45bfc49ec58c044e72d9e8e471ce33fd6372f1b` |
| TF-IDF config | `config/tfidf_baseline_v1.json` | `2e99c10e8e878e398809382245b4a9c2afeec74019094a201a5ce20a5d03ece9` |
| SVD k=50 config | `config/svd_e1_test_k50_locked.json` | `1cf4df03797ace9e846d4b93f9617feec1a6ed3be25b37d01fa4527157bcbddc` |
| Experiment lock | `config/experiment_config.lock.json` | `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57` |
| Corpus manifest | local `data_processed/corpus_title_current_14_v1/corpus_manifest.csv` | `7cace168dd8a909bcf547d579ae24052c6dfc9662e1c551d63ed00c51ddcb33c` |
| Danh sách DOI của corpus | local `data_processed/corpus_title_current_14_v1/corpus_doi_list.txt` | `59694a9b392e05815852c26df8d7f520fa86490fa5d07e44eecde3d9a6feb227` |
| TF-IDF CSR matrix | local `data_processed/tfidf_current_14_v1_checked/tfidf_matrix.npz` | `6ab744b253e12df631b75afd75c658d93dc7f59fe01dd6005a4b36ddf0aebf63` |
| Mapping hàng TF-IDF → DOI | local `data_processed/tfidf_current_14_v1_checked/tfidf_index_map.csv` | `481ec1e7401a1bbff697dbab254204abbca843db471890205a1cdef8d67e9375` |
| TF-IDF vectorizer | local `data_processed/tfidf_current_14_v1_checked/tfidf_vectorizer.joblib` | `4dd78912c1bb354d44c8699bef365f5dc6324fc6bdf45fe025f6069aa32eb2ac` |
| TF-IDF metadata | local `data_processed/tfidf_current_14_v1_checked/tfidf_metadata.json` | `05672fc90ed279eeeb76f86b60acaafa657c590d7b5f084a5153932fa540a8e9` |
| LSA document embeddings, L2 | local `data_processed/lsa_e1_test_locked_k50/lsa_embeddings_l2.npy` | `bcfd92213d960c963cdef20c342f418fa57e178ce706e70880596b4077dd0c7a` |
| LSA components | local `data_processed/lsa_e1_test_locked_k50/lsa_components.npy` | `b5b0a5a8e809f983a716af7dada7198a564fa058449cc3ada9401cd1d8de89e5` |
| Fitted SVD model | local `data_processed/lsa_e1_test_locked_k50/lsa_model.joblib` | `3633427a7d9b2b914c9a06a61152a9f2f0a5cb0a6e3990a576d696256c6d34fb` |
| LSA model metadata | local `data_processed/lsa_e1_test_locked_k50/lsa_metadata.json` | `02d9d73e2f6fb697cff39aa5b966d36e376df20584f9364ab2b7527506b649e3` |

Code được khóa trong manifests: truy xuất `8ea7576`; chuẩn bị test/Pool A `3590d92`; evaluator test `cac323b`. `k=50` chọn từ development trước khi tạo test ranking; bootstrap 10.000 lần, seed 42. Query set là biên tập thủ công, không dùng seed lấy mẫu.

Kiểm tra tính toàn vẹn bổ sung ngày 2026-12-19: SHA-256 của experiment lock, cấu hình TF-IDF, cấu hình SVD k=50 và query set lần lượt khớp các giá trị trên; ba commit mã nguồn được dẫn cũng tồn tại trong lịch sử Git cục bộ. Đây chỉ là kiểm tra hash và tham chiếu phiên bản, không phải chạy lại retrieval/evaluator hay xác nhận độc lập RPT-14. Không có tham số, query, qrels, ranking hoặc metric nào được thay đổi.

## 4. Development artifacts

Các đường dẫn dưới đây là local, không được Git theo dõi. Hash xác nhận artifact chính xác dùng cho lựa chọn k và ví dụ Top-5 `DEV-L-01`.

| Artifact | Đường dẫn local | SHA-256 |
|---|---|---|
| Development pool manifest | `data_processed/g7_dev_pool_current_14_q40_v1/pool_manifest.json` | `bad4b6b68417a6130d17295fa915707a0e48f7e982c767b7845c00e6b6f5053d` |
| Development rankings | `data_processed/g7_dev_pool_current_14_q40_v1/rankings.csv` | `f72c5f273d5f65eea7587a77ac4160061cb6249d16fa11dd57bc17854caa9b5f` |
| Blind item ↔ query/DOI mapping | `data_processed/g7_dev_pool_current_14_q40_v1/restricted_mapping/blind_item_mapping.csv` | `37e26c3e334d4214d46e192ed4d65a8066bf81e8944da663351f507add6dfdaa` |
| Frozen development qrels | `data_processed/g7_dev_pool_current_14_q40_v1/qrels_frozen/qrels_dev_current_14_q40_v1_2026-12-18.csv` | `f9baf838c2b025103f492ee5a2ed69f283bb0c73d8a4b16e270c02e6e5360720` |
| Development metrics summary | `data_processed/g7_dev_pool_current_14_q40_v1/development_metrics_v1/development_metrics_summary.json` | `e97e1df89daab9c47cb2942256660ccaf18011ae59ba0ab55cab11b2f4b9a56f` |
| Development metrics manifest | `data_processed/g7_dev_pool_current_14_q40_v1/development_metrics_v1/development_metrics_manifest.json` | `e78859f94566a2989b1bfd5afc8e2dec193428b3754ac72136f22165e782134e` |

## 5. Test artifacts và nhãn

| Artifact | Đường dẫn local | SHA-256 |
|---|---|---|
| Test pool manifest | `data_processed/g9_test_pool_current_14_q40_v1/pool_manifest.json` | `b8247216facc3e5eb29927e6104be5030b4761e2bcf3d1a23aa32779aaa06af1` |
| Test rankings | `data_processed/g9_test_pool_current_14_q40_v1/rankings.csv` | `710e0ff5e309227f1f8d40a87ce00558ea7813b2b10f22ea0992456fda9ed820` |
| Blind item ↔ query/DOI mapping | `data_processed/g9_test_pool_current_14_q40_v1/restricted_mapping/blind_item_mapping.csv` | `5ad2bb4997e1bdf7b0635c721a32992e343f8b2ab6204d664e24015cadd6b9fc` |
| Frozen test qrels (585 pairs) | `data_processed/g9_test_pool_current_14_q40_v1/qrels_frozen/qrels_test_current_14_q40_v1_2026-12-19.csv` | `ebe552fe29c7e8ac04626c6516ce28fa7ef377a671bb6e2f239a0b334921aa34` |
| Original qrels manifest | `data_processed/g9_test_pool_current_14_q40_v1/qrels_frozen/qrels_test_current_14_q40_v1_2026-12-19_manifest.json` | `c47f18a13f2822f66b10700738545e4f74739674d67a545f0c2a2aa8837c01cc` |
| Owner ratification receipt after metrics | `data_processed/g9_test_pool_current_14_q40_v1/qrels_frozen/qrels_owner_ratification_after_metrics_2026-12-19.json` | `e3868ca84b47548c24eeda9db8051ecf2c748c235eb1aa269cb890a53faf7a0c` |
| Eligibility (30 query) | `data_processed/g9_test_pool_current_14_q40_v1/unblinded_draft/evaluation_eligibility.csv` | `0d6c3b74e25f747bba12150c0cd19dc9dcde9a1105c03503ad01f8b38b4b26ab` |
| Docker metrics manifest | `data_processed/g9_test_pool_current_14_q40_v1/final_metrics_docker/test_metrics_manifest.json` | `de189ede731ca7571c669b2227a78f6d6bd19c365090b8aba728171fd48d1a78` |
| Docker metrics summary | `data_processed/g9_test_pool_current_14_q40_v1/final_metrics_docker/test_metrics_summary.json` | `2b9566948c397106d6936519572d2206b288c2e4f373507632297f515d56ca26` |

Owner judgments, qrels, review/change logs và DOI mappings chỉ được hash/đường dẫn hóa; không chép nội dung nhãn hoặc DOI cấp bản ghi vào phụ lục Git. Index/model files cũng giữ local; hashes ở trên xác định chính xác vectorizer, matrix và SVD artifacts cần cho lệnh truy vấn. Parser gold chưa được tạo/đánh giá theo yêu cầu chủ dự án; vì thế không có file gold, precision/recall, token F1 hoặc CI parser để phát hành. Reviewer không tạo nhãn độc lập thứ hai.

## 6. Lệnh tái lập một query

Chạy trong thư mục `citation_svd/`; Docker Compose cần thấy `../1 Billion Citation Dataset/` với đúng 14 CSV và các artifact đã dựng dưới `data_processed/`.

```bash
docker compose build

docker compose run --rm lsa python scripts/retrieve_query.py \
  --query "epidemiology" --method tfidf --top-k 5 \
  --index-dir /data/processed/tfidf_current_14_v1_checked \
  --corpus-dir /data/processed/corpus_title_current_14_v1

docker compose run --rm lsa python scripts/retrieve_query.py \
  --query "epidemiology" --method lsa --top-k 5 \
  --index-dir /data/processed/tfidf_current_14_v1_checked \
  --corpus-dir /data/processed/corpus_title_current_14_v1 \
  --lsa-dir /data/processed/lsa_e1_test_locked_k50

docker compose run --rm lsa python scripts/generate_toy_math.py
```

Kết quả query mong đợi là Top-5/DOI/similarity của `DEV-L-01` trong [báo cáo chính](bao_cao_lsa_giant_v6_du_thao.md), với sai số float nhỏ hơn `1e-6` cho cosine. Toy script in `A`, `U`, `Σ`, `Vᵀ`, singular values, xấp xỉ hạng 1/2, năng lượng và sai số; dấu của cặp singular vector có thể đổi nhưng tích tái dựng không đổi.

Các lệnh truy vấn chỉ đọc model/index và không tạo relevance labels. Muốn chạy trên clone sạch cần dựng/khôi phục các artifact local theo hashes trước. Lần review này chưa nghiệm thu RPT-14 bằng một người khác/môi trường sạch; hiện chưa có biên bản chạy lại độc lập.

## 7. Checklist bàn giao artifact

- **Có trong Git:** source code, Docker/Compose, config lock, query set, audit/assignment manifests, evidence, report draft và bảng tổng hợp.
- **Chỉ có local:** source CSV, corpus/TF-IDF/SVD artifacts, ranking/pool tables, mapping DOI, qrels/labels/change log, eligibility và raw metrics outputs.
- **Chưa có:** parser gold và accuracy/CI parser; do đó RQ1/chất lượng parser chưa kết luận.
- **RPT-13:** manifest/config/hash/paths và lệnh đã được lập ở phụ lục này; việc phân phối artifact local vẫn phụ thuộc quyền truy cập repo data và quy tắc không commit qrels/mapping.

## 8. Quy trình RPT-14 (đang bỏ qua)

**Trạng thái ngày 19/12/2026:** Chủ dự án yêu cầu bỏ qua lượt replay. RPT-14 chưa nghiệm thu, chưa có xác minh tái lập độc lập và không được đánh dấu hoàn thành. Các bước dưới đây chỉ được giữ làm hướng dẫn dự phòng nếu sau này chủ dự án muốn thực hiện; chúng không phải bằng chứng đã chạy.

RPT-14 là một lượt tái lập có kiểm soát trên máy người khác: dựng image Docker từ code trong Git, chạy một query development đã có kết quả tham chiếu, chạy lại ví dụ TF-IDF/SVD toy và đối chiếu bảng test đã khóa. Đây không phải chạy lại ranking/evaluator trên test, chọn lại `k`, hay tạo/chỉnh relevance label.

### Chuẩn bị máy chạy

1. Người chạy cần Docker Engine và Docker Compose, cùng một checkout sạch của nhánh `main`. Ghi lại `git rev-parse HEAD` và `git status --short`; working tree phải sạch. Dùng đúng phiên bản code đã ghi trong hồ sơ lock. Môi trường gốc là ARM64; nếu máy chạy khác kiến trúc, ghi rõ và báo mọi sai khác số học, không tự nới ngưỡng.
2. Đặt hai thư mục cạnh nhau như Compose yêu cầu: `citation_svd/` và `1 Billion Citation Dataset/`. Thư mục GIANT phải là bộ 14 CSV được giao, không đổi tên hay sửa nội dung.
3. Chủ repo chuyển riêng các artifact cần cho lượt replay vào đúng đường dẫn `data_processed/` trên máy người chạy. Các artifact này không nằm trong Git. Không cần chuyển qrels, mapping blind/DOI, nhãn, review log hay change log.
4. Trước khi chạy, đối chiếu checksum trong §3–5 bằng `shasum -a 256 <file>` (macOS) hoặc `sha256sum <file>` (Linux). Tối thiểu cho truy vấn: corpus manifest (`7cace168dd8a909bcf547d579ae24052c6dfc9662e1c551d63ed00c51ddcb33c`), TF-IDF matrix (`6ab744b253e12df631b75afd75c658d93dc7f59fe01dd6005a4b36ddf0aebf63`), index map (`481ec1e7401a1bbff697dbab254204abbca843db471890205a1cdef8d67e9375`), vectorizer (`4dd78912c1bb354d44c8699bef365f5dc6324fc6bdf45fe025f6069aa32eb2ac`), LSA embeddings (`bcfd92213d960c963cdef20c342f418fa57e178ce706e70880596b4077dd0c7a`) và model (`3633427a7d9b2b914c9a06a61152a9f2f0a5cb0a6e3990a576d696256c6d34fb`). Để đối chiếu thứ hạng development chính xác, cần thêm `rankings.csv` hash `f72c5f273d5f65eea7587a77ac4160061cb6249d16fa11dd57bc17854caa9b5f`; để kiểm tra bảng test, cần bản metrics summary hash `2b9566948c397106d6936519572d2206b288c2e4f373507632297f515d56ca26`. Giữ các file cấp DOI ở local, không commit.

### Lệnh chạy

Chạy từ thư mục `citation_svd/`:

```bash
docker compose build --no-cache lsa
docker compose run --rm lsa python --version
mkdir -p data_processed/rpt14_replay

docker compose run --rm lsa python scripts/retrieve_query.py \
  --query "epidemiology" --method tfidf --top-k 5 \
  --index-dir /data/processed/tfidf_current_14_v1_checked \
  --corpus-dir /data/processed/corpus_title_current_14_v1 \
  > data_processed/rpt14_replay/dev_l01_tfidf.json

docker compose run --rm lsa python scripts/retrieve_query.py \
  --query "epidemiology" --method lsa --top-k 5 \
  --index-dir /data/processed/tfidf_current_14_v1_checked \
  --corpus-dir /data/processed/corpus_title_current_14_v1 \
  --lsa-dir /data/processed/lsa_e1_test_locked_k50 \
  > data_processed/rpt14_replay/dev_l01_lsa.json

docker compose run --rm lsa python scripts/generate_toy_math.py \
  > data_processed/rpt14_replay/toy_math.json
```

Container cần in Python `3.13.18`; cả ba lệnh phải kết thúc mã thoát `0`. Hai kết quả truy vấn phải có trạng thái `exploratory_no_qrels`; chương trình truy xuất không tạo nhãn relevance.

### Đối chiếu và ghi biên bản

- So sánh DOI và thứ hạng Top-5 của hai JSON với `DEV-L-01` trong §6 báo cáo và với development `rankings.csv`. DOI/thứ hạng phải trùng tuyệt đối; khi so với ranking CSV, sai số score tuyệt đối phải nhỏ hơn `1e-6`. Bảng trong báo cáo chỉ làm tròn 4 chữ số, vì vậy nếu chỉ dùng bảng báo cáo thì so DOI/thứ hạng chính xác và score sau khi làm tròn, không khẳng định sai số `1e-6` từ số đã làm tròn.
- Đối chiếu TF-IDF toy (`idf`, `A_raw_term_by_document`, `A_l2_term_by_document`) và SVD toy (`singular_values`, ma trận xấp xỉ hạng 1/2, năng lượng giữ lại, sai số) với §4–5 báo cáo và `docs/evidence/G4-G5-toy-math.md`. Không yêu cầu từng phần tử `U`/`Vᵀ` giống dấu vì vector kỳ dị có thể đồng thời đổi dấu; kiểm tra tích tái dựng và các đại lượng bất biến.
- Đối chiếu bảng test ở §7 báo cáo với metrics summary đã chuyển sang máy chạy; SHA-256 phải đúng `2b9566948c397106d6936519572d2206b288c2e4f373507632297f515d56ca26`. Bảng complete-case kỳ vọng: `7/30`, nDCG@10 TF-IDF `0,7442`, LSA `0,1564`, Δ `−0,5878`, CI 95% `[−0,8128; −0,3236]`; không chạy lại evaluator hoặc ranking test trong bước này.
- Người chạy ghi vào biên bản: họ tên, ngày giờ, OS/kiến trúc, phiên bản Docker, Git commit, checksum đã kiểm tra, exit code, kết quả đối chiếu đạt/không đạt và lỗi gặp phải. Có thể lưu JSON đầu ra trong `data_processed/rpt14_replay/` để kiểm tra; không commit output DOI-level.

Chỉ đánh dấu RPT-14 sau khi một thành viên khác hoàn tất và lưu biên bản có đủ thông tin trên. Nếu thiếu artifact hoặc checksum lệch, dừng và báo chủ repo; không tự dựng lại corpus/model với tham số khác để làm cho kết quả khớp.
