# CHECKLIST TRIỂN KHAI CHI TIẾT — LSA TRÊN GIANT

**Bản cập nhật quản trị dự án:** 18/12/2026 — bổ sung rà soát đề cương sau mọi giai đoạn, quy trình GitHub/commit theo từng task và quy tắc bắt buộc về Git `Author`.
**Đề cương cơ sở:** v6; tài liệu này **không tự sửa hoặc tự nâng phiên bản đề cương** khi chưa có quyết định thay đổi có bằng chứng.


**Dựa trên:** `De_cuong_de_xuat_nghien_cuu_LSA_GIANT_v6.md` (đề cương v6, cập nhật 14/12/2026)
**Bài tập:** Bài 1.6 — Kỹ thuật LSA (50 điểm)
**Bài toán:** Truy xuất tài liệu tương tự câu truy vấn trên phần GIANT được phân công bằng TF-IDF + Truncated SVD/LSA; so sánh với TF-IDF thuần.
**Nguồn GIANT:** https://doi.org/10.7910/DVN/LXQXAO
**Trạng thái:** Checklist kế hoạch — mọi ô mặc định chưa hoàn thành; chỉ đánh dấu khi có bằng chứng.
**Quy tắc bổ sung:** Mỗi task sau khi nghiệm thu phải có một commit riêng có nội dung thực chất; **mọi commit của dự án phải ghi Git `Author` là chủ sở hữu dự án (bạn) với tên/email GitHub do bạn xác nhận**; mỗi giai đoạn chỉ được đóng sau khi rà soát tính phù hợp của đề cương với hiện trạng.

> **Nguyên tắc đọc:** `[P0]` là điều kiện tiên quyết/không được bỏ qua; `[P1]` cần hoàn tất để bảo vệ thực nghiệm chính; `[P2]` là mở rộng/khuyến nghị. `**Bằng chứng:**` chỉ rõ tệp/log cần có. Những nội dung đánh dấu `[R]` ở cuối là **khuyến nghị bổ sung từ lần review v6**, không phải yêu cầu nguyên văn của đề cương. Thầy công bố tổng 50 điểm nhưng **không có rubric chia điểm chính thức**.

## 0. Bảng điều phối và các mốc nghiệm thu

| Giai đoạn | Ưu tiên | Người phụ trách | Điều kiện hoàn thành | Trạng thái | Rà đề cương | Commit/Push |
|---|---|---|---|---|---|---|
| G0. Phạm vi, nhân sự, môi trường | P0 | [Điền] | Phần GIANT được giao xác nhận; phân công trách nhiệm | Chưa | Chưa | Chưa |
| G1. Audit GIANT | P0 | [Điền] | Manifest + checksum + số liệu đối soát **của phân vùng chính thức** | Chưa | Chưa | Chưa |
| G2. Parser và gold | P0 | [Điền] | Parser kiểm định độc lập, số lỗi và CI được báo cáo | Chưa | Chưa | Chưa |
| G3. Corpus & tiền xử lý | P0 | [Điền] | Một DOI/một tài liệu; lineage; quy tắc tiền xử lý cố định | Chưa | Chưa | Chưa |
| G4. TF-IDF + phép tính tay | P0 | [Điền] | Ma trận term × document đúng; ví dụ tính tay khớp máy | Chưa | Chưa | Chưa |
| G5. SVD/LSA + phép chiếu | P0 | [Điền] | Toy SVD kiểm chứng; embedding và phép chiếu đúng | Chưa | Chưa | Chưa |
| G6. Top-K + baseline | P0 | [Điền] | `E1_T0`/`E1_T1` trả kết quả trên cùng corpus | Chưa | Chưa | Chưa |
| G7. Query set + qrels development | P1 | [Điền] | 10 dev + 30 test được khóa; pool development gán nhãn | Chưa | Chưa | Chưa |
| G8. Chọn k, khóa test | P1 | [Điền] | Chọn k bằng dev; config lock và run IDs | Chưa | Chưa | Chưa |
| G9. Chạy test và gán nhãn | P1 | Trangsiban27 | Pool A, qrels test, trạng thái mọi query được ghi | Review độc lập hoàn tất; duyệt có ghi chú, qrels được owner ratify sau metrics | PASS có ghi chú về thời điểm ratification | `11016e4`, `cac323b`, `9212477`, `e1c80da` (đã push main) |
| G10. Metrics, robustness, hiệu năng | P1 | Trangsiban27 | nDCG/P@5/MRR, CI, U scenarios, OOV, RAM/latency, bảng kết quả | M-01–M-14 và review độc lập hoàn tất; duyệt có ghi chú | PASS có giới hạn mẫu đo | `cac323b`, `091f28f`, `618eb85`, `990c2d8`, `ccd45d7`, `56fbf36`, `eedcb71`, `b0df791`, `e1c80da` (đã push main) |
| G11. Đối chứng mở rộng E3/E4/BM25 | P2 | [Điền] | Chỉ thực hiện khi E1/E2 hoàn tất, có nhãn riêng | Tạm hoãn theo quyết định chủ dự án; chưa đóng | Chưa | Chưa |
| G12. Báo cáo và nghiệm thu | P0/P1 | Trangsiban27 | Kết quả thật, truy vết và tài liệu tham khảo chính xác | Bản nộp cuối có giới hạn đã chuẩn bị theo quyết định chủ dự án; review khuyến nghị BLOCK; RPT-07/13 chưa đạt, RPT-14 bỏ qua nhưng chưa kiểm chứng; G12 không PASS | Chưa nghiệm thu | `025f9cd`, `6bc68c4`, `0963b7c`, `40fd57a`, `548d3bc` (đã push main) |

**Quy tắc tiến độ:** Chỉ qua mốc tiếp theo khi đầu ra của mốc trước đã được kiểm tra chéo, task rà soát đề cương của giai đoạn đã hoàn tất và các commit liên quan đã được đẩy lên GitHub. Không đưa số liệu khảo sát 14 CSV cục bộ thành kết quả chính thức nếu phần GIANT giảng viên giao chưa được xác nhận.

---

## A. QUY TRÌNH GITHUB BẮT BUỘC XUYÊN SUỐT DỰ ÁN

### A.1. Nguyên tắc quản lý công việc và lịch sử mã nguồn

- **Một task — ít nhất một commit riêng ngay khi hoàn thành và được tự kiểm tra.** Không gộp nhiều task không liên quan vào một commit. Nếu task lớn, chia thành các phần có thể kiểm thử và có đầu ra rõ ràng.
- Mỗi task có mã trong checklist (ví dụ `D-07`, `TF-10`, `REV-G4-02`) và một GitHub Issue hoặc mục công việc tương ứng. Commit/PR liên kết mã task để truy vết từ yêu cầu → thay đổi → kiểm tra → bằng chứng.
- Ưu tiên nhánh `task/<task-id>-<mo-ta-ngan>`; bảo vệ nhánh `main`. Có thể tích lũy nhiều commit theo từng task trên cùng nhánh tính năng rồi mở Pull Request, nhưng **không được gộp lịch sử thành một commit duy nhất** nếu yêu cầu truy vết từng task.
- Chỉ đánh dấu `[x]` khi có thay đổi/bằng chứng thật, kiểm tra đạt và commit thành công. Đẩy commit lên remote sau khi hoàn thành task; nếu mất mạng, ghi trạng thái `committed_local / pending_push`, không tuyên bố đã đồng bộ.
- Với task chỉ kiểm tra hoặc nghiên cứu, lưu **biên bản kiểm định có căn cứ** (`docs/evidence/`, `audit/`, `results/` hoặc `docs/proposal_reviews/`) để commit có nội dung thực; **không tạo empty commit hoặc commit chỉ để tăng số lượng**.
- Commit message ngắn, tự nhiên, chỉ mô tả thay đổi kỹ thuật đã thực hiện, có động từ rõ ràng. Không dùng mẫu vô nghĩa như `update`, `done`, `final final`; không tự nhận đã kiểm tra khi kiểm tra chưa chạy.
- Chỉ đưa vào repo mã nguồn, cấu hình an toàn, phép kiểm tra, tài liệu và bằng chứng được phép chia sẻ. **Không commit dữ liệu GIANT thô nhiều GB, bí mật truy cập, token, `.env`, khóa riêng, thông tin định danh không được phép chia sẻ, mô hình/embedding lớn ngoài chính sách lưu trữ.**
- **Kiểm tra nội dung sạch:** không chèn tên công cụ tạo mã, dấu chữ ký mẫu, lời dẫn ngoài ngữ cảnh, câu ghi chú tự động hoặc phần quảng cáo trong commit, bình luận mã, README và PR. Chỉ viết nội dung kỹ thuật cần thiết, được người phụ trách đọc lại. **Không giả mạo danh tính commit, không sửa lịch sử để che giấu nguồn gốc, và không xóa giấy phép/ghi nhận bắt buộc.**
- **QUY TẮC AUTHOR BẮT BUỘC:** Trường Git `Author` (`Author Name`/`Author Email`) của **mọi commit do dự án tạo** phải là danh tính GitHub của **chủ sở hữu dự án — bạn**, theo tên/email **do bạn cung cấp và xác nhận**. Không suy đoán tên/email và không để thông tin của máy, tài khoản mặc định hay người khác vô tình trở thành `Author`. Nếu chưa cấu hình hợp lệ, **không thực hiện commit**. Kiểm tra metadata trước khi push; nếu sai, dừng và xử lý công khai, đúng quyền. `Committer` phản ánh đúng tác nhân thực tế tạo commit và có thể khác `Author`; không sửa metadata để giả mạo một người khác, không xóa giấy phép/ghi nhận bắt buộc. Mọi thay đổi học thuật của đề cương phải có nhật ký phiên bản, quyết định và căn cứ thực nghiệm.

### A.2. Quy trình đóng một task (áp dụng cho **mọi** ô checklist)

1. Xác định Issue/mã task, phạm vi file được sửa, tiêu chí hoàn thành và nhánh làm việc.
2. Hoàn thành một thay đổi có thể kiểm chứng; cập nhật mã nguồn, test, cấu hình, tài liệu hoặc biên bản minh chứng.
3. Chạy kiểm tra tương ứng: test liên quan, định dạng/lint khi có, đối chiếu số liệu và các điều kiện nghiệm thu của task.
4. Rà `git diff` và `git status`: không lộ dữ liệu thô, bí mật, artefact lớn; chỉ stage file thực sự thuộc task.
5. Cập nhật trạng thái task trong checklist, ghi bằng chứng thực tế. **Task vẫn được xem là chờ đồng bộ cho đến khi commit/push thành công.**
6. **Kiểm tra Git `Author` trước commit** và bảo đảm trùng tên/email GitHub đã được chủ sở hữu xác nhận. Tạo **commit riêng** với message đúng nội dung; **kiểm tra lại `Author` ngay sau commit rồi mới push**. Nếu sai, dừng push và chỉnh theo quy trình an toàn. Ghi link commit trong Issue/Project, không đưa SHA giả vào báo cáo.
7. Nếu task thay đổi giả định của đề cương, **mở yêu cầu điều chỉnh ngay**, đồng thời thực hiện rà soát tổng thể bắt buộc ở cuối giai đoạn.

Ví dụ thực hiện tại repository thực tế (chỉ dùng những tệp/nhánh đã tồn tại):

```bash
git status --short
git diff --check
# Chay test hoac kiem tra phu hop voi task
git add path/to/changed_file.py path/to/evidence.md
git diff --cached --check
git diff --cached --stat
git diff --cached
git var GIT_AUTHOR_IDENT  # Phai trung danh tinh ban da xac nhan
git commit -m "fix(parser): recover malformed title fields"
git log -1 --format="Author: %an <%ae> | Committer: %cn <%ce>"
# Chi push sau khi Author duoc xac minh
git push origin task/P-02-title-recovery
```

**Ghi chú:** Đừng chạy nguyên ví dụ một cách máy móc; đổi tên nhánh, đường dẫn và lệnh kiểm tra theo task thực tế. Nếu chỉ kiểm tra số liệu, tạo tệp kết quả kiểm định và commit tệp đó. Không dùng `git add .` khi chưa rà dữ liệu và `.gitignore`.

