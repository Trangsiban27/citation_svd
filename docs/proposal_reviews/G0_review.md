# Rà soát đề cương — G0

- **Ngày:** 2026-12-18
- **Đề cương trước rà:** v6
- **Issue/PR:** chưa có
- **Phạm vi/cấu hình khóa:** chủ dự án xác nhận cả 14 CSV hiện có là phần được giao (`current_14`); manifest/audit G1 và cấu hình thực nghiệm chưa khóa
- **Người thực hiện/người kiểm tra chéo:** chủ dự án chỉ định `lsa-reviewer` phụ trách protocol qrels và yêu cầu thêm `lsa-reviewer-2` làm phản biện kỹ thuật độc lập lần hai; các nhiệm vụ khác theo `responsibilities.md`

## Đầu ra và bằng chứng hiện có

- Khi bắt đầu task, repo ở `main` tracking `origin/main` tại commit khởi tạo; hiện công việc nằm trên nhánh `task/G0-05-g0-bootstrap`. Remote `origin` được cấu hình là `https://github.com/Trangsiban27/citation_svd.git`; chưa xác minh được quyền truy cập hoặc thiết lập phía GitHub.
- Đã tạo cấu trúc thư mục và tài liệu khởi tạo: `README.md`, `data_scope.md`, `responsibilities.md`, `environment.md`, `docs/repository_setup.md`.
- Bản đề cương v6 và checklist được lưu nguyên trạng làm tài liệu tham chiếu trong `docs/proposal/`.
- Máy có khoảng 20 GiB trống; Python 3.14.5; NumPy chưa cài; CPU/RAM và SciPy/scikit-learn chưa đo được. Chủ dự án yêu cầu chạy train trên Google Colab; runtime Colab chưa đo.
- Chủ dự án xác nhận Git Author `Trangsiban27 <trangsiban4481@gmail.com>`. Cấu hình Git toàn cục còn tên `Trang Si Ban`, nên các lệnh commit của dự án dùng override đã xác nhận; metadata của các commit `b4ba7e8`, `73370ce` và `7b66f4c` khớp Author/Committer.
- Đã bổ sung mô tả `lsa-reviewer-2.md` trong thư mục `agents/` nằm ngoài repo theo yêu cầu; đây là phản biện agent độc lập lần hai, không thay người gán nhãn con người theo v6.
- Chủ dự án xác nhận cả 14 CSV hiện có (hậu tố 17, 124, 125, 126, 127, 168, 169, 170, 171, 211, 212, 213, 214, 215) được giảng viên giao; `audit/assigned_files.csv` đã lập và `audit/file_fingerprints.csv` có SHA-256/kích thước của đủ 14 tệp. Dữ liệu bổ sung trong tương lai chưa thuộc phạm vi hiện tại. Đếm CSV/DOI/style và manifest G1 đầy đủ còn thiếu.
- Đã chạy pilot 500 dòng trên Colab; bằng chứng số liệu và ranh giới suy luận ở `docs/evidence/G1-pilot-sample.md`. Runtime mẫu: Python 3.13.18, RAM tổng khoảng 12.67 GB; chưa chứng minh phù hợp corpus lớn.
- Xem `data_scope.md`, `responsibilities.md`, `environment.md` và `docs/repository_setup.md` để biết các trạng thái chưa xác nhận.

## Đối chiếu

