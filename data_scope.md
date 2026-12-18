# Phạm vi và quản trị dữ liệu

## Phân vùng chính thức

**Phạm vi hiện tại theo xác nhận của chủ dự án:** cả 14 CSV đang có trong `1 Billion Citation Dataset/` được giảng viên giao; danh sách cố định và nguồn xác nhận được ghi trong `audit/assigned_files.csv`. SHA-256 và kích thước của cả 14 tệp đã ghi trong `audit/file_fingerprints.csv` và `audit/manifest.csv`. Dữ liệu bổ sung về sau chưa thuộc `scope_version=current_14`; cần ghi thành phiên bản phạm vi mới trước khi nhập. Audit CSV toàn bộ `current_14` đã chạy ngày 2026-12-18; row count, lỗi CSV/schema, DOI/style và manifest được ghi tại `docs/evidence/G1-csv-audit.md` cùng các bảng trong `audit/`. G1 vẫn mở vì độ đúng title chưa được đo bằng gold, funnel đến `N_index` và rà soát cuối giai đoạn chưa hoàn tất; EDA sample đã tạo theo seed 42.

Xác nhận phạm vi hiện có là câu trả lời bằng văn bản của chủ dự án ngày 2026-12-18; chưa có ảnh/tệp gốc của chỉ dẫn giảng viên trong repo. Không tự thêm tệp ngoài `assigned_files.csv`. Khi nhận dữ liệu mới, ghi lại xác nhận, cập nhật danh sách được giao và tạo corpus/manifest phiên bản mới; nếu xảy ra sau khi khóa test G8 thì áp dụng quy tắc posthoc, không thay corpus đã khóa.

## Dữ liệu khảo sát cục bộ

Thư mục `1 Billion Citation Dataset/` trong workspace hiện có 14 CSV với hậu tố: `17, 124, 125, 126, 127, 168, 169, 170, 171, 211, 212, 213, 214, 215`. Chủ dự án xác nhận cả 14 tệp là phần được giao hiện tại; tổng dung lượng quan sát 28.104.963.125 byte. Dữ liệu bổ sung trong tương lai sẽ được quản lý thành phần mở rộng phạm vi riêng. Manifest có row count, checksum và kết quả audit riêng cho `current_14` đã được tạo. Số row count và DOI unique khảo sát trong v6 trùng audit; lỗi strict XML là 2.454; parser hiện có 39.816 bản ghi title ứng viên ứng với 39.800 DOI khác nhau, so với 39.765 DOI có title sơ bộ trong v6. Title ứng viên chưa được xác nhận đúng do chưa có gold; các quy tắc khảo sát chưa được đối chiếu đầy đủ.

Mẫu ban đầu để kiểm tra cấu trúc lấy từ các bản ghi đủ điều kiện đầu tiên trong `1 Billion Citation Dataset, v1 (17).csv`; tệp (17) thuộc `current_14` theo xác nhận phạm vi mới. Mẫu vẫn chỉ là `sample/pilot`, không phải audit toàn phân vùng; không đưa dữ liệu thô vào Git và không dùng pilot để kết luận chất lượng toàn tập.

## Chạy cục bộ và mount dữ liệu

Chủ dự án chọn chạy dự án trên máy local bằng Docker thay cho Colab. Compose mount `../1 Billion Citation Dataset/` vào `/data/giant` ở chế độ chỉ đọc; đường dẫn host phải nằm cùng cấp với repo `citation_svd/` và chứa các tên tệp trong `audit/assigned_files.csv`. Không chép dữ liệu vào image hoặc Git. Đầu ra cấp bản ghi ghi trong `/data/processed` (tương ứng `data_processed/` trên host), thư mục này bị Git bỏ qua. Thư mục Google Drive đã cung cấp trước đó là nguồn dự phòng/lưu trữ, không tự đồng bộ với container.

## Đơn vị và phạm vi phương pháp

- Đơn vị tài liệu dự kiến: một DOI chuẩn hóa, một bản đại diện cho E1; log xung đột tiêu đề thay vì gộp DOI khác nhau.
- GIANT chứa citation strings tổng hợp có nhãn cấu trúc; đề tài dùng title đã trích xuất làm văn bản. Nhãn parsing không được xem là relevance label.
- Pipeline bắt buộc: GIANT → parser → preprocessing → TF-IDF (`term × document`) → Truncated SVD → LSA → cosine → Top-K.
- E1/E2 là ưu tiên bắt buộc; E3/E4/BM25 và Pool B/C chỉ làm khi còn nguồn lực.
- Dữ liệu thô, dữ liệu dẫn xuất lớn, dữ liệu gán nhãn riêng tư, token/credential và thông tin cá nhân không được đưa vào Git.

## Giấy phép và chia sẻ

Chủ dự án xác nhận GIANT là dữ liệu công khai, giảng viên cho phép dùng và chỉ đạo tiếp tục xử lý dữ liệu được giao. Điều khoản riêng của record/tệp Harvard Dataverse theo DOI `10.7910/DVN/LXQXAO` **chưa được xác minh độc lập**. Điều khoản chung của Dataverse cho phép depositor đặt custom terms hoặc hạn chế, nên xác nhận của chủ dự án không được ghi thành “đã xác minh license”. ADR-002 lưu quyết định sử dụng trước đây; ADR-003 cập nhật nền tảng thực thi hiện tại sang Docker local. Không đưa raw GIANT hay bản ghi dẫn xuất vào GitHub hoặc tái phân phối ra ngoài.

Nguồn cần kiểm tra trước khi chia sẻ:

- [Trang GIANT trên Harvard Dataverse](https://doi.org/10.7910/DVN/LXQXAO)
- [Điều khoản chung Harvard Dataverse](https://support.dataverse.harvard.edu/harvard-dataverse-general-terms-use)
- [Bài GIANT (2019), giấy phép của bài báo](https://ceur-ws.org/Vol-2563/aics_25.pdf) — không thay cho giấy phép dữ liệu.