### A.3. Mẫu commit message và bảng kiểm tra trước commit

| Kiểu | Khi dùng | Ví dụ rõ ràng |
|---|---|---|
| `feat` | Thêm chức năng | `feat(retrieval): add cosine ranking for title corpus` |
| `fix` | Sửa lỗi thực tế | `fix(parser): handle malformed title tags` |
| `test` | Bổ sung xác minh | `test(tfidf): verify hand-calculated IDF weights` |
| `docs` | Tài liệu có thay đổi thực chất | `docs(proposal): record G4 matrix review decision` |
| `data` | Manifest/đối soát, không chứa dữ liệu cấm | `data(audit): record DOI counts and source checksums` |
| `perf` | Đo/cải thiện hiệu năng | `perf(svd): measure sparse and dense memory use` |
| `refactor` | Cải tổ mã không đổi hành vi | `refactor(retrieval): separate query transforms` |
| `chore` | Cấu hình, bảo trì | `chore(repo): protect local datasets with ignore rules` |

Mỗi lần hoàn tất task, tự đối chiếu:

- [ ] **GIT-DO-01** Đầu ra thực tế phù hợp nội dung và tiêu chí nghiệm thu của task.
- [ ] **GIT-DO-02** Có kiểm tra đã chạy hoặc biên bản xác minh; kết quả thất bại được ghi rõ.
- [ ] **GIT-DO-03** Không có dữ liệu thô dung lượng lớn, secret, log nhạy cảm hoặc file không thuộc task trong staged diff.
- [ ] **GIT-DO-04** Commit message cụ thể, tự nhiên, phản ánh đúng nội dung; mã nguồn và tài liệu được đọc lại, không có dấu chữ ký mẫu hay văn bản không liên quan.
- [ ] **GIT-DO-05** Commit thành công; push lên nhánh GitHub thành công hoặc ghi trạng thái `pending_push` có lý do.
- [ ] **GIT-DO-06** Issue và checklist có bằng chứng/đường dẫn; không đánh dấu nghiệm thu trước khi hoàn thành điều kiện.
- [ ] **GIT-DO-07 [P0]** Trước commit, `git var GIT_AUTHOR_IDENT` trùng tên/email GitHub của **bạn** đã xác nhận; sau commit, `git log -1 --format="%an <%ae>"` cũng trùng. Nếu không khớp, **chưa push và chưa đóng task**.

> Bảy ô GIT-DO ở trên là **mẫu kiểm tra lặp cho từng task**, không phải bảy task chỉ làm một lần. Khi áp dụng, sao chép vào Issue hoặc phần ghi chú hoàn tất tương ứng.

### A.4. Chặn commit nhầm dữ liệu và bí mật

Mẫu `.gitignore` tối thiểu cần điều chỉnh theo cấu trúc thật:

```gitignore
.env
.env.*
!.env.example
.venv/
__pycache__/
.pytest_cache/
.ipynb_checkpoints/
data_raw/
data_processed/
*.pem
*.key
models/**/*.npy
models/**/*.npz
runs/**/*.npy
runs/**/*.npz
```

Lưu ý: đường dẫn `audit/`, `docs/evidence/`, `results/` có thể chứa **bằng chứng nhỏ, đã kiểm tra quyền chia sẻ** và nên được quản lý phiên bản. Tệp lớn có thể lưu trong kho hiện vật được phép sử dụng, kèm checksum và đường dẫn; không mặc định đẩy toàn bộ vào GitHub.

### A.5. Chính sách `Author` bắt buộc cho toàn bộ repository

**Mục tiêu:** Khi xem lịch sử GitHub, trường **Author** của mọi commit thuộc quy trình dự án phải là tài khoản Git của **bạn**. Đây là quy tắc phân bổ trách nhiệm/duyệt thay đổi của chủ sở hữu; không tự ý sửa giấy phép, lịch sử hoặc thông tin ghi nhận của bên thứ ba.

**Thông tin cần được chủ sở hữu cung cấp hoặc xác nhận trước commit đầu tiên:**

- `GIT_AUTHOR_NAME`: tên hiển thị dùng cho Git commit của bạn (không tự suy đoán từ tên repository hoặc tên tài khoản hệ điều hành).
- `GIT_AUTHOR_EMAIL`: email gắn với tài khoản GitHub của bạn; có thể dùng email GitHub `noreply` đúng tài khoản nếu bạn ưu tiên riêng tư.
- Kiểm tra rằng email đó nằm trong danh sách email của tài khoản GitHub tương ứng để commit được gắn đúng hồ sơ.

**Thiết lập trong *repository hiện tại* (chỉ thay placeholder sau khi bạn xác nhận):**

```bash
git config --local user.name "<GIT_AUTHOR_NAME_DA_XAC_NHAN>"
git config --local user.email "<GIT_AUTHOR_EMAIL_DA_XAC_NHAN>"
git config --local --get user.name
git config --local --get user.email
git var GIT_AUTHOR_IDENT
```

**Luồng kiểm tra không được bỏ qua:**

```bash
# Truoc khi commit: thong tin Author can trung khop voi danh tinh da xac nhan
git var GIT_AUTHOR_IDENT
# Sau khi commit, truoc khi push:
git log -1 --format='author=%an <%ae> | committer=%cn <%ce>'
# Neu Author sai: DUNG push; xu ly metadata dung quy trinh va quyen han
```

**Lưu ý kỹ thuật:** `git config --local user.name`/`user.email` là giá trị mặc định trong repository, nhưng có thể bị ghi đè bởi biến môi trường `GIT_AUTHOR_NAME`/`GIT_AUTHOR_EMAIL`, thao tác `--author`, IDE hoặc automation. Vì thế **phải kiểm tra Author thực tế**, không chỉ dựa vào `git config`. Nếu workflow tự động tạo commit, phải dùng danh tính Author mà bạn đã xác nhận và kiểm tra metadata commit đầu ra. Trường `Committer` không bị ép giống `Author` nếu người hoặc hệ thống thực hiện commit khác với người được ghi nhận là tác giả.

**Điều kiện chặn:** Chưa có `Author Name`/`Author Email` được xác nhận, commit có Author sai, hoặc chưa thể đối chiếu sau commit ⇒ trạng thái task là `blocked_author_identity`/`pending_author_review`, **không push** và **không đóng task**. Không sửa commit đã công khai theo cách che giấu lịch sử hoặc làm sai lệch attribution. Nếu có đóng góp của cộng tác viên bên thứ ba, phải tôn trọng quyền và yêu cầu ghi nhận của họ; phạm vi áp dụng của quy tắc cần được thống nhất với người đóng góp trước khi đưa thay đổi vào dự án.

---

## B. KIỂM SOÁT ĐỀ CƯƠNG SAU MỖI GIAI ĐOẠN

### B.1. Điều kiện bắt buộc để đóng giai đoạn G0–G12

Mỗi giai đoạn phải có **hai task rà soát**, thực hiện sau các task chuyên môn và trước Gate:

1. **`REV-Gx-01` — Đối chiếu thực tế với đề cương:** so sánh phạm vi dữ liệu, phương pháp, giả định, nguồn lực, thời hạn, đầu ra, rủi ro, phụ thuộc và tính hợp lệ của các đánh giá. Nêu rõ điều gì thay đổi, bằng chứng nào chứng minh thay đổi.
2. **`REV-Gx-02` — Quyết định và kiểm soát phiên bản:** lưu `docs/proposal_reviews/Gx_review.md` với kết luận; tạo bản đề cương mới **chỉ khi thật sự cần**, cập nhật `docs/proposal/CHANGELOG.md`, checklist/phụ thuộc và Issue tương ứng. Đây cũng là task bắt buộc phải commit/push.

**Quyết định chuẩn:** `KEEP` (đề cương vẫn phù hợp), `AMEND` (cần phiên bản đề cương mới), `BLOCK` (chưa được qua giai đoạn tiếp theo). Đối với phần mở rộng không triển khai, ghi `SKIP_OPTIONAL` kèm lý do, song vẫn thực hiện rà soát mối liên hệ với đề cương và bước tiếp theo.

- `KEEP`: lưu **vì sao không cần sửa**, căn cứ và phạm vi xem xét; không tạo phiên bản đề cương mới một cách hình thức.
- `AMEND`: ghi mục bị ảnh hưởng, lý do dựa trên số đo/log, thay đổi dự kiến, tác động tới các task đã hoàn thành, các artifact cần chạy lại; tạo tệp đề cương phiên bản tiếp theo và cập nhật link, không ghi đè âm thầm v6.
- `BLOCK`: ghi điều kiện còn thiếu và người chịu trách nhiệm; chưa sang giai đoạn kế tiếp hoặc chưa kết luận thực nghiệm cho đến khi tháo chặn.
- **Sau khi khóa cấu hình test ở G8:** không thay corpus, tokenizer, IDF, tham số SVD, cách tính metric hay H1 của E1 chỉ để làm kết quả đẹp hơn. Mọi thay đổi cần thiết được ghi vào `posthoc_changes.md` và nếu chạy thêm phải có `run_id`/giao thức mới, nhãn *exploratory*. Bản cấu hình khóa của E1 vẫn được giữ để báo cáo trung thực.

### B.2. Tín hiệu kích hoạt cập nhật đề cương

| Tín hiệu từ thực tế | Xem xét cập nhật phần nào |
|---|---|
| Tệp GIANT được giao khác 14 CSV đã khảo sát, quy mô DOI khác dự kiến | Phạm vi, §3, §5.2, tài nguyên, tiến độ |
| Parser gold không đạt ngưỡng hoặc fallback làm sai title | §5.2.4, tiêu chí corpus, điều kiện nghiệm thu |
| Tỷ lệ vector TF-IDF rỗng, OOV hoặc từ vựng vượt giả định ban đầu | §5.4–5.5, tham số pilot, giới hạn phương pháp |
| SVD không hội tụ, thiếu RAM, sai số chiếu cao, k hợp lệ thay đổi | §4.4–4.5, §5.6, §6.1 và ngân sách |
| Query set không đủ coverage, qrels `U` nhiều, pool thiếu ứng viên | §6.2–6.4, ngân sách chấm nhãn và giới hạn suy luận |
| Nguồn lực/thời hạn thay đổi hoặc E3/E4 không khả thi | Phạm vi phần mở rộng, §5.8, §8 |
| Sau test xuất hiện sai sót cần sửa | Nhật ký hậu kiểm, giới hạn, nhãn exploratory; **không hồi tố thay giao thức E1** |

### B.3. Mẫu biên bản lưu tại `docs/proposal_reviews/Gx_review.md`

```markdown
# REVIEW ĐỀ CƯƠNG SAU GIAI ĐOẠN Gx

- Giai đoạn: Gx — [tên]
- Ngày rà soát: [YYYY-MM-DD]
- Người thực hiện / người kiểm tra chéo: [...]
- Phiên bản đề cương trước rà soát: v[...]
- GitHub Issue / Pull Request: [...]
- Dữ liệu hoặc cấu hình đã khóa: [...]

## Đầu ra thực tế và bằng chứng
- Task đã hoàn thành: [...]
- Log, bảng kiểm tra, tệp số liệu, đường dẫn: [...]
- Task tồn đọng / chưa có bằng chứng: [...]

## Đối chiếu đề cương
| Hạng mục | Dự kiến trong đề cương | Thực tế | Có cần điều chỉnh? |
|---|---|---|---|
| Dữ liệu và phạm vi | [...] | [...] | [...] |
| Thuật toán, công thức, tham số | [...] | [...] | [...] |
| Đánh giá, nhãn, dữ liệu test | [...] | [...] | [...] |
| Nguồn lực, tiến độ và rủi ro | [...] | [...] | [...] |

## Quyết định
- Trạng thái: KEEP / AMEND / BLOCK / SKIP_OPTIONAL
- Lý do và căn cứ: [...]
- Mục bị ảnh hưởng: [...]
- Hành động / người phụ trách / hạn hoàn thành: [...]
- Có cần chạy lại task hoặc metric cũ không?: [...]
- Phiên bản đề cương sau rà soát (nếu có): [...]
- Quy tắc test lock và posthoc đã được tôn trọng?: [...]
- Commit / PR kiểm chứng: [...]
```

