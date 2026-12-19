# Độ nhạy lựa chọn k ở development

Đối chiếu qrels frozen và [G8](G8-development-selection-current-14-q40-v1.md). Các điểm nDCG@10 dưới đây trích từ bảng theo query đã lưu. Dấu — là query thiếu điểm primary do còn U.

| Query | Cặp DOI | U | IDCG@10 primary | TF-IDF | k25 | k50 | k100 | k200 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV-L-01 | 49 | 5 | — | — | — | — | — | — |
| DEV-L-02 | 23 | 4 | — | — | — | — | — | — |
| DEV-L-03 | 30 | 2 | — | — | — | — | — | — |
| DEV-L-04 | 41 | 1 | — | — | — | — | — | — |
| DEV-P-01 | 39 | 3 | — | — | — | — | — | — |
| DEV-P-02 | 45 | 8 | — | — | — | — | — | — |
| DEV-P-03 | 40 | 2 | — | — | — | — | — | — |
| DEV-S-01 | 45 | 1 | — | — | — | — | — | — |
| DEV-S-02 | 40 | 0 | 4.254495 | 0.997188 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| DEV-S-03 | 41 | 0 | 4.543559 | 0.914857 | 0.066254 | 0.195189 | 0.000000 | 0.000000 |

Hai query đủ điều kiện đều thuộc S. Bỏ DEV-S-02 thì chọn k50. Bỏ DEV-S-03 thì bốn ứng viên hòa trên query còn lại và chọn k25 theo tie-break. Giữ k50 theo quyết định khóa cũ.
