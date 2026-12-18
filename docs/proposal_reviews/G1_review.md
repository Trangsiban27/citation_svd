# Rà soát đề cương sau G1 — audit GIANT

- **Ngày:** 2026-12-18; **đề cương:** v6.
- **Người thực hiện:** rà soát bằng chứng dự án; **kiểm tra chéo:** `lsa-reviewer-2`, mức độc lập hạn chế do đã thấy review pilot trước đó. Reviewer không tạo hoặc sửa nhãn.
- **Issue/PR:** không dùng PR theo chỉ đạo chủ dự án; làm việc trực tiếp trên `main`.
- **Phạm vi:** `current_14`, 14 CSV do chủ dự án xác nhận được giao. Danh sách, hash và manifest đã ghi; cấu hình corpus/TF-IDF, parser gold và test chưa khóa.

## Đầu ra thực tế và bằng chứng

- `audit/assigned_files.csv`, `audit/file_fingerprints.csv`, `audit/manifest.csv` có cùng 14 tên tệp; hash trong hai bảng fingerprint và manifest khớp nhau. Kiểm tra này không đọc lại SHA-256 của 14 tệp nguồn. Bằng chứng lượt tính hash trước ở `docs/evidence/G1-csv-audit.md`.
- Manifest có **63.364.642 bản ghi**; tổng tần suất của từng trường `citationStyle` và `articleType` đều bằng số này. Log audit ghi 0 lỗi CSV/schema, 0 DOI thiếu/sai định dạng và **40.505 DOI hợp lệ duy nhất** toàn phạm vi. Số DOI unique từng tệp không được cộng để suy ra số toàn cục.
- Inventory style `0`: **40.521 bản ghi**, gồm 38.067 parse XML thành công và 2.454 lỗi/bị chặn; 39.816 bản ghi có title ứng viên. Đối chiếu file cấp bản ghi local cho thấy có **39.800 DOI khác nhau có ít nhất một title ứng viên**. Hai số này có đơn vị khác nhau và đều chưa đo tính đúng của title; xử lý 16 bản ghi trùng DOI và xung đột title thuộc G3.
- Mẫu EDA gồm 100.000 bản ghi CSV hợp lệ, reservoir sampling, seed 42; có bản ghi từ cả 14 tệp. Bằng chứng: `docs/evidence/G1-eda-sample.md` và `audit/eda_sample_validation.json`.
- Truy vết 30 DOI seed 42 đã nối tới bản ghi gốc và title ứng viên, nhưng DOI được lấy từ danh sách DOI hợp lệ khi audit, **trước** khi có danh sách chỉ mục cuối. Chưa thể xác nhận D-13 theo yêu cầu chọn từ danh sách cuối.
- D-01–D-08, D-10, D-12, D-14–D-16 có bằng chứng đã lưu; D-09, D-11 và D-13 còn mở. `doi_audit.csv` và tệp truy vết cấp bản ghi nằm trong `data_processed/g1_audit_current_14/`, bị Git bỏ qua.
- Đã đối chiếu các bảng tổng hợp và hash mã title audit với bằng chứng lưu trong repo; chưa chạy lại audit 28 GB, chưa chạy kiểm định độc lập `lsa-tester` cho toàn bộ T2. Hash của phiên bản `audit_giant.py` tại commit `3b20cc4` khớp hash ghi trong manifest.

## Đối chiếu đề cương

