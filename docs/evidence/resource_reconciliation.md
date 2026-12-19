# Kiểm tra hồ sơ tài nguyên

CSR có 2.887.992 byte từ ba mảng data, indices, indptr. Dense LSA có 12.116.000 byte từ 7.804.200 byte embeddings và 4.311.800 byte components. Kích thước tính từ payload thực tế.

| Hệ thống | Lượt đo | p50 nóng ms | p95 nóng ms |
|---|---:|---:|---:|
| E1_T0 | 1200 | 2.423 | 4.345 |
| E1_T1 | 1200 | 3.845 | 8.438 |

Đối chiếu benchmark đã lưu. Offline E1_T0 khoảng 700,940 s, gồm audit/title 407,567 s, corpus 292,644 s và TF-IDF 0,729 s. SVD thêm 0,565 s, tổng LSA khoảng 701,505 s. Thời gian được cộng từ các profile riêng. Cold-start chưa đo.

| Profile | Wall giây | Peak RSS byte |
|---|---:|---:|
| corpus | 292.644 | 268,255,232 |
| tfidf | 0.729 | 215,945,216 |
| lsa_k50 | 0.565 | 226,775,040 |

[Hồ sơ G10](G10-metrics-performance-current-14-q40-v1.md).
