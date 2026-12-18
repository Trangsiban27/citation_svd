# Review độc lập lần hai — pilot LSA

- **Phạm vi:** mã nguồn script/notebook, bằng chứng pilot, manifest mẫu, `data_scope.md`, `environment.md` và các mục liên quan trong đề cương/checklist v6.
- **Tính độc lập:** `independence=blind`; reviewer không mở `docs/proposal_reviews/G0_review.md` hoặc dựa vào kết luận của reviewer khác.
- **Kết luận:** `APPROVE_WITH_NOTES` cho smoke test; không phê duyệt gate G1.
- **Lưu ý thời điểm:** lúc review, phạm vi GIANT chính thức chưa được ghi nhận. Sau đó chủ dự án xác nhận cả 14 CSV hiện có, bao gồm shard `(17)`, được giao trong `current_14`; thay đổi phạm vi này không biến pilot thành audit toàn corpus.

## Đã kiểm tra

- SHA-256 của `data_raw/pilot_sample.csv` khớp manifest và `G1-pilot-sample.md`.
- Notebook dùng cùng vectorizer và cơ sở SVD cho tài liệu/truy vấn, tách `N_fit` khỏi `N_index`, tính năng lượng phép chiếu và xử lý truy vấn rỗng ở mức smoke test.
- Tài liệu nêu rõ pilot không có qrels/metrics và không được dùng như kết quả chính thức.

## Nhận xét

### `MINOR/P2`

1. **Cách lấy mẫu chỉ phù hợp smoke test.** Script lấy prefix đủ điều kiện `citationStyle=0`, không dùng seed hay danh sách DOI để lấy mẫu ngẫu nhiên. Không dùng mẫu này để tuning hoặc suy rộng; nếu pilot dùng chọn cấu hình, lấy mẫu theo DOI/seed sau khi scope được khóa.
2. **Lineage của lần chạy chưa khép kín.** Hash mẫu có, nhưng lúc review chưa có hash nguồn hoặc code commit; output của runtime Colab không nằm trong notebook local. Hash hiện tại của script/notebook đã được ghi ở `G1-pilot-sample.md`, nhưng chưa chứng minh đó là chính xác code/output đã lưu từ runtime. Cần nối `source_sha256`, `code_commit` hoặc code hashes và log số liệu vào lần chạy tiếp theo.
3. **Đếm ô trống ở script cũ chưa đầy đủ.** Trước review, script chỉ đếm `None`, không đếm chuỗi rỗng. Đã sửa để đếm giá trị rỗng ở các trường bắt buộc ngoài DOI; kiểm tra mẫu có 0 ô rỗng thuộc nhóm đó và chạy lại vẫn cho 500 dòng cùng sample SHA-256.
4. **Cần tách trạng thái zero-vector trước G6.** Hàm `rank` trong notebook trả danh sách rỗng cho cả TF-IDF query zero và LSA projection zero mà chưa ghi lý do riêng. Đây là giới hạn của notebook pilot; thêm `tfidf_query_zero` và `lsa_query_zero` trước khi làm giao diện truy vấn/đánh giá.

## Chưa đo / không thể kết luận

- Reviewer không chạy lại notebook/script và không xác nhận độc lập thời gian, phiên bản runtime hoặc số đo SVD.
- Chưa audit toàn bộ 14 tệp, xác minh license của record/tệp cụ thể, tạo qrels hay đánh giá retrieval.
- Không dùng kết luận review này để đóng G1; vẫn cần `lsa-tester` và `REV-G1-01/02`.