| Hạng mục | Dự kiến v6 | Bằng chứng và tác động |
|---|---|---|
| Dữ liệu và phạm vi | §3, §5.2 nêu 14 tệp khảo sát và chờ xác nhận phạm vi | Chủ dự án đã xác nhận cả 14 tệp được giao. 63.364.642 bản ghi và 40.505 DOI khớp khảo sát; dữ liệu mới phải có phiên bản phạm vi mới. Bản gốc phân công của giảng viên chưa lưu trong repo. |
| Schema, style và XML | CSV bốn trường; kiểm tra cột cuối rỗng; style 0 và lỗi XML | Cột cuối rỗng; có 1.564 mã style, 21 mã articleType. XML lỗi/bị chặn 2.454/40.521 bản ghi style 0, không đồng nghĩa 2.454 title sai. |
| Title và corpus | 39.765 DOI có title sơ bộ theo khảo sát v6; một đại diện mỗi DOI | Inventory hiện có 39.816 **bản ghi** và 39.800 **DOI** có title ứng viên theo parser hiện tại. Không thể kết luận khác biệt 35 DOI so với v6 là cải thiện: quy tắc/độ đúng chưa đối chiếu bằng gold, có thể cần fallback style khác. |
| Thuật toán, tham số | TF-IDF, Truncated SVD và cosine; `N_fit` và `N_index` tách biệt | Chưa khóa tokenizer, dtype thực nghiệm, solver, seed hoặc corpus. Vector khác 0 và `N_index` chỉ tính được sau tạo corpus và fit TF-IDF ở G3–G4. |
| Nhãn và dữ liệu test | Gold parser được gán độc lập bởi hai người; không xem đầu ra parser | Chủ dự án tạo nhãn ban đầu, `lsa-reviewer-2` chỉ review nhãn đã có; theo ADR-001 đây là sai khác so với v6 và không hỗ trợ báo inter-annotator agreement. Chưa có gold, chưa đo title sai; test chưa khóa. |
| Nguồn lực và tiến độ | Ước lượng tài nguyên trước thực nghiệm lớn | Docker local có 8 CPU, khoảng 7,75 GiB RAM; host còn khoảng 17 GiB sau build, nguồn khoảng 28,10 GB được mount chỉ đọc. Chưa đo RAM đỉnh, dung lượng corpus/index, khả năng chạy toàn corpus hay thời gian huấn luyện. |

## Quyết định

- **Trạng thái: BLOCK việc đóng G1 và kết luận thực nghiệm chính.** V6 được giữ làm mốc tham chiếu; chưa ban hành v7 khi ảnh hưởng của parser, corpus và tài nguyên còn chưa đo. Reviewer độc lập đề xuất xem xét `AMEND` do phạm vi, nền tảng và ước lượng title thay đổi; việc lựa chọn phiên bản mới được xem lại sau khi có các bằng chứng thiếu.
- **D-09 / G2:** chuẩn bị mẫu gán nhãn mù theo DOI, để chủ dự án gán nhãn; `lsa-reviewer-2` chỉ review nhãn đã có. Đánh giá title sai/coverage trên mẫu gold và ghi rõ giới hạn chỉ có một người gán nhãn.
- **D-11 / G3–G4:** xây dựng corpus theo một DOI/đại diện, ghi lý do loại và xung đột; fit TF-IDF đúng cấu hình được chốt, sau đó ghi số vector khác 0 và `N_index`. Các bước này có thể chuẩn bị theo trình tự phụ thuộc, nhưng G1 vẫn mở đến khi funnel đầy đủ.
- **D-13 / G4:** sau khi có danh sách DOI của index cuối, lấy lại mẫu ngẫu nhiên có seed và truy vết đến tệp, dòng, citation và title. Giữ mẫu 30 DOI hiện tại làm bằng chứng audit sơ bộ.
- **Kiểm định:** `lsa-tester` cần đối soát T2 cho phạm vi và sản phẩm cuối; chưa có kết quả T2 độc lập được lưu. Theo dõi dung lượng và đo tài nguyên khi tạo index.
- **Hạn hoàn thành:** chưa xác định. **Chạy lại:** tính lại các thống kê bị ảnh hưởng nếu nguồn, parser hoặc phạm vi đổi; chưa có metric test để chạy lại.
- **Test lock/posthoc:** chưa khóa test G8, chưa có kết quả test để thay đổi. Đề cương sau rà soát vẫn là v6; chưa sửa bản gốc.
- **Commit kiểm chứng:** xem lịch sử Git của tệp này trên `main`; push sau commit theo quy trình dự án.

### Cập nhật đối soát sau rà soát

Ngày 2026-12-18 đã tính lại SHA-256 dữ liệu nguồn bằng Docker: 14/14 tệp khớp manifest và fingerprint trước đó. Đã đối soát các bảng tổng hợp và truy xuất lại 30/30 bản ghi mẫu, không có sai khác; xem `docs/evidence/G1-doi-soat-lai.md`. Đây là đối soát bổ sung, không thay kiểm định độc lập `lsa-tester` và không thay yêu cầu truy vết từ index cuối. Quyết định BLOCK và các mục D-09, D-11, D-13 vẫn giữ nguyên.

Audit code sau đó được sửa để tự tính lại SHA-256 trước khi đọc từng CSV và không ghi đè báo cáo cũ. Đã chạy lại đủ 14 tệp bằng mã commit `2f93658`, `PASS` và các bảng DOI/style/theo tệp khớp lượt trước; xem `docs/evidence/G1-sua-doi-chieu-fingerprint.md`. G1 vẫn BLOCK vì các điều kiện khác trong quyết định chưa hoàn tất.
