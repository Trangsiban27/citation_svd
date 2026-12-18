# Thiết lập repository

## Nhận diện repo

- Repo: `citation_svd`
- Remote quan sát trong cấu hình Git: `https://github.com/Trangsiban27/citation_svd.git`
- Nhánh mặc định: `main`, tracking `origin/main`; hiện tại `69b6d3e`.
- Remote URL đã xác minh: `https://github.com/Trangsiban27/citation_svd.git`; GitHub hiển thị repo Public thuộc `Trangsiban27`.
- Branch protection: đã thấy GitHub báo `main` chưa được bảo vệ; Issues/Project chưa thiết lập.

## Quy tắc

- Theo chỉ đạo chủ dự án: làm việc trên `main`, push trực tiếp, không tạo PR.
- Tiêu đề commit viết ngắn gọn bằng tiếng Việt, nói rõ việc đã làm; không có mã checklist hoặc tiền tố Conventional Commit tiếng Anh.
- Rà `git status --short`, `git diff --cached --check`, staged diff và `.gitignore` trước commit.
- Không dùng `git add .` khi chưa kiểm tra nội dung; không tạo empty commit.
- Không commit `data_raw/`, `data_processed/`, secrets, `.env` (trừ `.env.example`), khóa riêng hoặc embedding/model `.npy`/`.npz`.
- Trước commit kiểm tra `git var GIT_AUTHOR_IDENT`; sau commit và trước push kiểm tra `git log -1 --format="author=%an <%ae> | committer=%cn <%ce>"`.

## Git Author

Chủ repo đã xác nhận danh tính GitHub được phép dùng: `Trangsiban27 <trangsiban4481@gmail.com>`. Cấu hình cục bộ của repo đã đặt `user.name` và `user.email` đúng; `git var GIT_AUTHOR_IDENT` trả về danh tính đã xác nhận. Các commit gần nhất trên `main` cũng đã được đối chiếu; sau mỗi commit tiếp tục kiểm tra metadata Author/Committer. Không lưu token hoặc credential.

## Bằng chứng G0 còn thiếu

- Chủ repo báo cả 14 CSV hiện có được giảng viên giao; danh sách `current_14`, SHA-256/kích thước và manifest metadata đã ghi. Đếm bản ghi, DOI/style, XML và audit G1 vẫn đang chờ.
- Không có annotator con người thứ hai theo chỉ đạo chủ dự án; chủ dự án tạo nhãn ban đầu, `lsa-reviewer-2` chỉ review nhãn có sẵn. Không tuyên bố hai người chấm độc lập.
- Branch protection chưa bật; quy trình hiện tại là push trực tiếp `main` theo chỉ đạo chủ dự án. GitHub Issues/Project chưa thiết lập.
- Theo ADR-002, chủ dự án cho phép xử lý GIANT cho nghiên cứu/Colab; điều khoản riêng của record/tệp vẫn chưa được xác minh. Không tái phân phối raw GIANT hoặc dữ liệu chứa bản ghi.