**Gate áp dụng cho mọi Gx:** đầu ra chuyên môn đạt mức của giai đoạn, hai task `REV-Gx-01/02` đã hoàn tất, có biên bản quyết định và **commit/push thực tế**. Khi `AMEND`, phải hoàn tất việc cập nhật phiên bản và đánh giá ảnh hưởng trước khi bước vào giai đoạn phụ thuộc.

---

## G0 — Chuẩn bị dự án và phạm vi dữ liệu (§3, §6.1, §8)

- [x] **G0-01 [P0]** Xác nhận bằng văn bản/ảnh chụp quy định phần GIANT do giảng viên giao (tên tệp, khoảng bản ghi, DOI hoặc tiêu chí lọc). **Bằng chứng:** `assigned_files.csv` và ghi chú xác nhận.
- [x] **G0-02 [P0]** Phân biệt rõ 14 CSV cục bộ đã khảo sát với **phân vùng chính thức** dùng trong báo cáo; không giả định chúng là một. **Bằng chứng:** trang `data_scope.md`.
- [x] **G0-03 [P0]** Phân công người phụ trách audit, parser/QA, thuật toán, qrels/đánh giá và phản biện báo cáo; xác định người kiểm tra chéo từng giai đoạn. **Bằng chứng:** `responsibilities.md`.
- [x] **G0-04 [P0]** Kiểm tra CPU, RAM, dung lượng ổ đĩa, môi trường Python, phiên bản scikit-learn, SciPy, NumPy; ghi hệ điều hành và dtype dự kiến. **Bằng chứng:** `environment.md`, `Dockerfile`, `requirements.txt`.
- [x] **G0-05 [P1]** Tạo thư mục làm việc và sơ đồ đường dẫn, tối thiểu: `data_raw/`, `data_processed/`, `audit/`, `parser_gold/`, `models/`, `queries/`, `qrels/`, `runs/`, `results/`, `report/`.
- [x] **G0-06 [P1]** Thiết lập quản lý phiên bản mã nguồn/cấu hình, quy ước seed, thời gian UTC và cách đánh số `run_id`. **Bằng chứng:** `README.md` và `code_commit`.
- [ ] **G0-07 [P1]** Kiểm tra giấy phép/điều kiện chia sẻ dữ liệu Harvard Dataverse; phân định tệp có thể nộp và tệp không được phát tán.
- [x] **G0-08 [P1]** Chốt thứ tự ưu tiên: **E1/E2 bắt buộc trước; E3/E4/BM25 tùy nguồn lực**, không làm phần mở rộng thay thế TF-IDF → SVD → LSA.
- [x] **G0-09 [P0]** Tạo GitHub repository cho mã nguồn và tài liệu được phép chia sẻ; xác định URL remote, tên repo, người sở hữu và quyền cộng tác. **Bằng chứng:** `docs/repository_setup.md`, repo URL hợp lệ.
- [ ] **G0-10 [P0]** Thiết lập nhánh `main` và quy tắc quản lý qua Issue/nhánh `task/<id>`/Pull Request; bật branch protection hoặc quy tắc review phù hợp với quy mô nhóm.
- [x] **G0-11 [P0]** Cấu hình `.gitignore` cho dữ liệu thô, file nhạy cảm, môi trường ảo, mô hình và embedding lớn; kiểm tra `git status` trước commit đầu tiên.
- [x] **G0-12 [P1]** Tạo `README.md`, hướng dẫn chạy kiểm thử tối thiểu, tiêu chí `Definition of Done` và quy ước commit rõ ràng theo loại thay đổi, liên kết task ID.
- [ ] **G0-13 [P1]** Cài kiểm tra tự động thích hợp (lint/format/test và secret scan khi có), ít nhất có bước `git diff --cached --check` và rà staged diff thủ công.
- [x] **G0-14 [P0]** Tạo thư mục `docs/proposal/`, `docs/proposal_reviews/`, `docs/evidence/`, `docs/decisions/`; đưa bản v6 vào kho như mốc tham chiếu, không ghi đè lịch sử.
- [ ] **G0-15 [P1]** Tạo GitHub Project/Issues tương ứng ID của checklist; quy định người kiểm tra chéo, tiêu chí đóng task, nơi lưu commit link và trạng thái `pending_push` khi cần.
- [x] **G0-16 [P0]** Xác nhận `GIT_AUTHOR_NAME` và `GIT_AUTHOR_EMAIL` của **bạn**; cấu hình Author cho repository, kiểm tra `git var GIT_AUTHOR_IDENT` và thử quy trình đối chiếu Author sau commit (trước push). **Bằng chứng:** `docs/repository_setup.md` ghi tên/email được phép công bố, không lưu credential/token; kiểm tra được metadata của commit thực tế.



### Rà soát bắt buộc sau G0 — kiểm soát tính phù hợp của đề cương

- [x] **REV-G0-01 [P0]** Đối chiếu đề cương hiện hành (§3, §6.1, §8) với kết quả **đã có bằng chứng**: Phân vùng GIANT, dữ liệu được giao, quy mô đội, quyền repo, cấu hình máy, lịch và ưu tiên E1/E2; xác định điều nào trong đề cương v6 chưa còn khả thi. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp.
- [x] **REV-G0-02 [P0]** Lập `docs/proposal_reviews/G0_review.md`, chọn `KEEP / AMEND / BLOCK`; Chốt phạm vi và nguồn lực, cập nhật đề cương/phụ thuộc nếu thay đổi; ghi quyết định ngay trước G1. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác.

**Gate G0:** Có phân vùng được xác nhận, người chịu trách nhiệm, môi trường chạy, nơi lưu bằng chứng và **danh tính Git `Author` của bạn đã xác nhận/cấu hình**. Ngoài đầu ra chuyên môn, bắt buộc hoàn thành review đề cương và đồng bộ commit của giai đoạn.

## G1 — Audit và xác thực GIANT (§5.2.1–5.2.3)

- [x] **D-01 [P0]** Liệt kê chính xác các file được giao và ghi `file_name`, `relative_path`, `file_version`, `file_size_bytes` vào `manifest.csv`.
- [x] **D-02 [P0]** Tính SHA-256 cho từng tệp và lưu kết quả để phát hiện thay đổi dữ liệu giữa các lượt chạy.
- [x] **D-03 [P0]** Dùng CSV parser hỗ trợ dấu phẩy trong field, dấu nháy kép escape và xuống dòng trong field; **không** dùng `split(',')` hoặc mặc định một newline = một bản ghi.
- [x] **D-04 [P0]** Xác minh schema: `doi`, `articleType`, `citationStyle`, `citationStringAnnotated`; kiểm tra cột trống cuối do dấu phẩy thừa và chỉ loại khi đã xác minh.
- [x] **D-05 [P0]** Đếm `row_count` hợp lệ, lỗi CSV, dòng/bản ghi bị loại và nguyên nhân **theo từng tệp**; không bỏ qua lỗi âm thầm.
- [x] **D-06 [P0]** Chuẩn hóa khóa DOI (trim, xử lý tiền tố `doi:` và DOI URL, lowercase ASCII cho khóa); luôn lưu `doi_raw`.
- [x] **D-07 [P0]** Đếm DOI duy nhất **toàn phân vùng**, phân biệt số DOI unique từng file với phép hợp DOI toàn cục; ghi DOI thiếu/sai định dạng.
- [x] **D-08 [P0]** Đếm số mã và tần suất `citationStyle`, `articleType`; đối soát tổng tần suất với tổng bản ghi có mã hợp lệ.
- [ ] **D-09 [P0]** Kiểm kê tình trạng `<title>` và lỗi XML nghiêm ngặt, tách số **parse lỗi** khỏi số **trích tiêu đề sai**.
- [x] **D-10 [P0]** Kiểm tra có khối style `0` và thứ tự style như mô tả v6 **trên phần dữ liệu thật được giao** trước khi dùng tối ưu chọn khối đầu.
- [ ] **D-11 [P0]** Lưu số liệu DOI/title dạng funnel: bản ghi đầu vào → DOI hợp lệ → DOI unique → có title → title hợp lệ → vector khác 0 → `N_index`.
- [x] **D-12 [P0]** Đối soát `total_rows = Σ(manifest.row_count)`; tổng style, số DOI và số dòng loại phải nhất quán theo đúng mẫu số.
- [ ] **D-13 [P0]** Chọn ngẫu nhiên DOI từ danh sách cuối để truy vết `DOI → file → record_number → citationStringAnnotated → title`. Mẫu 30 DOI hiện tại lấy trước khi có index cuối; xem `docs/proposal_reviews/G1_review.md`.
- [x] **D-14 [P1]** Lấy mẫu EDA theo bản ghi CSV hợp lệ/seed cố định; nếu phân tầng, ghi `N_h`, `n_h` và trọng số khi ước lượng tổng thể.
- [x] **D-15 [P0]** Xuất `manifest.csv`, `doi_audit.csv`, `style_counts.csv`, `audit_log.jsonl`, `audit_validation.md`; ghi rõ phép kiểm tra pass/fail.
- [x] **D-16 [P1]** Đối chiếu các số khảo sát **14 CSV cục bộ** trong v6 (63.364.642 bản ghi, 40.505 DOI, 39.765 tiêu đề sơ bộ) nhưng **không lấy chúng làm kết quả của phân vùng được giao** nếu phạm vi khác.

**Bằng chứng G1:** [audit CSV](../evidence/G1-csv-audit.md), [XML/title và truy vết](../evidence/G1-title-audit.md), [EDA sample](../evidence/G1-eda-sample.md).

### Rà soát bắt buộc sau G1 — kiểm soát tính phù hợp của đề cương

- [x] **REV-G1-01 [P0]** Đối chiếu đề cương hiện hành (§3, §5.2) với kết quả **đã có bằng chứng**: DOI duy nhất, số bản ghi, schema/CSV, citationStyle, lỗi XML, ước lượng tài nguyên và sự khác biệt giữa khảo sát 14 CSV với phân vùng chính thức. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp.
- [x] **REV-G1-02 [P0]** Lập `docs/proposal_reviews/G1_review.md`, chọn `KEEP / AMEND / BLOCK`; Nếu số liệu/giả định thay đổi, cập nhật phương án audit, khối lượng parser, phân vùng và tiến độ trước G2. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác. **Quyết định: BLOCK; gate G1 còn mở.**

**Gate G1:** Có dữ liệu chính thức, checksum, số đếm audit đáng tin cậy và log truy vết. Nếu dữ liệu chưa được xác nhận, dừng kết luận thực nghiệm chính. Ngoài đầu ra chuyên môn, bắt buộc hoàn thành review đề cương và đồng bộ commit của giai đoạn.

## G2 — Parser trích xuất title/metadata và gold độc lập (§5.2.4)

> **Chỉ đạo chủ dự án ngày 18/12/2026:** Bỏ qua kiểm tra thủ công từng mẫu và tiếp tục dùng phần tử `<title>` có sẵn trong GIANT. Đây là nguồn title cấu trúc, không phải qrels và không thay thế gold độc lập; độ chính xác parser chưa được xác minh. G2 vẫn mở. Xem [DEC-002](../decisions/DEC-002-dung-title-san-co.md).

