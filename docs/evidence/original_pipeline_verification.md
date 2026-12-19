# Đối soát TF-IDF và SVD khóa E1

Đã đọc CSR và tệp NPY bằng Python chuẩn. `X` có shape 39.021 × 21.559, `nnz=341.488`, dữ liệu float32. 39.800 tài liệu được dùng khi fit, 779 hàng rỗng được loại sau fit. Kiểm lại toàn bộ 21.559 IDF từ df trong CSR và `N_fit=39.800`, sai số tối đa 7.42e-07. Việc bỏ hàng rỗng giữ nguyên df của các feature. Cách tính dùng `ln((1+N_fit)/(1+df))+1`. Sai số norm L2 lớn nhất của tài liệu là 5.4e-08.

Embeddings và components có shape tương ứng 39.021 × 50 và 50 × 21.559. Tính lại `XW` và chuẩn hóa L2 cho 30 hàng trong mẫu lineage, sai số tọa độ lớn nhất 9.47e-08. Cấu hình ghi randomized, 7 iterations, 10 oversamples, random_state=42. Mã truy xuất dùng `vectorizer.transform` và `model.transform` với mô hình đã fit.

Tính lại vector TF-IDF toy bằng công thức (cột d1 lần lượt 0.6198, 0.6198, 0.4813, 0.0000, 0.0000). Tính ma trận Gram từ toy và đối chiếu trace, tổng bình phương và determinant với ba singular value đã ghi 1,3659; 0,9050; 0,5616. Các chênh lệch nhỏ hơn 0,001 do làm tròn. [Cấu hình khóa](../../config/experiment_config.lock.json) · [Ví dụ toy](G4-G5-toy-math.md).
