# G4–G5 — Đối chiếu TF-IDF và SVD trên ví dụ toy

- **Ngày chạy:** 2026-12-18
- **Môi trường:** Docker, scikit-learn 1.6.1, NumPy 2.4.6.
- **Lệnh tái tạo:** `docker compose run --rm lsa python scripts/generate_toy_math.py`
- **Dữ liệu:** ba câu ví dụ tự tạo trong đề cương; không dùng bản ghi GIANT.

## TF-IDF

Với `sublinear_tf=True`, `smooth_idf=True`, `norm=None` để xem ma trận trước chuẩn hóa và `N_fit=3`:

\[
\mathrm{tf}(t,d)=\begin{cases}0,&c(t,d)=0\\1+\ln c(t,d),&c(t,d)>0\end{cases},\qquad
\mathrm{idf}(t)=\ln\frac{1+N_{fit}}{1+df(t)}+1.
\]

Theo thứ tự từ `[svd, matrix, retrieval, lsa, tfidf]`, IDF là `[1,287682; 1,287682; 1,000000; 1,693147; 1,693147]`. Ma trận `A` (term × document) trước chuẩn hóa L2 là:

\[
\begin{bmatrix}
1.2877&1.2877&0\\
1.2877&0&1.2877\\
1&1&1\\
0&1.6931&0\\
0&0&1.6931
\end{bmatrix}.
\]

Chuẩn hóa theo từng cột/tài liệu cho cột `d1` `[0,619805; 0,619805; 0,481334; 0; 0]`, khớp ví dụ v6. Khi dùng scikit-learn, `X=A.T` có hướng document × term.

## SVD chính xác

SVD chính xác của ma trận sau L2 cho các singular values `[1,3658689; 0,9049864; 0,5616064]`.

| Hạng | Năng lượng giữ lại `R_k` | Sai số Frobenius tương đối `E_k` |
|---:|---:|---:|
| 1 | 0,62186596 | 0,61492604 |
| 2 | 0,89486608 | 0,32424362 |

Xấp xỉ hạng 2, làm tròn 4 chữ số:

\[
\begin{bmatrix}
0.4661&0.6445&0.0967\\
0.4661&0.0967&0.6445\\
0.5113&0.4066&0.4066\\
0.2529&0.5613&-0.1591\\
0.2529&-0.1591&0.5613
\end{bmatrix}.
\]

Các giá trị khớp số làm tròn trong v6; `E_2 < E_1`. Số âm xuất hiện do phép chiếu lên không gian con. Dấu của singular vectors riêng lẻ không duy nhất, nhưng tích tái dựng không đổi.