- [ ] **P-01 [P0]** Xác định parser trích title, author, container-title, publisher; tắt DTD/external entity và giới hạn phục hồi XML để tránh đọc sai.
- [ ] **P-02 [P0]** Ưu tiên parse XML hợp lệ; khi lỗi chỉ phục hồi cặp `<title>...</title>` theo quy tắc cố định; không chấp nhận mọi chuỗi không rỗng làm title.
- [ ] **P-03 [P0]** Ghi trạng thái `parse_ok`, `recovered`, `missing_or_failed`, method/version/parser error cho từng record.
- [ ] **P-04 [P0]** Chia tầng theo `style 0`/`style dự phòng` × ba trạng thái parse; tính quy mô `N_h` từng tầng trước lấy mẫu.
- [ ] **P-05 [P0]** Chọn **mục tiêu 300 bản ghi**, xấp xỉ 150 chỉnh parser và 150 holdout; chia **theo DOI**, mọi style của một DOI trong cùng split.
- [ ] **P-06 [P1]** Khi đủ mẫu, đặt mục tiêu ≥20 holdout cho mỗi tầng không rỗng; nếu tầng ít hơn, ghi rõ số liệu và không suy rộng quá mức.
- [ ] **P-07 [P0]** Hai người gán nhãn độc lập **không xem đầu ra parser**: `title_text`, `not_present`, `unrecoverable`.
- [ ] **P-08 [P0]** Phân xử bất đồng, giữ nhãn của cả hai người, nhãn cuối và trích dẫn nguồn. **Bằng chứng:** `parser_gold.csv`.
- [ ] **P-09 [P0]** Chỉnh parser **chỉ trên tập chỉnh**; khóa version trước mở holdout. Nếu phải sửa sau khi xem holdout, đánh giá lại trên DOI holdout mới độc lập.
- [ ] **P-10 [P0]** Tính Exact Match (EM), token precision/recall/F1 (macro), extraction coverage, false acceptance; báo riêng từng tầng và nhóm style.
- [ ] **P-11 [P1]** Tính Wilson CI khi thỏa giả định mẫu độc lập/đồng trọng số; nếu có nhiều bản ghi/DOI dùng bootstrap theo **cụm DOI** và trọng số lấy mẫu phù hợp.
- [ ] **P-12 [P1]** Đối chiếu mục tiêu **EM ≥95% và macro token F1 ≥0,98** trên holdout; báo CI và số mẫu, không xem 95% là cận dưới đã được chứng minh nếu CI không hỗ trợ.
- [ ] **P-13 [P0]** Phân tích ít nhất 10 ca khó: title cắt ngắn, lẫn `container-title`, entity, thiếu cặp thẻ, title đa ngôn ngữ.
- [ ] **P-14 [P0]** Xuất `parser_eval.md`, `parser_gold.csv`, parser/error log và phiên bản parser; lập quy tắc xử lý khi không đạt ngưỡng kỹ thuật.
- [ ] **P-15 [P2]** Nếu chạy E3, kiểm định bổ sung các trường author, container-title, publisher; **không** lấy EM title làm bằng chứng cho các trường khác.


### Rà soát bắt buộc sau G2 — kiểm soát tính phù hợp của đề cương

- [ ] **REV-G2-01 [P0]** Đối chiếu đề cương hiện hành (§5.2.4, §5.3) với kết quả **đã có bằng chứng**: Độ chính xác trích title theo tầng, khoảng tin cậy, lỗi fallback, trường hợp thiếu title và tiêu chí chấp nhận corpus. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp.
- [ ] **REV-G2-02 [P0]** Lập `docs/proposal_reviews/G2_review.md`, chọn `KEEP / AMEND / BLOCK`; Nếu parser chưa đạt, mở Issue sửa/đánh giá lại; không xem bước tạo corpus là đã được phê duyệt khi chưa có bằng chứng. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác.

**Gate G2:** Có báo cáo holdout độc lập, phân tích lỗi và quyết định chấp nhận/giới hạn parser. Không tự ghi “đã đạt chuẩn” nếu gold chưa được gán nhãn. Ngoài đầu ra chuyên môn, bắt buộc hoàn thành review đề cương và đồng bộ commit của giai đoạn.

## G3 — Corpus, khử trùng DOI, tiền xử lý (§5.3–5.4)

- [x] **C-01 [P0]** Chọn **một bản đại diện/DOI**; ưu tiên `citationStyle=0` có title hợp lệ, có quy tắc fallback ổn định khi thiếu.
- [ ] **C-02 [P0]** Log `title_conflict` khi một DOI có nhiều title; không gộp hai DOI khác nhau chỉ vì title giống nhau.
- [x] **C-03 [P0]** Tạo corpus **Title-only** (T) cho E1; lưu `normalized_doi`, `title_raw`, `title_clean`, source file/record/style, extraction_method và exclusion_reason.
- [ ] **C-04 [P0]** Xác nhận ngôn ngữ, độ dài token, tỷ lệ title rỗng/đa ngôn ngữ; giới hạn truy vấn chính là tiếng Anh theo v6.
- [ ] **C-05 [P0]** Chốt chuẩn Unicode NFC/NFKC, lowercase, khoảng trắng và dấu câu; kiểm thử ký hiệu `SVD`, `AI`, `R`, `C++`, từ ghép khoa học.
- [ ] **C-06 [P0]** Chốt tokenizer; ghi rõ việc token một ký tự/ký hiệu có được giữ hay không; minh họa ít nhất 10 bản ghi trước–sau.
- [ ] **C-07 [P1]** Quy định cách loại URL/DOI/năm/trang và stopwords; ghi lý do giữ từ chuyên môn, không lọc bỏ âm thầm.
- [ ] **C-08 [P1]** Quy định `min_df`, `max_df`, n-gram, lemmatization (nếu có), giới hạn feature; lựa chọn trên pilot/development **không xem test**.
- [ ] **C-09 [P0]** Khóa hàm tiền xử lý để tài liệu và truy vấn dùng cùng chuẩn hóa/tokenizer; lưu phiên bản cấu hình.
- [x] **C-10 [P0]** Báo cáo số DOI qua mỗi bước lọc, cả lý do loại và ánh xạ DOI ↔ dòng ma trận; không để mất thứ tự sau sort/filter.
- [ ] **C-11 [P2]** Đối chứng E3: tạo Full-reference cleaned (R) từ cùng bản đại diện, gồm title/author/source/publisher; bỏ DOI/URL/năm/tập/kỳ/trang theo v6.

**Bằng chứng corpus:** [G3–G4 corpus và TF-IDF trên current_14](../evidence/G3-G4-corpus-tfidf-current-14.md). Các mục tiền xử lý/ngôn ngữ còn lại và review G3 vẫn mở; title chưa được kiểm định độc lập.


### Rà soát bắt buộc sau G3 — kiểm soát tính phù hợp của đề cương

- [ ] **REV-G3-01 [P0]** Đối chiếu đề cương hiện hành (§3.1–3.3, §5.3–5.4) với kết quả **đã có bằng chứng**: Khác biệt giữa corpus thực và giả định Title-only, DOI xung đột, ngôn ngữ, token khoa học, rơi rụng dữ liệu và tiền xử lý. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp.
- [ ] **REV-G3-02 [P0]** Lập `docs/proposal_reviews/G3_review.md`, chọn `KEEP / AMEND / BLOCK`; Điều chỉnh quy tắc lọc/đơn vị tài liệu trước khi fit TF-IDF; ghi task downstream cần chạy lại. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác.

**Gate G3:** Mỗi hàng chỉ mục truy vết được về DOI và tài liệu nguồn; corpus T ổn định, không có thay đổi tiền xử lý dựa trên kết quả test. Ngoài đầu ra chuyên môn, bắt buộc hoàn thành review đề cương và đồng bộ commit của giai đoạn.

## G4 — Ma trận TF-IDF, tính tay và kiểm tra ma trận thưa (§4.2–4.3, §5.5)

- [x] **TF-01 [P0]** Ghi cấu hình TF-IDF: đề xuất ban đầu `ngram_range=(1,1)`, `min_df=2`, `max_df=0.95`, `max_features=30000`, `sublinear_tf=True`, `smooth_idf=True`, `norm='l2'`; đây **chưa phải** tham số tối ưu.
- [x] **TF-02 [P0]** Định nghĩa `N_fit` (tài liệu học vocabulary/IDF) khác `N_index` (tài liệu vector TF-IDF khác 0 sau lọc).
- [x] **TF-03 [P0]** Trình bày TF: `0` nếu count=0, còn lại `1+ln(count)`; IDF: `ln((1+N_fit)/(1+df))+1`.
- [x] **TF-04 [P0]** Áp dụng chuẩn L2 theo **tài liệu**; nêu rõ trước/sau chuẩn hóa và hướng ma trận `A = term × document`, `X = A.T` khi dùng scikit-learn.
- [x] **TF-05 [P0]** Dựng `TfidfVectorizer` trên corpus đã chốt; lưu vocabulary, IDF, tokenizer/params và mapping hàng–DOI.
- [x] **TF-06 [P0]** Đếm số hàng vector 0; nếu loại **sau fit** không tự thay `N_fit` bằng `N_index` hoặc fit lại ngầm.
- [x] **TF-07 [P0]** Xuất shape `X = (N_index, m)`, `nnz`, density và số byte `data/indices/indptr`; giữ CSR/CSC, không dense hóa toàn corpus.
- [x] **TF-08 [P0]** Làm ví dụ 3 tài liệu trong v6: `svd matrix retrieval`; `lsa svd retrieval`; `tfidf retrieval matrix`.
- [x] **TF-09 [P0]** Đối chiếu IDF toy: từ có `df=2` → khoảng **1,2877**, `df=1` → **1,6931**, `retrieval` có `df=3` → **1,0000**.
- [x] **TF-10 [P0]** Viết ma trận từ × tài liệu **5 × 3** trước L2, tính thủ công ít nhất 5 ô, rồi tính cột d1 L2 có `[0,6198; 0,6198; 0,4813; 0; 0]` theo thứ tự từ trong v6.
- [x] **TF-11 [P0]** Kiểm tra mô hình không có `NaN/inf`; vector tài liệu không rỗng đạt chuẩn L2 gần 1; mapping DOI không bị đảo.
- [ ] **TF-12 [P0]** Xác minh `vectorizer.transform(query)` dùng vocabulary/IDF **đã fit**, không fit lại trên câu truy vấn.
- [ ] **TF-13 [P1]** Báo cáo tác động `min_df ∈ {1,2,5}` trên pilot tới vocabulary, số vector rỗng, coverage và ma trận; không chọn vì test được điểm cao hơn.
- [ ] **TF-14 [P1]** Lưu `tfidf_config.json`, model vectorizer, `tfidf_toy.md`, `tfidf_audit.csv` và checksum corpus/DOI list.

**Bằng chứng TF-IDF:** [G3–G4 corpus và TF-IDF trên current_14](../evidence/G3-G4-corpus-tfidf-current-14.md), [đối chiếu toy TF-IDF/SVD](../evidence/G4-G5-toy-math.md). `transform(query)`, khảo sát tham số và rà soát G4 vẫn mở.


### Rà soát bắt buộc sau G4 — kiểm soát tính phù hợp của đề cương

- [ ] **REV-G4-01 [P0]** Đối chiếu đề cương hiện hành (§4.2–4.3, §5.5) với kết quả **đã có bằng chứng**: N_fit/N_index, IDF, shape/nnz, mật độ sparse, tỷ lệ vector 0, vocabulary, ràng buộc RAM và chất lượng ví dụ tính tay. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp.
- [ ] **REV-G4-02 [P0]** Lập `docs/proposal_reviews/G4_review.md`, chọn `KEEP / AMEND / BLOCK`; Nếu phải đổi min_df/tokenizer/feature cap, nêu căn cứ pilot và đánh giá ảnh hưởng đến kết quả dự kiến của SVD. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác.

**Gate G4:** Có ma trận TF-IDF thực trên GIANT đã giao, công thức trùng cấu hình, ví dụ tính tay được đối chiếu và mọi hàng ánh xạ đúng DOI. Ngoài đầu ra chuyên môn, bắt buộc hoàn thành review đề cương và đồng bộ commit của giai đoạn.

## G5 — Truncated SVD/LSA và kiểm chứng toán học (§4.4–4.5, §5.5.2, §5.6)

