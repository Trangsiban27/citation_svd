# Đối soát hai số đếm title

| Mốc | Số | Đơn vị và căn cứ |
|---|---:|---|
| Khảo sát đề cương v6 | 39.765 | DOI có title sơ bộ ở style 0 |
| Audit parser gốc | 39.816 | Bản ghi style 0 có title ứng viên. Nhiều bản ghi có thể chung DOI |
| Corpus E1 | 39.800 | DOI có title ứng viên, giữ một tài liệu đại diện mỗi DOI |
| DOI loại vì thiếu title | 705 | Trong tổng 40.505 DOI, các style dự phòng không bổ sung title cho nhóm này |
| TF-IDF vector rỗng | 779 | DOI đã dùng khi fit, bị bỏ khỏi chỉ mục sau fit |
| Chỉ mục E1 | 39.021 | DOI khác 0 sau fit |

Hiệu số ròng theo DOI là +35. Chưa truy được danh sách DOI hoặc bản audit của phép đếm 39.765 trong hồ sơ hiện có. Vì vậy chưa lập được hai tập DOI thêm/bớt và chưa thể tách đóng góp của thay đổi parser với tiêu chí chọn title. HC-04 còn mở. [Số audit G1](G1-title-audit.md) · [Funnel corpus](G3-G4-corpus-tfidf-current-14.md) · [Truy vết index](index_lineage_audit.md).