| Hạng mục | Bằng chứng hiện tại | Sai khác/rủi ro | Ảnh hưởng |
|---|---|---|---|
| Dữ liệu & phạm vi | Chủ dự án xác nhận cả 14 CSV hiện có là phần được giao; danh sách và SHA-256/kích thước đã ghi; pilot 500 dòng đã hoàn tất | Chưa đếm bản ghi/DOI/style, chưa có manifest đầy đủ, chưa lưu bản gốc chỉ dẫn giảng viên; dữ liệu bổ sung về sau chưa nằm trong scope | Có thể tiếp tục D-03 trở đi trên `current_14`; chưa có kết quả corpus chính thức cho tới khi audit và review G1 xong |
| Thuật toán/công thức/tham số | Giữ nguyên pipeline và ưu tiên E1/E2 của v6 | Chưa có cấu hình, seed hay dtype khóa | Chưa chạy thực nghiệm |
| Đánh giá/nhãn/test | Chủ dự án tạo nhãn parser gold/qrels ban đầu; `lsa-reviewer` phụ trách protocol; `lsa-reviewer-2` chỉ review nhãn đã có | Chủ dự án chỉ đạo bỏ annotator con người thứ hai; đây là sai khác với v6. Chưa tạo gold/qrels | Không tuyên bố hai người chấm hoặc inter-annotator agreement; review agent không thay annotator thứ hai; nhãn qrels phải blind |
| Nguồn lực/tiến độ/rủi ro | Cập nhật ADR-003: Docker Engine arm64, 8 CPU, khoảng 7.75 GiB RAM; host còn khoảng 17 GiB; image chạy Python 3.13.18 và thư viện đã pin | Dung lượng host thấp hơn kích thước CSV; chưa chứng minh đủ tài nguyên train/index toàn corpus | Giữ giới hạn streaming; ước lượng bộ nhớ và dung lượng index trước khi train |
| Repository/Git | Repo/remote đã dùng; G0-05, G0-11 và G0-03 đã push với Author khớp | Branch protection, Issues/Project và CI chưa xác minh; các thay đổi khác còn trong working tree | Tiếp tục theo nhánh/task; hoàn tất quy trình GitHub và commit phần còn lại |
| Giấy phép | Chủ dự án xác nhận GIANT công khai và giảng viên cho phép dùng; có ADR-002; nền tảng hiện tại theo ADR-003 | Điều khoản riêng của record/tệp chưa kiểm tra độc lập | Dùng cho nghiên cứu theo chỉ đạo và chạy local bằng Docker; không tái phân phối raw GIANT/bản ghi; không gọi license là đã xác minh |

## REV-G0-01 — Đối chiếu đề cương

Đề cương v6 vẫn là cơ sở tham chiếu. Chủ dự án xác nhận đủ 14 CSV hiện có là phần được giao; danh sách và SHA-256 đã ghi, audit G1 đầy đủ còn thiếu. Pilot 500 dòng đã chạy trên Colab, không có nhãn relevance hay metric. Chủ dự án sẽ tạo nhãn ban đầu; `lsa-reviewer-2` chỉ review nhãn đã có và không tạo nhãn. Đây là sai khác với yêu cầu hai người của v6, được ghi tại `docs/decisions/ADR-001-ai-reviewer-second-review.md`; không thể báo cáo hai annotator độc lập hay inter-annotator agreement. Runtime pilot chưa chứng minh phù hợp corpus 14 tệp. Dữ liệu bổ sung về sau cần phiên bản phạm vi mới.

## REV-G0-02 — Quyết định

**Quyết định: BLOCK đối với audit/kết quả chính thức; pilot kỹ thuật đã hoàn tất.** Giữ nguyên đề cương v6 làm tham chiếu. Phạm vi `current_14`, danh sách và SHA-256/kích thước đã ghi; audit G1 đầy đủ và review G1 còn thiếu. Chủ dự án đã chốt sẽ tạo nhãn ban đầu; `lsa-reviewer-2` chỉ review nhãn đó, không tạo nhãn. G0-03, G0-05 và G0-11 đã có commit/push với Author đúng; G0 còn các đầu việc về môi trường, CI, quy trình/quy tắc GitHub và Project. Tại thời điểm rà soát, ADR-002 cho phép dùng dữ liệu cho nghiên cứu và Colab theo chỉ đạo; ADR-003 cập nhật cách chạy hiện tại sang Docker local. License cụ thể chưa xác minh và không tái phân phối bản ghi. Chưa đánh dấu G0 hoàn thành hay G1 đóng. Trước kết quả chính thức còn cần hoàn tất audit/review G1 và chứng minh khả năng chạy trên toàn phạm vi 14 tệp.

### Cập nhật sau thay đổi nền tảng chạy

Ngày 2026-12-18, chủ dự án đổi yêu cầu thực thi từ Colab sang Docker local. Image Python 3.13.18 đã dựng; lệnh trong container xác nhận NumPy 2.4.6, SciPy 1.16.3, scikit-learn 1.6.1, đủ 14/14 tệp được mount và thư mục đầu ra ghi được. Chi tiết ở `environment.md` và `ADR-003-local-docker-execution.md`. G0-04 được đánh dấu hoàn tất. Dung lượng host còn khoảng 17 GiB, thấp hơn tổng kích thước CSV; dựng môi trường không chứng minh khả năng train toàn corpus nên quyết định BLOCK cho kết quả chính thức vẫn giữ nguyên. G0-07, G0-10, G0-13, G0-15 và gate G1 vẫn còn mở.