- [ ] **SV-01 [P0]** Nêu rõ SVD `A = U Σ Vᵀ`, `A_k = U_k Σ_k V_kᵀ` và kích thước: `U_k(m,k)`, `Σ_k(k,k)`, `V_kᵀ(k,n)`.
- [ ] **SV-02 [P0]** Giải thích định lý Eckart–Young–Mirsky cho **truncated SVD chính xác**; không gọi output randomized SVD là nghiệm tối ưu tuyệt đối.
- [x] **SV-03 [P0]** Tính SVD **chính xác trên toy** sau L2; đối chiếu các giá trị kỳ dị xấp xỉ `1,3659; 0,9050; 0,5616` của v6.
- [x] **SV-04 [P0]** Tái dựng toy ở hạng 1 và 2; đối chiếu `R_2≈0,8949`, `E_2≈0,3242` và `E_2 ≤ E_1`; giải thích giá trị âm trong xấp xỉ hạng thấp.
- [x] **SV-05 [P0]** Fit `TruncatedSVD` trên ma trận sparse thực, lưu solver (`randomized`/`arpack`), `n_iter`, `n_oversamples`, dtype, random_state, phiên bản thư viện và thời gian.
- [ ] **SV-06 [P0]** Thử các `k ∈ {25,50,100,200}` hợp lệ trên **development**, không chọn k bằng test.
- [ ] **SV-07 [P0]** Dùng `W = components_.T`, tài liệu `XW` và truy vấn `qᵀW`; bảo đảm vector tài liệu/truy vấn ở **cùng** không gian tọa độ.
- [x] **SV-08 [P0]** Chuẩn hóa L2 embedding khi tính cosine; ghi trường hợp vector chiếu có norm bằng 0.
- [x] **SV-09 [P1]** Tính `R_k^proj = ||XW||²_F / ||X||²_F`, `E_k^proj = sqrt(max(0,1−R_k^proj))`; không nhầm với `explained_variance_ratio_`.
- [x] **SV-10 [P0]** Lưu model SVD, `components_`, `singular_values_`, embedding và bảng `(k, R_k, E_k, fit_time)`.
- [ ] **SV-11 [P1]** Phân tích k quá nhỏ mất từ hiếm, k quá lớn tăng chi phí; không mặc định năng lượng giữ lại cao là nDCG cao.

**Bằng chứng SVD:** [G5 embedding thăm dò trên current_14](../evidence/G5-lsa-pilot-current-14.md), [đối chiếu toy TF-IDF/SVD](../evidence/G4-G5-toy-math.md). `k` chưa được chọn trên development; phép chiếu query, truy xuất và review G5 vẫn mở.


### Rà soát bắt buộc sau G5 — kiểm soát tính phù hợp của đề cương

- [ ] **REV-G5-01 [P0]** Đối chiếu đề cương hiện hành (§4.4–4.5, §5.5.2, §5.6) với kết quả **đã có bằng chứng**: Giá trị kỳ dị toy, sai số ma trận, tính trực chuẩn, solver, thời gian fit, tài nguyên và lưới k còn hợp lệ. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp.
- [ ] **REV-G5-02 [P0]** Lập `docs/proposal_reviews/G5_review.md`, chọn `KEEP / AMEND / BLOCK`; Nếu k/solver thay đổi, quyết định trước khi chạy development/test, giữ nguyên diễn giải SVD xấp xỉ. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác.

**Gate G5:** Toy và dữ liệu thực có phép phân rã/chiếu đúng; k lựa chọn chỉ dùng development; không tái dựng ma trận dense khổng lồ. Ngoài đầu ra chuyên môn, bắt buộc hoàn thành review đề cương và đồng bộ commit của giai đoạn.

## G6 — Truy vấn và hai hệ thống E1_T0/E1_T1 (§5.7–5.8)

- [ ] **Q-01 [P0]** Xây `E1_T0`: vector TF-IDF truy vấn → cosine với ma trận TF-IDF tài liệu → Top-K.
- [ ] **Q-02 [P0]** Xây `E1_T1`: `vectorizer.transform(query)` → chiếu SVD → cosine với embedding tài liệu → Top-K.
- [ ] **Q-03 [P0]** Khóa **cùng corpus, vocabulary, IDF, tập truy vấn và mapping DOI** cho hai hệ thống; khác biệt chỉ là bước SVD/LSA.
- [ ] **Q-04 [P0]** Xếp hạng cosine giảm dần; nếu bằng điểm, dùng DOI chuẩn hóa tăng dần để tái lập.
- [ ] **Q-05 [P0]** Trả Top-5 và Top-10 gồm DOI, title, similarity, nguồn tệp và style; không trả nhiều bản trùng DOI.
- [ ] **Q-06 [P0]** Truy vấn có TF-IDF vector 0 → trả rỗng, ghi lý do; không bịa kết quả. LSA query vector 0 sau chiếu → báo riêng.
- [ ] **Q-07 [P0]** Kiểm tra mọi DOI trong Top-K thuộc corpus đã khóa và truy về bản ghi nguồn.
- [ ] **Q-08 [P1]** Tạo 3–5 ví dụ truy vấn demo, so sánh hai danh sách Top-K và giải thích bằng từ khóa/latent similarity.
- [ ] **Q-09 [P1]** Kiểm thử OOV: unigram coverage, feature coverage, query zero-vector, latent zero-vector theo cả L/P/S trên **mọi truy vấn**.
- [ ] **Q-10 [P1]** Ghi chẩn đoán tại `query_diagnostics.csv` và lưu đầu ra tại `runs.csv`/tệp ranking theo `run_id`.

**Tiến độ hiện tại:** `scripts/retrieve_query.py` đã triển khai đường truy vấn TF-IDF/LSA, OOV, zero-vector và tie-break DOI. `queries/` hiện có bản nháp chưa duyệt/chưa khóa; `qrels/` chưa có nhãn. Chưa chạy ranking thực và Q-01–Q-10 vẫn mở.


### Rà soát bắt buộc sau G6 — kiểm soát tính phù hợp của đề cương

- [ ] **REV-G6-01 [P0]** Đối chiếu đề cương hiện hành (§5.7–5.8, §6.2) với kết quả **đã có bằng chứng**: Top-K từ DOI thật, quy tắc tie-break, đồng nhất phép chiếu, query zero/OOV và khả năng chạy hai mô hình trên cùng corpus. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp.
- [ ] **REV-G6-02 [P0]** Lập `docs/proposal_reviews/G6_review.md`, chọn `KEEP / AMEND / BLOCK`; Điều chỉnh giao diện/truy vấn chỉ dựa trên lỗi kỹ thuật/pilot; không chọn lại thiết lập vì biết kết quả test. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác.

**Gate G6:** Hai hệ thống hoạt động thật trên cùng GIANT corpus, truy vấn mẫu có thể tái hiện, không nhầm cơ sở chiếu giữa query/document. Ngoài đầu ra chuyên môn, bắt buộc hoàn thành review đề cương và đồng bộ commit của giai đoạn.

## G7 — Thiết kế query set, gán nhãn và khóa split (§6.2.1–6.2.3)

- [x] **EV-01 [P1]** Soạn **40 truy vấn** và `information_need`: 10 development (4 L, 3 P, 3 S), 30 test (10 L, 10 P, 10 S).
- [x] **EV-02 [P1]** Định nghĩa L = lexical, P = paraphrase, S = specialized; bảo đảm P thực sự đổi cách diễn đạt, không chỉ đảo vị trí từ.
- [x] **EV-03 [P1]** Khóa `information_need_id`, `query_id`, `query_text`, `category`, `split`, người soạn, thời điểm và quy tắc lựa chọn trước khi xem thứ hạng. Bằng chứng: [query set v1](../evidence/G7-query-set-current-14-v1.md) và manifest SHA-256.
- [x] **EV-04 [P1]** Đưa các paraphrase của cùng một information need vào **cùng split**, không cho chủ đề gần trùng rò rỉ giữa dev/test.
- [x] **EV-05 [P1]** Khảo sát độ phủ chủ đề trong corpus nhằm chọn truy vấn có thể đánh giá; không loại truy vấn chỉ vì LSA đạt điểm thấp.
- [x] **EV-06 [P1]** Viết sổ tay gán nhãn: `0` không liên quan, `1` liên quan một phần, `2` liên quan rõ, `U` thiếu chứng cứ; có ví dụ minh họa.
- [x] **EV-07 [P1]** Quy định trường chứng cứ được phép nhìn (chỉ title) và cách xử lý `U` trước khi gán nhãn.
- [x] **EV-08 [P1]** Thiết kế màn hình/tệp chấm mù v1.2, ẩn model/điểm similarity/rank; chủ dự án là người gán nhãn duy nhất, `lsa-reviewer-2` chỉ audit read-only sau khi lưu nhãn. Form không có ô nhập rationale; lý do sửa `rel_final` vẫn bắt buộc. Có nút dịch title tùy chọn qua MyMemory, chỉ gửi title hiện tại khi bấm; bản dịch không phải chứng cứ, title gốc vẫn là căn cứ. Bằng chứng: 393 dòng screen, mapping tách biệt, 393 title dưới giới hạn 500 byte và giao diện local/API đã kiểm tra.
- [x] **EV-09 [P1]** Lưu qrels theo `query_id–normalized_doi` với `rel_rater2` để trống; `evidence_source=title_clean`; lưu review log riêng và change log append-only cho mọi lần sửa `rel_final`. Đủ 393/393 judgment, 20 owner action, review log và change log. Chủ dự án đã duyệt/đóng băng qrels v`qrels_dev_current_14_q40_v1_2026-12-18` (393 cặp); SHA-256 `f9baf838c2b025103f492ee5a2ed69f283bb0c73d8a4b16e270c02e6e5360720`. Qrels và mapping cấp bản ghi giữ local, không commit. Script xuất qrels `528773a`; script đóng băng/evidence `ee86419` (đã push `main`).
- [x] **EV-10 [P1]** Xuất `queries.csv`, sổ tay annotation, `query_set_id`, seed và `frozen_at`; seed ghi `null` kèm lý do vì bộ query được biên tập thủ công.

**Bằng chứng G7:** query set đã được chủ dự án duyệt/khóa và có [manifest/checksum](../../queries/query_set_current_14_v1_manifest.json); giao thức AMEND [`QREL-ONE-HUMAN-AUDIT-v1.2`](Phu_luc_giao_thuc_qrels_v1.2.md), [hướng dẫn](../evidence/G7-huong-dan-qrels-v1.2.md), [review](../proposal_reviews/G7_review.md) và [báo cáo pool development](../evidence/G7-dev-pool-current-14-q40-v1.md). Pool 393 cặp, screen/mapping 393 mã mù, UI local đã chạy kiểm tra; container không đọc được mapping. Có 393/393 nhãn hợp lệ và audit read-only đủ 393: 373 `no_issue`, 11 `owner_review_needed`, 9 `insufficient_evidence`. Cả 20/20 outcome bị gắn cờ đã có owner action; không còn mục chờ phản hồi. Qrels được chủ dự án duyệt/đóng băng, 393 cặp; SHA-256 `f9baf838c2b025103f492ee5a2ed69f283bb0c73d8a4b16e270c02e6e5360720`. `rel_rater2` trống; qrels/manifest/DOI mapping không commit. G7 đã PASS; G8 đã chọn và khóa k=50; chưa dùng test. Có 2/10 dev query complete-case và 8 unresolved-U. Công bố giới hạn một người gán nhãn, audit `independence=limited`, và việc không lưu rationale từng nhãn; không xem agent là rater thứ hai.


### Rà soát bắt buộc sau G7 — kiểm soát tính phù hợp của đề cương

- [x] **REV-G7-01 [P0]** Đối chiếu đề cương hiện hành (§6.2.1–6.2.3) với kết quả **đã có bằng chứng**: Số lượng query L/P/S, sự độc lập của các information needs, bộ nhãn 0/1/2/U, nguồn chứng cứ và ngân sách gán nhãn. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp.
- [x] **REV-G7-02 [P0]** Lập `docs/proposal_reviews/G7_review.md`, chọn `KEEP / AMEND / BLOCK`; Nếu qrels/test chưa khả thi, cập nhật kế hoạch đánh giá và khóa lại trước G8; ghi mọi ngoại lệ. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác.

**Gate G7:** Bộ truy vấn được khóa trước khi xem test; mọi nhãn có nguyên tắc và có thể audit. Ngoài đầu ra chuyên môn, bắt buộc hoàn thành review đề cương và đồng bộ commit của giai đoạn.

## G8 — Development, chọn k và khóa test (§6.2.2, §6.4)

