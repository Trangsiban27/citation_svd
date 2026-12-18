# Phạm vi và quản trị dữ liệu

## Phân vùng chính thức

**Phạm vi hiện tại theo xác nhận của chủ dự án:** cả 14 CSV đang có trong `1 Billion Citation Dataset/` được giảng viên giao; danh sách cố định và nguồn xác nhận được ghi trong `audit/assigned_files.csv`. SHA-256 và kích thước của cả 14 tệp đã ghi trong `audit/file_fingerprints.csv` và `audit/manifest.csv`. Dữ liệu bổ sung về sau chưa thuộc `scope_version=current_14`; cần ghi thành phiên bản phạm vi mới trước khi nhập. G1 vẫn chưa hoàn thành vì chưa có số dòng CSV, lỗi đọc, DOI/style audit và manifest chưa được kiểm chứng trong lượt chạy audit toàn corpus.

Xác nhận phạm vi hiện có là câu trả lời bằng văn bản của chủ dự án ngày 2026-12-18; chưa có ảnh/tệp gốc của chỉ dẫn giảng viên trong repo. Không tự thêm tệp ngoài `assigned_files.csv`. Khi nhận dữ liệu mới, ghi lại xác nhận, cập nhật danh sách được giao và tạo corpus/manifest phiên bản mới; nếu xảy ra sau khi khóa test G8 thì áp dụng quy tắc posthoc, không thay corpus đã khóa.

## Dữ liệu khảo sát cục bộ

Thư mục `1 Billion Citation Dataset/` trong workspace hiện có 14 CSV với hậu tố: `17, 124, 125, 126, 127, 168, 169, 170, 171, 211, 212, 213, 214, 215`. Chủ dự án xác nhận cả 14 tệp là phần được giao hiện tại; tổng dung lượng quan sát 28.104.963.125 byte. Dữ liệu bổ sung trong tương lai sẽ được quản lý thành phần mở rộng phạm vi riêng. Số liệu khảo sát nêu trong đề cương v6 vẫn chỉ là khảo sát cho tới khi G1 tạo manifest, checksum và audit riêng cho `current_14`.

Mẫu ban đầu để kiểm tra cấu trúc lấy từ các bản ghi đủ điều kiện đầu tiên trong `1 Billion Citation Dataset, v1 (17).csv`; tệp (17) thuộc `current_14` theo xác nhận phạm vi mới. Mẫu vẫn chỉ là `sample/pilot`, không phải audit toàn phân vùng; không đưa dữ liệu thô vào Git và không dùng pilot để kết luận chất lượng toàn tập.

## Nguồn dữ liệu trên Google Drive

Chủ dự án cung cấp thư mục Drive `My Drive/Data Mining/1 Billion Citation Dataset`. Đã kiểm tra thấy đủ 14 tên tệp thuộc `current_14`; đây là vị trí dùng để mount trong Colab. Kết nối điều khiển Colab chưa hoạt động tại thời điểm ghi nhận, nên chưa chạy audit toàn bộ từ thư mục này.

## Đơn vị và phạm vi phương pháp

- Đơn vị tài liệu dự kiến: một DOI chuẩn hóa, một bản đại diện cho E1; log xung đột tiêu đề thay vì gộp DOI khác nhau.
- GIANT chứa citation strings tổng hợp có nhãn cấu trúc; đề tài dùng title đã trích xuất làm văn bản. Nhãn parsing không được xem là relevance label.
- Pipeline bắt buộc: GIANT → parser → preprocessing → TF-IDF (`term × document`) → Truncated SVD → LSA → cosine → Top-K.
- E1/E2 là ưu tiên bắt buộc; E3/E4/BM25 và Pool B/C chỉ làm khi còn nguồn lực.
- Dữ liệu thô, dữ liệu dẫn xuất lớn, dữ liệu gán nhãn riêng tư, token/credential và thông tin cá nhân không được đưa vào Git.

## Giấy phép và chia sẻ

Chủ dự án xác nhận GIANT là dữ liệu công khai, giảng viên cho phép dùng và chỉ đạo tiếp tục xử lý trên Colab mà không trì hoãn để kiểm tra riêng điều khoản. Tuy vậy, điều khoản riêng của record/tệp Harvard Dataverse theo DOI `10.7910/DVN/LXQXAO` **chưa được xác minh độc lập**. Điều khoản chung của Dataverse cho phép depositor đặt custom terms hoặc hạn chế, nên xác nhận của chủ dự án không được ghi thành “đã xác minh license”. Theo ADR-002, có thể dùng cho nghiên cứu/Colab theo chỉ đạo; không đưa raw GIANT hay bản ghi dẫn xuất vào GitHub hoặc tái phân phối ra ngoài.

Nguồn cần kiểm tra trước khi chia sẻ:

- [Trang GIANT trên Harvard Dataverse](https://doi.org/10.7910/DVN/LXQXAO)
- [Điều khoản chung Harvard Dataverse](https://support.dataverse.harvard.edu/harvard-dataverse-general-terms-use)
- [Bài GIANT (2019), giấy phép của bài báo](https://ceur-ws.org/Vol-2563/aics_25.pdf) — không thay cho giấy phép dữ liệu.