- [x] **DEV-01 [P1]** Với **10 dev**, chạy `E1_T0` và `E1_T1` tại mọi k đã chốt; hợp **Top-10 theo DOI** của tất cả cấu hình tạo pool development. Pool 393 cặp; xem [bằng chứng](../evidence/G7-dev-pool-current-14-q40-v1.md), commit evidence `74da6c9`.
- [x] **DEV-02 [P1]** Che nguồn pool; chủ dự án chấm mù theo `QREL-ONE-HUMAN-AUDIT-v1.2`; `rel_rater2` để trống; sau khi lưu nhãn, `lsa-reviewer-2` audit read-only; không coi đây là hai rater và không tính agreement. Dịch title là tùy chọn, không thay thế title gốc làm căn cứ. Bằng chứng: 393/393 nhãn hợp lệ; auditor read-only đã xem đủ pool và ghi 373 `no_issue`, 11 `owner_review_needed`, 9 `insufficient_evidence` vào review log cục bộ. Chủ dự án đã xử lý 20/20 outcome và duyệt qrels frozen; chưa tính metrics. Commit audit ban đầu: `0e620be` (đã push `main`).
- [x] **DEV-03 [P1]** Kiểm tra mọi DOI trong Top-10 ứng viên có nhãn cuối hợp lệ hoặc trạng thái `U` được ghi rõ. Đối chiếu pool và mapping đủ 393/393 cặp; tất cả có nhãn `0/1/2/U` hợp lệ. Bằng chứng local: manifest qrels draft; export/validation script [`export_g7_qrels.py`](../../scripts/export_g7_qrels.py), commit `528773a` đã push.
- [x] **DEV-04 [P1]** Dùng chung 2/10 query `complete_case` (`DEV-S-02`, `DEV-S-03`) cho T0 và mọi k T1; 8 query còn U. Không có query thiếu nhãn hoặc pool rỗng.
- [x] **DEV-05 [P1]** Tính pooled nDCG@10 cho từng k với IDCG từ toàn bộ pool frozen 393 cặp; chi tiết và summary hash trong [bằng chứng G8](../evidence/G8-development-selection-current-14-q40-v1.md).
- [x] **DEV-06 [P1]** Chọn `k=50`, mean nDCG@10 `0.0975945`, cao nhất trong các LSA candidate; áp dụng tie rule k nhỏ hơn nếu hòa. Chủ dự án đã duyệt.
- [x] **DEV-07 [P1]** Leave-one-query-out cho kết quả k50 (bỏ S-02) và k25 (bỏ S-03); lựa chọn chỉ ổn định 1/2 fold. Hạn chế do 2 query complete-case được công bố trong evidence G8.
- [x] **DEV-08 [P0]** Khóa TF-IDF/SVD, corpus DOI, query set, Pool A/U policy, metrics/H1, bootstrap, tie-break, ngưỡng vector và run IDs trước khi test; xem [`experiment_config.lock.json`](../../config/experiment_config.lock.json).
- [x] **DEV-09 [P0]** Tạo [`experiment_config.lock.json`](../../config/experiment_config.lock.json) với corpus/hash, cấu hình TF-IDF/SVD, query set, development pool/qrels, run IDs và code commit; lock hiện hành `v1_1`, SHA-256 `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57`, cập nhật trước test ở commit `b4e19af`.
- [x] **DEV-10 [P1]** Tạo [`posthoc_changes.md`](../../posthoc_changes.md); tại lúc khóa chưa có post-hoc change sau test. Mọi phân tích sau khi xem test phải được ghi rõ là exploratory.


### Rà soát bắt buộc sau G8 — kiểm soát tính phù hợp của đề cương

- [x] **REV-G8-01 [P0]** Đối chiếu v6 với kết quả development: chỉ 2/10 complete-case; k50 được chọn nhưng LOO đổi sang k25 khi bỏ S-03; test chưa chạy. Rủi ro và giới hạn ghi tại [G8 review](../proposal_reviews/G8_review.md).
- [x] **REV-G8-02 [P0]** Lập [G8 review](../proposal_reviews/G8_review.md), quyết định `KEEP`; giữ nguyên H1, metrics và ngưỡng v6; khóa corpus, query set, Pool A/U, run IDs trước khi mở G9. Chưa có ranking test.

**Gate G8:** PASS — `k=50` đã khóa cho E1 test, có qrels development và biên bản lựa chọn. Config lock hiện hành `v1_1`, SHA-256 `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57`; commit ghi trong history.

## G9 — Test chính E1, pooling, qrels và trạng thái truy vấn (§6.2.2–6.2.3)

**Bằng chứng hiện có:** [Pool A, qrels frozen, audit, eligibility và metrics](../evidence/G9-test-pool-current-14-q40-v1.md); 585 cặp. Qrels `qrels_test_current_14_q40_v1_2026-12-19`, SHA-256 `ebe552fe29c7e8ac04626c6516ce28fa7ef377a671bb6e2f239a0b334921aa34`. Freeze ban đầu diễn giải “Tiếp tục” là chỉ dẫn cho phép; chủ dự án xác nhận tường minh đúng hash lúc 2026-12-19 04:30:27 UTC, sau metrics summary lúc 01:06:10 UTC. Biên nhận bổ sung có checksum trong evidence; xác nhận không ghi lùi ngày và không được xem là phê duyệt trước metrics. Reviewer độc lập duyệt có ghi chú; chi tiết tại [G9 review](../proposal_reviews/G9_review.md).

**Tiến độ owner review:** 585/585 nhãn đã lưu; `lsa-reviewer-2` audit read-only đủ 585 (546 `no_issue`, 37 `insufficient_evidence`, 2 `owner_review_needed`). Theo chỉ dẫn chủ dự án, 39/39 outcome bị gắn cờ đã đổi sang `U`, có change log và owner response. Qrels đã đóng băng và metrics đã chạy; 7/30 query complete-case, thấp hơn ngưỡng H1 24/30. Kết quả và giới hạn ở bằng chứng G9.

- [x] **TE-01 [P1]** Chạy đúng 30 test query với `E1_T0/E1_T1` đã khóa k=50, không đổi corpus, tokenizer, IDF, seed hoặc tie-break. 600 dòng Top-10; cấu hình và hash ở [bằng chứng G9](../evidence/G9-test-pool-current-14-q40-v1.md).
- [x] **TE-02 [P1]** Tạo Pool A từ union Top-10 của `E1_T0` và `E1_T1_k50` theo DOI; pool có 585 cặp duy nhất, đủ 30 query.
- [x] **TE-03 [P1]** Gộp DOI trùng trong pool và giữ 600 `source_run_id/source_rank` rows để audit; ranking, DOI và mapping chỉ lưu local, không commit.
- [x] **TE-04 [P1]** Theo `QREL-ONE-HUMAN-AUDIT-v1.2`: chủ dự án gán nhãn mù duy nhất, `rel_rater2` để trống; audit read-only ghi log riêng. Metrics chạy trên hash qrels frozen; xác nhận tường minh đúng hash được chủ dự án gửi sau metrics và được ghi thành ratification bổ sung, không backdate. Kết quả được báo là conditional/owner-ratified-after-results; công bố không có agreement/rationale từng dòng và bản dịch title không là chứng cứ.
- [x] **TE-05 [P1]** Tạo `evaluation_eligibility.csv` cho đủ 30 test query với `empty_pool`, `missing_label`, `unresolved_u`, `complete_case`; chi tiết trong evidence G9.
- [x] **TE-06 [P1]** Không có `missing_label`: 585/585 pool pairs có judgment hợp lệ; chưa có giá trị thiếu nào bị coi là 0.
- [x] **TE-07 [P1]** IDCG=0 được quy ước nDCG=0; số query IDCG=0: complete-case 0, `U→0` 9, `U→1` 0, `U→2` 0.
- [x] **TE-08 [P1 — N/A, điều kiện không phát sinh]** Không có mô hình trả kết quả rỗng trên query hợp lệ có pool chung: cả hai run đều có 10/10 kết quả cho 30 query. Vì vậy không có trường hợp để thực thi quy tắc điểm 0; không suy diễn rằng nhánh xử lý empty-run đã được thực nghiệm.
- [x] **TE-09 [P1]** Ghi `empty_pool=0/30`; cả 30 query đều có kết quả/pool, nên không query nào bị loại vì empty pool.
- [x] **TE-10 [P1]** Báo pooled nDCG trên cùng 7 query `complete_case` cho hai mô hình; nDCG@10 lần lượt 0,7442 (TF-IDF) và 0,1564 (LSA k=50).
- [x] **TE-11 [P1]** Tính ba kịch bản đồng nhất `U→0/1/2` trên cùng 30 query và cùng cặp query–DOI cho cả hai mô hình; kết quả và CI ở bằng chứng G9.
- [x] **TE-12 [P1]** Ghi đủ 30 query: 7 complete-case, 23 unresolved-U, 0 missing, 0 empty; L/P/S lần lượt 2/8, 1/9, 4/6 (complete/unresolved). Mẫu số mỗi kịch bản U là 30.


### Rà soát bắt buộc sau G9 — kiểm soát tính phù hợp của đề cương

- [x] **REV-G9-01 [P0]** Reviewer `lsa-reviewer-2` đã đối chiếu §6.2/§6.4, qrels, 30 query, U/empty_pool, nguồn nhãn, ranking/config, hash và metrics ở chế độ read-only. Ghi chú gồm mức độc lập giới hạn, ratification sau metrics, parser gold chưa xác nhận, phạm vi dữ liệu theo xác nhận owner và chênh 39.765/39.800.
- [x] **REV-G9-02 [P0]** Lập [G9 review](../proposal_reviews/G9_review.md), quyết định `KEEP` (reviewer: approve with notes). Không đổi phương pháp, qrels, nhãn, metrics, H1 hoặc ngưỡng sau test; ghi rõ owner-ratified-after-results.

**Gate G9:** PASS có ghi chú. Ranking, qrels và metrics được giữ nguyên; reviewer xác nhận tính nhất quán kỹ thuật. Báo cáo phải ghi rõ owner ratify hash sau metrics, chỉ 7/30 complete-case, phương pháp một người gán nhãn, parser gold chưa xác nhận và phạm vi corpus cục bộ. Kết quả không hỗ trợ H1.

## G10 — Metrics, thống kê, độ nhạy, OOV và hiệu năng (§6.3–6.4)

**Bằng chứng metrics/coverage/hiệu năng và bảng A/A0/B/C1/C3/C4/D/D2/E:** [G10 E1 trên 40 query đã khóa](../evidence/G10-metrics-performance-current-14-q40-v1.md). Các output chi tiết giữ local. Reviewer `lsa-reviewer-2` đã rà read-only và duyệt có ghi chú; biên bản tại [G10 review](../proposal_reviews/G10_review.md).

- [x] **M-01 [P1]** Tính `DCG@10`, `IDCG@10` từ toàn Pool A dưới cùng kịch bản và pooled nDCG; IDCG=0 được quy ước nDCG=0.
- [x] **M-02 [P1]** Tính `P@5` theo nhãn 1/2 là liên quan và `MRR@10` theo thứ hạng kết quả liên quan đầu tiên.
- [x] **M-03 [P1]** Tính Δ ghép cặp từng query, trung bình, trung vị và thắng/hòa/thua cho complete-case và từng kịch bản U.
- [x] **M-04 [P1]** Bootstrap ghép cặp 10.000 lần, seed 42, percentile CI 95%, lấy mẫu theo cụm `information_need_id`.
- [x] **M-05 [P1]** Tính breakdown L/P/S cùng số query hợp lệ, nDCG hai hệ và Δ; complete-case mỗi nhóm chỉ có L=2, P=1, S=4 nên không khái quát.
- [x] **M-06 [P1]** Tính Δ cho `U→0/1/2` trên 30 query; đây là ba kịch bản đồng nhất, không đại diện mọi cách gán U.
- [x] **M-07 [P1]** Đối chiếu H1 nội bộ v6: 7/30 complete-case; CI complete-case Δ `[-0,8128; -0,3236]`; các Δ U đều âm và trải `0,2222` > `0,02`.
- [x] **M-08 [P1]** Không đạt tiêu chí H1; kết luận “chưa đủ bằng chứng hỗ trợ H1”, không tuyên bố LSA thắng.
- [x] **M-09 [P1]** Báo OOV/coverage và vector query 0 cho 40 query và L/P/S. 7/272 unigram và 7/272 feature là OOV; 0/40 TF-IDF-zero, 0/40 LSA-zero. Chi tiết theo split/category ở G10 evidence.
- [x] **M-10 [P1]** Báo thời gian offline đọc/parser/TF-IDF/SVD/lưu index và online end-to-end. G1 audit+title parser 407,567 s; corpus/title 292,644 s; TF-IDF 0,729 s; SVD 0,565 s. Tổng tham chiếu các profile riêng: E1_T0 ≈700,940 s; E1_T1 ≈701,505 s. Online hot-query end-to-end đã có ở M-11; cold-start chưa đo và được ghi là giới hạn.
- [x] **M-11 [P1]** Đo online p50/p95 trên cùng 40 query, 5 warm-up và 30 lần lặp/query; lưu CPU/RAM, dtype và điều kiện Docker. Top-10 profile khớp 80/80 run gốc.
- [x] **M-12 [P1]** Đo CSR TF-IDF array `2.887.992` byte so với embedding+components `array.nbytes=12.116.000` byte; tách riêng header file `.npy`; đo peak RSS cho corpus/TF-IDF/SVD/online. LSA dùng nhiều byte array hơn CSR trong cấu hình đã đo; giới hạn phạm vi peak RSS nêu trong G10 evidence.
- [x] **M-13 [P1]** Tạo các bảng kết quả v6: A/A0 (data), B (dev k), C1 (test), C3 (U/pool), C4 (RAM/latency), D/D2 (L/P/S và OOV), E (Top-5 & lỗi); đánh dấu rõ các mục chưa đo/chưa chạy.
- [x] **M-14 [P1]** Phân tích các trường hợp LSA thắng/thua trên nhãn và từ khóa/title đã lưu. Chỉ có 1/7 complete-case là LSA thắng và 6 thua, nên không đủ 3–5 ví dụ thắng; báo đúng số trường hợp, không chọn thêm nhãn/truy vấn.


### Rà soát bắt buộc sau G10 — kiểm soát tính phù hợp của đề cương

- [x] **REV-G10-01 [P0]** Reviewer `lsa-reviewer-2` đã đối chiếu §6.3–6.5/§7, metrics, CI, kịch bản U, coverage, RAM, latency và mẫu số; ghi rõ cỡ development nhỏ, kết quả H1, giới hạn parser/corpus, CPU và cold-start.
- [x] **REV-G10-02 [P0]** Lập [G10 review](../proposal_reviews/G10_review.md), quyết định `KEEP` (reviewer: approve with notes). Không thay phương pháp hoặc kết quả sau test; giữ nguyên giới hạn trong diễn giải.

**Gate G10:** PASS có ghi chú. M-01–M-14 có bằng chứng và review độc lập hoàn tất. Kết quả chỉ mô tả corpus/query/pool hiện hành; không tuyên bố H1 được hỗ trợ. Giữ công khai giới hạn cỡ mẫu development, parser gold, phạm vi 14 file, thời gian cold-start và cấu hình phần cứng.

## G11 — Đối chứng mở rộng, chỉ thực hiện khi E1/E2 xong (§5.8, §6.2.4)

**Trạng thái:** Tạm hoãn theo quyết định chủ dự án ngày 19/12/2026 để ưu tiên hoàn thiện và tái lập pipeline chính theo cấu hình đã khóa trước khi mở rộng. Chưa chạy Pool B/C, E3/E4 hoặc BM25; không tạo nhãn mới và không thay đổi query set, qrels, k, test ranking hay metrics. Đây là hoãn tiến độ, **chưa phải** quyết định `SKIP_OPTIONAL`, nên G11 và các ô bên dưới vẫn chưa hoàn thành. Khi quay lại, cần xét điều kiện tiền đăng ký EX-01 vì thứ hạng E1 đã được xem; mọi phân tích mới phải được ghi rõ là thăm dò nếu không còn đáp ứng điều kiện tiền đăng ký.

- [ ] **EX-01 [P2]** Chọn **9 test query trước khi xem thứ hạng** (3 L, 3 P, 3 S) để khảo sát độ nhạy pooling; ghi seed.
- [ ] **EX-02 [P2]** Tạo **Pool B** từ union Top-20 của E1_T0/E1_T1, chấm thêm DOI ngoài Pool A; không thay đổi Top-10 gốc.
- [ ] **EX-03 [P2]** Tùy nguồn lực tạo **Pool C** bằng cách thêm Top-20 BM25 hoặc nguồn ứng viên độc lập; chấm nhãn mù.
- [ ] **EX-04 [P2]** So sánh A/B/C **trên giao query đủ điều kiện** và cùng kịch bản `U`; ghi số query còn lại, tài liệu liên quan mới và cách IDCG thay đổi.
- [ ] **EX-05 [P2]** Giải thích nDCG thay đổi khi pool sâu hơn có thể do **IDCG thay đổi**, không phải thứ hạng hai mô hình đổi.
- [ ] **EX-06 [P2]** Đăng ký E3 trước test nếu định sử dụng như đối chứng: chỉ xét **giao DOI** Title-only và Full-reference cleaned.
- [ ] **EX-07 [P2]** Chạy **E3_T0**, **E3_T1**, **E3_R0**, **E3_R1** trên corpus giao; giữ run/config hash, vocabulary, IDF, pool riêng của E3.
- [ ] **EX-08 [P2]** Chọn k của E3 trên development theo quy tắc đã chốt; nếu hai k riêng, gọi đó là hai quy trình tinh chỉnh khác nhau.
- [ ] **EX-09 [P2]** Không so trực tiếp nDCG tuyệt đối E1 và E3 nếu corpus hoặc pool khác nhau.
- [ ] **EX-10 [P2]** Nếu chạy E4, giữ hai citation style trên cùng một DOI rồi **gộp về DOI trước khi xếp Top-K**; báo số trùng và chi phí.
- [ ] **EX-11 [P2]** BM25 có thể làm baseline bổ sung/nguồn pool, nhưng **không** thay E1_T0/E1_T1 là hai mô hình bắt buộc.


### Rà soát bắt buộc sau G11 — kiểm soát tính phù hợp của đề cương

- [ ] **REV-G11-01 [P0]** Đối chiếu đề cương hiện hành (§5.8, §6.2.4, §8) với kết quả **đã có bằng chứng**: Tình trạng triển khai/không triển khai E3/E4/BM25, corpus giao, nhãn riêng, hạn chế thời gian và giá trị của đối chứng. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp.
- [ ] **REV-G11-02 [P0]** Lập `docs/proposal_reviews/G11_review.md`, chọn `KEEP / AMEND / BLOCK / SKIP_OPTIONAL`; Nếu bỏ G11, ghi SKIP_OPTIONAL có căn cứ và giữ phần mở rộng là chưa chạy; không chuyển kết quả E3 thành E1. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác.

**Gate G11:** Chỉ đóng G11 sau khi quyết định thực hiện hoặc bỏ qua có biên bản và commit trên GitHub; đây là giai đoạn tùy nguồn lực, không chặn G12 nếu ghi `SKIP_OPTIONAL` có căn cứ.

## G12 — Viết báo cáo, dẫn nguồn và nghiệm thu bài 50 điểm (§9–§13)

**Bản nộp cuối có giới hạn:** [Báo cáo LSA trên GIANT](../../report/bao_cao_lsa_giant_v6_ban_nop.md); bản nháp lịch sử được giữ tại [đây](../../report/bao_cao_lsa_giant_v6_du_thao.md), kèm [phụ lục tái lập](../../report/phu_luc_tai_lap_G12.md). Theo quyết định chủ dự án, RPT-07/13 chưa đạt và RPT-14 bị bỏ qua; vì vậy G12 vẫn `BLOCK`, không phải `PASS`. Xem [review bản nháp](../proposal_reviews/G12_draft_review.md) và [review nghiệm thu](../proposal_reviews/G12_review.md). Reviewer có `independence=limited`; không chạy Docker/query trong các lượt review.

- [x] **RPT-01 [P0]** Bản nộp tường thuật phạm vi 14 CSV theo xác nhận của chủ dự án, tách dữ liệu khảo sát khỏi kết quả corpus và nêu mẫu số; xem [báo cáo](../../report/bao_cao_lsa_giant_v6_ban_nop.md).
- [x] **RPT-02 [P0]** Trình bày pipeline GIANT → title parsing → preprocessing → TF-IDF **term × document** → SVD → LSA → cosine → Top-K trong bản nộp.
- [x] **RPT-03 [P0]** Có ví dụ TF-IDF tính tay, ma trận A số cụ thể, TF/IDF/chuẩn L2, `N_fit/N_index` và kích thước ma trận thật.
- [x] **RPT-04 [P0]** Có toy SVD chính xác với U/Σ/Vᵀ, xấp xỉ hạng 1/2, năng lượng, sai số và phân biệt randomized SVD ở thực nghiệm GIANT.
- [x] **RPT-05 [P0]** Giải thích query transform bằng vocabulary/IDF và cơ sở đã fit; có query development thật cùng Top-5, DOI và cosine similarity đã lưu.
- [x] **RPT-06 [P1]** Có bảng so sánh E1_T0/E1_T1 trên cùng test query/qrels; kết luận chỉ dựa metrics đã khóa.
- [ ] **RPT-07 [P1]** Có mô tả gold parser, độ chính xác/CI theo tầng, trường hợp lỗi và điều kiện đưa title vào corpus.
- [x] **RPT-08 [P1]** Có nDCG@10, P@5, MRR@10, CI, L/P/S, OOV, U scenarios, pooling và chi phí offline/online đã đo.
- [x] **RPT-09 [P1]** Có các giới hạn metadata thay vì full text, title ngắn, DOI/citation styles trùng, qrels Pool A không bao phủ GIANT và cỡ mẫu 10 dev/30 test.
- [x] **RPT-10 [P1]** Có năm bài báo phương pháp Q1/Q2 theo SJR 2025, DOI và phân biệt LSA gốc/GIANT; các hồ sơ tạp chí đã đối chiếu lại.
- [x] **RPT-11 [P1]** Tách bài phương pháp khỏi nguồn GIANT; ghi quartile là SJR 2025 cấp tạp chí/ngành, không thay JCR.
- [x] **RPT-12 [P0]** Bản nộp giữ trạng thái “chưa đo” cho parser gold/cold-start và không thay test bằng số pilot.
- [ ] **RPT-13 [P1]** Phụ lục manifest/config/seed/hash/mapping/query/qrels/result/log paths đã lập; chưa đạt bàn giao đầy đủ vì qrels, mapping DOI và outputs giữ local, parser gold chưa có, artifact tái lập chưa được cung cấp cho người khác. Xem [phụ lục tái lập](../../report/phu_luc_tai_lap_G12.md).
- [ ] **RPT-14 [P0]** Người khác trong nhóm có thể chạy lại ít nhất một truy vấn và đối chiếu Top-K, TF-IDF toy, SVD toy và bảng kết quả từ cấu hình đã khóa. **Theo quyết định chủ dự án ngày 19/12/2026, lượt replay hiện được bỏ qua; chưa có xác minh tái lập độc lập và không đánh dấu hoàn thành.** Quy trình dự phòng được lưu tại [phụ lục](../../report/phu_luc_tai_lap_G12.md#8-quy-trình-rpt-14-đang-bỏ-qua).
- [x] **RPT-15 [P1]** Reviewer đã rà bản dự thảo về diễn đạt, nguồn và phân biệt rõ **đề xuất**, **đã chạy**, **đã kiểm chứng**, **không thể kết luận**. Review cuối được lưu tại [G12 review](../proposal_reviews/G12_review.md), khuyến nghị BLOCK đóng G12; reviewer có `independence=limited`.


### Rà soát bắt buộc sau G12 — kiểm soát tính phù hợp của đề cương

- [x] **REV-G12-01 [P0]** Đối chiếu đề cương hiện hành (§9–§13 và toàn bộ đề cương) với kết quả **đã có bằng chứng**: Từng khẳng định trong báo cáo so với manifest/parser gold/TF-IDF/SVD/qrels/log; sự phù hợp của đề cương cuối với bối cảnh thực nghiệm đã diễn ra. Ghi sai khác, rủi ro và ảnh hưởng tới giai đoạn kế tiếp. Kết quả được ghi trong [G12 review](../proposal_reviews/G12_review.md).
- [ ] **REV-G12-02 [P0]** Lập `docs/proposal_reviews/G12_review.md`, chọn `KEEP / AMEND / BLOCK`; Chốt bản đề cương áp dụng và changelog; hoàn thành báo cáo, phụ lục, khả năng tái lập và lưu trữ phiên bản cuối. Nếu cần sửa, tạo phiên bản đề cương mới và cập nhật changelog; commit/push task rà soát như mọi task khác.

Biên bản review đã được lập với kết luận `BLOCK`. Bản nộp cuối có giới hạn được chuẩn bị theo quyết định chủ dự án; REV-G12-02 vẫn chưa hoàn thành vì RPT-07/RPT-13/RPT-14 chưa được nghiệm thu. Giữ G12 mở.


### Checklist nghiệm thu trực tiếp theo lời thầy (không tự chia thang 50 điểm)

- [ ] Dùng **đúng phần GIANT** được giao.
- [ ] Giải thích cụ thể **các bước xử lý văn bản** kèm ví dụ.
- [ ] Xây dựng đúng **ma trận từ khóa × tài liệu TF × IDF** và minh họa phép tính.
- [ ] Áp dụng **SVD** lên chính ma trận TF-IDF đó; giải thích các thành phần ma trận.
- [ ] Trình bày **ma trận hạng thấp/xấp xỉ tối ưu**, số chiều k và giới hạn của solver gần đúng.
- [ ] Chiếu **câu truy vấn** và trả **Top-K tài liệu tương tự** có cosine và DOI thực tế.
- [ ] Bảo vệ được khác biệt giữa **TF-IDF thuần** và **TF-IDF + LSA**, kể cả khi LSA không cải thiện.

**Gate G12:** Đã có `G12_review.md`, quyết định phiên bản đề cương phù hợp với kết quả thực, tất cả điều kiện nghiệm thu đạt hoặc ngoại lệ được công bố, và commit/push tài liệu chốt.

---

## 4 tuần triển khai đề xuất — phụ thuộc và đầu ra

| Tuần | Trọng tâm | Checklist phải hoàn thành | Mốc bàn giao | Review đề cương / GitHub |
|---|---|---|---|---|
| **Tuần 1** | Xác nhận và audit dữ liệu | G0, G1; chuẩn bị mẫu parser của G2 | `assigned_files.csv`, manifest, SHA-256, `audit_validation.md` | Rà G0–G1; lưu quyết định, commit từng task. |
| **Tuần 2** | Parser, corpus và ma trận | G2, G3, G4; làm toy SVD của G5 | `parser_gold.csv`, `parser_eval.md`, corpus T, TF-IDF toy, ma trận sparse | Rà G2–G4; cập nhật đề cương nếu corpus/phương pháp thay đổi. |
| **Tuần 3** | LSA, truy vấn và development | G5, G6, G7, G8 | E1_T0/T1, Top-K thật, qrels dev, `experiment_config.lock.json` | Rà G5–G8; khóa đề cương và cấu hình test trước G9. |
| **Tuần 4** | Test, thống kê và báo cáo | G9, G10, G12; G11 nếu còn nguồn lực | Qrels test, bảng Δ/CI, OOV/RAM/latency, báo cáo và phụ lục | Rà G9–G12; mọi thay đổi sau test là hậu kiểm, commit đầy đủ. |

**Nếu thiếu thời gian:** bỏ G11 (E3/E4/BM25, Pool B/C) trước; **không bỏ** audit đúng GIANT, TF-IDF tính tay, SVD, truy vấn thật, baseline và minh bạch nhãn khi đã tuyên bố đánh giá định lượng.

## Danh sách file/kết quả cần thu thập theo giai đoạn

| Nhóm | Đầu ra có trong v6 hoặc dùng làm bằng chứng tương đương | Lưu ý |
|---|---|---|
| Phạm vi & audit | `assigned_files.csv`, `manifest.csv`, `doi_audit.csv`, `style_counts.csv`, `parser_audit.csv`, `audit_log.jsonl`, `audit_validation.md` | Được tạo trên **phân vùng chính thức** |
| Parser | `parser_gold.csv`, `parser_eval.md`, error log | Có split theo DOI, người chấm, CI |
| TF-IDF / SVD | `tfidf_config.json`, vocabulary/IDF, ma trận CSR, SVD model, toy calculations | Một số tên tệp/toy được đề xuất trong checklist, có thể đặt khác |
| Truy vấn và runs | `queries.csv`, `runs.csv`, `query_diagnostics.csv`, kết quả xếp hạng | Có `corpus_id`, `run_id`, `query_set_id` |
| Đánh giá | `pool.csv`, `qrels.csv`, `evaluation_eligibility.csv`, `experiment_config.lock.json`, `posthoc_changes.md` | Thống nhất `pool_id`, `qrels_version` |
| Báo cáo | Bảng A0/A/B/C1/C3/C4/D/D2/E, báo cáo cuối, phụ lục | Không dùng số liệu chưa đo |
| Rà đề cương & GitHub | `docs/proposal_reviews/G0_review.md` … `G12_review.md`, `docs/proposal/CHANGELOG.md`, Issue/PR/commit links, `.gitignore`, quy ước commit | Một review giai đoạn và commit minh chứng sau mỗi task; không thay dữ liệu/metric test đã khóa |

## [R] Các bổ sung được khuyến nghị từ review v6 (không được âm thầm thay đổi giao thức đã khóa)

- [ ] **R-01 [Khuyến nghị]** Ngoài pooled nDCG chỉ trên query có thể chấm, báo **tỷ lệ truy vấn thất bại trên toàn bộ 30 test** (`empty_pool`, query TF-IDF zero, latent zero). Có thể thêm bảng kết quả end-to-end với quy ước xử lý query rỗng được nêu trước, **không gọi đó là pooled nDCG tương đương** nếu không có ground truth để xác định IDCG.
- [ ] **R-02 [Khuyến nghị]** Ghi rõ ba kịch bản `U→0/1/2` chỉ kiểm tra **ba cách gán đồng nhất**; chúng không chứng minh kết quả vững với **mọi** cách gán nhãn U. Nếu cần, bổ sung phân tích biên bất lợi và công bố giả định.
- [ ] **R-03 [Khuyến nghị]** Giải thích ngưỡng `24/30` và `0,02 nDCG` là **quy tắc nội bộ đăng ký trước của v6**, không phải ngưỡng tiêu chuẩn của nghiên cứu LSA; tách ý nghĩa thống kê, thực tiễn và độ nhạy.
- [ ] **R-04 [Khuyến nghị]** Không dùng cùng 10 dev query để tùy ý thử quá nhiều lựa chọn tokenizer/TF-IDF/k. Giới hạn tuning, ghi tất cả thử nghiệm và công bố sự bất định của quá trình chọn tham số.
- [ ] **R-05 [Khuyến nghị]** Khi so sánh Pool A/B/C, báo cả thay đổi của `IDCG` và số tài liệu liên quan được bổ sung; sự khác nDCG có thể do phạm vi pool, **không phải mô hình đổi thứ hạng**.

---

## Bảng theo dõi quyết định rà soát và commit mỗi giai đoạn

Điền **sau khi thực hiện**, không điền SHA hoặc phiên bản chưa tồn tại. Tệp review phải chỉ rõ nội dung đề cương được rà, căn cứ và quyết định. Nếu `AMEND`, bổ sung đường dẫn phiên bản mới; nếu `BLOCK`, không tự chuyển trạng thái sang hoàn thành.

| Giai đoạn | Tệp biên bản | Quyết định | Phiên bản đề cương sau rà | GitHub Issue / PR / commit | Người xác nhận |
|---|---|---|---|---|---|
| G0 | `docs/proposal_reviews/G0_review.md` | Chưa rà | Chưa xác định | Chưa có | [Điền] |
| G1 | `docs/proposal_reviews/G1_review.md` | Chưa rà | Chưa xác định | Chưa có | [Điền] |
| G2 | `docs/proposal_reviews/G2_review.md` | Chưa rà | Chưa xác định | Chưa có | [Điền] |
| G3 | `docs/proposal_reviews/G3_review.md` | Chưa rà | Chưa xác định | Chưa có | [Điền] |
| G4 | `docs/proposal_reviews/G4_review.md` | Chưa rà | Chưa xác định | Chưa có | [Điền] |
| G5 | `docs/proposal_reviews/G5_review.md` | Chưa rà | Chưa xác định | Chưa có | [Điền] |
| G6 | `docs/proposal_reviews/G6_review.md` | Chưa rà | Chưa xác định | Chưa có | [Điền] |
| G7 | `docs/proposal_reviews/G7_review.md` | AMEND; gate đã PASS, qrels frozen; G8 đang chạy development | v6 + phụ lục `QREL-ONE-HUMAN-AUDIT-v1.2` | `695f0aa`, `da7a772`, `a77471e`, `1afa3da`, `9ee0fe4`, `74da6c9`, `c03fdb1`, `fd39bd6`, `0e620be`, `e004ce8`, `f587b40`, `337233a`, `cd1ed1e`, `9d74ffc`, `528773a`, `516c75a`, `ee86419` (đã push main) | Trangsiban27 |
| G8 | `docs/proposal_reviews/G8_review.md` | KEEP; gate PASS, khóa k=50 trước test; chỉ 2 dev complete-case, lựa chọn k bất ổn | v6, không đổi giả thuyết/ngưỡng | `6f3ef71`, `b4e19af`, `b4cf98a` (đã push main) | Trangsiban27 |
| G9 | `docs/proposal_reviews/G9_review.md` | KEEP; reviewer độc lập duyệt có ghi chú; owner ratify qrels sau metrics | v6 + AMEND qrels đã ban hành; không đổi RQ2/H1/metrics/ngưỡng | `11016e4`, `cac323b`, `9212477`, `e1c80da` (đã push main) | `lsa-reviewer-2` (independence=limited) |
| G10 | `docs/proposal_reviews/G10_review.md` | KEEP; reviewer độc lập duyệt có ghi chú | v6, không đổi phương pháp/metrics/ngưỡng | Các commit đo G10; review `e1c80da` (đã push main) | `lsa-reviewer-2` (independence=limited) |
| G11 | `docs/proposal_reviews/G11_review.md` | Chưa rà | Chưa xác định | Chưa có | [Điền] |
| G12 | `docs/proposal_reviews/G12_review.md` (kèm review bản nháp) | BLOCK đóng G12; RPT-07/13 chưa đạt, RPT-14 bỏ qua theo chỉ đạo; gate còn mở | v6; không đổi phương pháp/RQ2/H1/metrics/ngưỡng | `6bc68c4`, `0963b7c`, `40fd57a`, `548d3bc` (đã push main) | `lsa-reviewer-2` (independence=limited) |

---

## Bảng ký duyệt cuối

| Vai trò | Họ tên | Đã kiểm tra | Ngày | Nhận xét |
|---|---|---|---|---|
| Phụ trách dữ liệu | [Điền] | [ ] | [Điền] | [Điền] |
| Phụ trách parser/QA | [Điền] | [ ] | [Điền] | [Điền] |
| Phụ trách thuật toán | [Điền] | [ ] | [Điền] | [Điền] |
| Phụ trách đánh giá | [Điền] | [ ] | [Điền] | [Điền] |
| Người review báo cáo | [Điền] | [ ] | [Điền] | [Điền] |

**Tiêu chí hoàn thành toàn bộ:** Có **bằng chứng thực nghiệm thật** cho phần GIANT chính thức, ma trận TF-IDF và SVD đúng, truy vấn Top-K hoạt động, cùng kết quả so sánh E1_T0/E1_T1 minh bạch. Ngoài ra phải có **13 biên bản rà soát G0–G12** (G11 có thể ghi bỏ qua có căn cứ), lịch sử commit theo từng task đã hoàn thành, và bản đề cương cuối phù hợp với thực tế nhưng không hồi tố thay đổi giao thức test đã khóa. Nếu E3/E4 chưa thực hiện, ghi "không triển khai do giới hạn nguồn lực" thay vì đánh dấu hoàn thành.
