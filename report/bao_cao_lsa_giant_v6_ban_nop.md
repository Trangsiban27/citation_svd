# Ứng dụng TF-IDF và LSA để truy xuất tài liệu trên GIANT

> **Trạng thái: BẢN NỘP CUỐI CÓ GIỚI HẠN — theo quyết định chủ dự án ngày 19/12/2026. G12 vẫn `BLOCK`, không phải `PASS`.** Báo cáo tổng hợp các phép đo E1 đã khóa và bằng chứng hiện có. Không thay qrels, nhãn, query, ranking, metrics hay giả thuyết. RPT-07 (parser gold), RPT-13 (bàn giao artifact) chưa hoàn tất; RPT-14 được chủ dự án yêu cầu bỏ qua nên khả năng tái lập độc lập chưa xác minh. Các giới hạn này được giữ công khai trong bản nộp.

## Tóm tắt

Nghiên cứu triển khai truy xuất tiêu đề tài liệu bằng TF-IDF và Latent Semantic Analysis (LSA) trên `current_14_files`, gồm 14 CSV mà chủ dự án xác nhận là phần GIANT được giảng viên giao. Audit ghi nhận 63.364.642 bản ghi, 40.505 DOI chuẩn hóa duy nhất. Có 39.800 DOI mang title style `0`; 779 tài liệu có vector TF-IDF bằng 0 bị loại khỏi chỉ mục, còn `N_index=39.021` tài liệu. Parser title chưa được đánh giá bằng gold; vì vậy số title trích được không đồng nghĩa với số title đã xác nhận đúng.

Thực nghiệm E1 so sánh TF-IDF + cosine (`E1_T0`) với TF-IDF + Truncated SVD/LSA kèm cosine (`E1_T1`, k=50). k được chọn trên development trước test; chỉ 2/10 query development đủ điều kiện, nên lựa chọn thiếu ổn định. Trên 7/30 query test complete-case, nDCG@10 là 0,7442 cho TF-IDF và 0,1564 cho LSA; chênh lệch LSA−TF-IDF là −0,5878, CI bootstrap ghép cặp 95% [−0,8128; −0,3236]. Bốn điều kiện H1 của đề cương v6 đều không đạt. Kết quả không hỗ trợ giả thuyết LSA cải thiện so với TF-IDF trong thiết lập này.

Kết quả chỉ áp dụng cho corpus title cục bộ, query set, Pool A và qrels đã đóng băng. Qrels một người chấm đã được AMEND trước khi test; chủ dự án xác nhận chính xác hash qrels sau khi metrics được tính. Báo cáo ghi nhận đây là *owner-ratified after results*, không phải phê duyệt tường minh trước metrics. Parser accuracy, kiểm định title gold và khái quát ra toàn bộ GIANT chưa được xác lập.

## 1. Bài toán và câu hỏi nghiên cứu

GIANT là dữ liệu chuỗi trích dẫn tổng hợp phục vụ citation parsing; nghiên cứu này dùng trường `<title>` đã có trong `citationStringAnnotated` để xây một corpus title-only. Mục tiêu là tìm Top-K tiêu đề gần với nhu cầu thông tin của query, rồi so sánh baseline lexical TF-IDF với biểu diễn thấp chiều LSA.

**RQ2:** Trên cùng tập DOI và qrels, TF-IDF + LSA có cải thiện nDCG@10 so với TF-IDF + cosine hay không?

**H1 theo v6:** cần đồng thời đạt ít nhất 24/30 query test complete-case, cận dưới CI 95% của Δ nDCG@10 lớn hơn 0, cả ba kịch bản U→0/1/2 có Δ dương và độ trải giữa các Δ không vượt 0,02. Không thay đổi giả thuyết hoặc các ngưỡng này sau khi xem test.

## 2. Nguồn dữ liệu và phạm vi

Phạm vi hiện tại `current_14_files` là đủ 14 CSV mà chủ dự án xác nhận đã được giảng viên giao; danh sách và checksum lưu ở [`audit/assigned_files.csv`](../audit/assigned_files.csv), [`data_scope.md`](../data_scope.md) và manifest G1. Bản giao việc gốc của giảng viên không nằm trong repo, nên đây là provenance theo xác nhận của chủ dự án, không phải đối chiếu độc lập văn bản giao việc. Cụm “14 file được giao” ở đây chỉ danh sách CSV; không hàm ý có một phạm vi shard hoặc số dòng riêng khác chưa được xác nhận.

| Bước kiểm kê | Kết quả | Cách hiểu |
|---|---:|---|
| CSV được audit | 14/14 | Manifest/checksum trong audit G1 |
| Bản ghi hợp lệ | 63.364.642 | Không có dòng sai schema trong audit |
| DOI chuẩn hóa duy nhất | 40.505 | Trên 14 CSV hiện có |
| Title ứng viên từ style `0` | 39.816 dòng; 39.800 DOI | 16 dòng trùng DOI được khử khi chọn một đại diện/DOI |
| DOI thiếu title style `0` | 705 | Quét fallback style khác không tìm thêm title |
| DOI đưa vào `N_fit` | 39.800 | Title được trích về mặt kỹ thuật; chưa gold-đánh giá |
| Vector TF-IDF khác 0 / `N_index` | 39.021 | 779 vector 0 bị loại sau fit; IDF không fit lại |
| Vocabulary / số chiều đầu vào | 21.559 | Sau cấu hình TF-IDF khóa |

Đề cương v6 ghi số sơ bộ 39.765 DOI có title; corpus hiện hành có 39.800 DOI. Chênh 35 chưa được giải thích đầy đủ; báo cáo giữ nguyên sai khác, không thay số cũ như thể đã hòa giải.

### Giới hạn parser và xác nhận title

Parser lấy `<title>` từ `citationStringAnnotated`, có strict XML parse và fallback có kiểm soát. Trạng thái trong corpus gồm 37.371 `parse_ok`, 2.429 `recovered` và 705 `missing_or_failed`. Các trạng thái này chỉ mô tả đường xử lý, **không phải** độ chính xác. Chủ dự án đã yêu cầu bỏ bước kiểm tra gold; do đó precision/recall, token F1, extraction coverage có nhãn, false acceptance và CI parser chưa đo. RQ1 chưa được trả lời và G1/G2 liên quan vẫn có giới hạn mở.

## 3. Phương pháp

### 3.1. Tiền xử lý và cấu hình TF-IDF

Chuỗi được chuyển thành lowercase và analyzer unigram mặc định của scikit-learn; không dùng stop-word list, không tách n-gram ngoài unigram. Cấu hình khóa: `min_df=2`, `max_df=0.95`, `max_features=30000`, `sublinear_tf=True`, `smooth_idf=True`, chuẩn hóa L2, dtype float32. Token pattern mặc định yêu cầu token có ít nhất hai ký tự; vì thế một số ký hiệu hoặc token một ký tự không được đưa vào vocabulary.

Với số lần xuất hiện `c(t,d)` và document frequency `df_fit(t)`:

\[
tf(t,d)=\begin{cases}1+\ln c(t,d),&c(t,d)>0\\0,&c(t,d)=0\end{cases},\qquad
idf(t)=\ln\frac{1+N_{fit}}{1+df_{fit}(t)}+1.
\]

Trọng số là `tf × idf`, sau đó chuẩn hóa L2 theo từng tài liệu. `N_fit=39.800` được dùng để học IDF. Sau đó 779 vector 0 bị loại khỏi chỉ mục, nên `N_index=39.021`; IDF không được fit lại.

### 3.2. Ma trận term × document và kích thước thật

Gọi `A` là ma trận term × document sau TF-IDF, `A ∈ R^(21.559×39.021)`. Để dùng scikit-learn, chương trình lưu ma trận `X=Aᵀ` theo hướng document × term, shape `39.021×21.559`. `X` là ma trận CSR float32, `nnz=341.488`, mật độ xấp xỉ 0,04059%, dữ liệu/indices/indptr cùng chiếm 2.887.992 byte.

Tiêu chí đưa DOI vào chỉ mục: DOI chuẩn hóa hợp lệ, có title được trích ra và vector TF-IDF khác 0 theo cấu hình đã khóa. Title ở các citation style khác không thay thế title style `0` trong corpus chính; fallback chỉ quét cho DOI chưa có title style `0`.

### 3.3. Truncated SVD, LSA và truy vấn

Trên dạng lưu `X` (document × term), Truncated SVD xấp xỉ `X ≈ U_k Σ_k V_kᵀ`. Cấu hình test đã khóa k=50, thuật toán randomized, 7 power iterations, 10 oversamples, seed 42, float32. Embedding tài liệu được chuẩn hóa L2. Query được biến đổi bằng đúng vectorizer/vocabulary/IDF đã fit; latent query là `q_tfidf V_k`, rồi chuẩn hóa L2. Điểm truy xuất là cosine, thực hiện bằng tích vô hướng với embedding tài liệu đã chuẩn hóa. Nếu vector query hoặc projection bằng 0, pipeline trả trạng thái rỗng thay vì coi là tài liệu liên quan.

Query được chiếu bằng mô hình đã fit; không refit vectorizer hoặc SVD trên query. Thứ tự hòa điểm: score giảm dần, rồi DOI chuẩn hóa tăng dần.

## 4. Ví dụ tính tay TF-IDF

Dùng ba tài liệu toy: `d1 = “svd matrix retrieval”`, `d2 = “lsa svd retrieval”`, `d3 = “tfidf retrieval matrix”`. Thứ tự term là `[svd, matrix, retrieval, lsa, tfidf]`, `N_fit=3`, sublinear TF, smooth IDF và chuẩn hóa L2.

IDF tương ứng là `[1,287682; 1,287682; 1,000000; 1,693147; 1,693147]`. Ma trận trước chuẩn hóa theo cột tài liệu:

\[
A_{raw}=\begin{bmatrix}
1.2877&1.2877&0\\
1.2877&0&1.2877\\
1&1&1\\
0&1.6931&0\\
0&0&1.6931
\end{bmatrix}.
\]

Chuẩn L2 cột lần lượt xấp xỉ `[2,0776; 2,3505; 2,3505]`. Cột `d1` sau chuẩn hóa là `[0,619805; 0,619805; 0,481334; 0; 0]`. Ví dụ này làm rõ IDF hiếm hơn cho `lsa`/`tfidf`, TF tuyến tính logarit theo cấu hình và chuẩn hóa mỗi tài liệu độc lập. Đây là ví dụ toy, không phải thống kê GIANT.

## 5. Ví dụ SVD chính xác trên ma trận toy

Sau chuẩn hóa L2 theo cột, ma trận `A` (term × document) là:

\[
A\approx\begin{bmatrix}
0.619805&0.547832&0\\
0.619805&0&0.547832\\
0.481334&0.425441&0.425441\\
0&0.720333&0\\
0&0&0.720333
\end{bmatrix}.
\]

Phân rã chính xác `A=UΣVᵀ` (dấu các vector kỳ dị có thể đồng thời đổi mà tích tái dựng giữ nguyên):

\[
U\approx\begin{bmatrix}
0.513486&-0.428046&-0.366306\\
0.513486&0.428046&-0.366306\\
0.563349&0&0.071503\\
0.278660&-0.562829&0.602714\\
0.278660&0.562829&0.602714
\end{bmatrix},\quad
Σ=\operatorname{diag}(1.365869,0.904986,0.561606),
\]

\[
V^T\approx\begin{bmatrix}
0.664545&0.528384&0.528384\\
0&-0.707107&0.707107\\
-0.747248&0.469904&0.469904
\end{bmatrix}.
\]

Xấp xỉ hạng `k` là `A_k=U_kΣ_kV_kᵀ`. Hạng 1:

\[
A_1\approx\begin{bmatrix}
0.4661&0.3706&0.3706\\
0.4661&0.3706&0.3706\\
0.5113&0.4066&0.4066\\
0.2529&0.2011&0.2011\\
0.2529&0.2011&0.2011
\end{bmatrix},
\]

giữ 62,1866% năng lượng, sai số Frobenius tương đối 61,4926%. Hạng 2:

\[
A_2\approx\begin{bmatrix}
0.4661&0.6445&0.0967\\
0.4661&0.0967&0.6445\\
0.5113&0.4066&0.4066\\
0.2529&0.5613&-0.1591\\
0.2529&-0.1591&0.5613
\end{bmatrix},
\]

giữ 89,4866% năng lượng, sai số tương đối 32,4244%. Xấp xỉ hạng 2 giữ nhiều năng lượng hơn và có sai số thấp hơn. Ma trận toy dùng SVD chính xác; mô hình GIANT dùng Truncated SVD randomized, nên không đánh đồng hai phép tính.

## 6. Ví dụ truy vấn thật trên development

Ví dụ được chọn theo quy tắc cố định: query L đầu tiên theo mã trong tập development (`DEV-L-01`), không dựa vào kết quả test. Nhu cầu đã duyệt: “Tìm nghiên cứu về phân bố, yếu tố quyết định và kết quả sức khỏe trong quần thể.” Query: `epidemiology`. Bảng dưới chép từ ranking development đã lưu; cosine similarity được làm tròn 4 chữ số.

| Hạng | TF-IDF — DOI / similarity / title | LSA k=50 — DOI / similarity / title |
|---:|---|---|
| 1 | `10.1007/978-3-540-47648-1_3811` / 0,8101 / “Molecular Epidemiology” | `10.1016/b978-0-12-803678-5.00202-2` / 0,7969 / “Helminthic Diseases: Echinococcosis” |
| 2 | `10.1007/s12281-016-0266-1` / 0,6753 / “Update on the Epidemiology of Coccidioidomycosis” | `10.1080/21548331.1981.11946739` / 0,7868 / “Autoimmune Antireceptor Diseases” |
| 3 | `10.1159/000474185` / 0,6746 / “Epidemiology of Prostate Cancer” | `10.1007/978-3-319-24097-8_10` / 0,7704 / “Corneal Neovascular Diseases” |
| 4 | `10.1017/s1092852900005502` / 0,5674 / “Diagnosis and Epidemiology of Parkinson’s Disease” | `10.1079/bjn19980085` / 0,7680 / “Nutritional status of hospitalized acute stroke patients” |
| 5 | `10.1128/jcm.40.4.1298-1302.2002` / 0,5218 / “Epidemiology of Candidemia: 3-Year Results…” | `10.1136/bmj.1.4769.1193-b` / 0,7645 / “Discharge of Certified Mental Patients” |

Đây là minh họa thứ hạng và similarity, không phải khẳng định cả năm kết quả liên quan. Qrels dev áp dụng theo pool và có thể chứa `U`; không suy nhãn từ cosine hoặc vị trí xếp hạng. Ví dụ cũng cho thấy LSA có thể xếp cao title chỉ liên quan lỏng lẻo đến một từ chung như “diseases”; đây là quan sát, không phải suy luận nhân quả.

## 7. Thiết kế và kết quả E1

Query set khóa `current_14_q40_v1` gồm 10 development và 30 test, mỗi split phân tầng L/P/S. `k=50` được chọn trên development bằng pooled nDCG@10 trên query complete-case chung. Chỉ 2/10 query dev đủ điều kiện và cả hai thuộc S; leave-one-query-out chỉ giữ lựa chọn k=50 ở 1/2 fold. Test không dùng để chọn k.

Pool A test là hợp Top-10 của TF-IDF và LSA k=50 theo từng query, gộp theo DOI. Có 585 cặp. Giao thức `QREL-ONE-HUMAN-AUDIT-v1.2`: chủ dự án gán nhãn duy nhất; reviewer audit read-only; `rel_rater2` trống; không có inter-annotator agreement. Qrels gồm 428 nhãn 0, 39 nhãn 1, 62 nhãn 2 và 56 `U`. Qrels SHA-256: `ebe552fe29c7e8ac04626c6516ce28fa7ef377a671bb6e2f239a0b334921aa34`.

Chủ dự án xác nhận đúng hash này lúc `2026-12-19T04:30:27Z`, sau metrics summary lúc `2026-12-19T01:06:10.591426Z`. Vì vậy kết quả được gọi là *owner-ratified after results*. Không sửa thời điểm trong manifest gốc; qrels không đổi và metrics không tính lại. Biên nhận giữ local, SHA-256 `e3868ca84b47548c24eeda9db8051ecf2c748c235eb1aa269cb890a53faf7a0c`.

### Kết quả chính

| Tập / kịch bản | Query đủ điều kiện / tổng | nDCG@10 TF-IDF | nDCG@10 LSA | Δ LSA−TF-IDF, CI 95% | Thắng / hòa / thua LSA |
|---|---:|---:|---:|---:|---:|
| Test complete-case | 7/30 | 0,7442 | 0,1564 | −0,5878 [−0,8128; −0,3236] | 1 / 0 / 6 |
| U→0 | 30/30 | 0,5110 | 0,0609 | −0,4501 [−0,5858; −0,3216] | 1 / 9 / 20 |
| U→1 | 30/30 | 0,7556 | 0,0833 | −0,6723 [−0,7624; −0,5839] | 1 / 0 / 29 |
| U→2 | 30/30 | 0,7580 | 0,1040 | −0,6540 [−0,7419; −0,5654] | 1 / 0 / 29 |

Trên 7 complete-case, P@5 của TF-IDF/LSA là 0,6000/0,1429; MRR@10 là 0,7071/0,3214. CI là paired percentile bootstrap 10.000 lần, seed 42, lấy mẫu theo cụm `information_need_id` khi một information need có nhiều query. Tất cả các kịch bản U đều cho Δ âm; U scenarios là phân tích độ nhạy, không phải nhãn mới.

H1 không đạt: 7/30 thấp hơn ngưỡng 24/30; CI của Δ complete-case không có cận dưới dương; cả ba Δ U đều âm; độ trải giữa Δ lớn nhất/nhỏ nhất là 0,2222, vượt ngưỡng 0,02. Kết luận: **thực nghiệm hiện tại không hỗ trợ H1**; trên Pool A/qrels hiện hành, TF-IDF đạt điểm cao hơn LSA k=50.

### OOV và chất lượng theo nhóm

Trên 40 query development + test có 7/272 feature unigram OOV; unique unigram OOV là 7/269. Query coverage trung bình là 0,9795, tối thiểu 0,8333; không có vector query TF-IDF hoặc LSA bằng 0 trong 40 query. Đây là chẩn đoán vocabulary/projection, không phải bằng chứng về relevance.

Chỉ 7 query test complete-case: L 2/10, P 1/10, S 4/10. Vì vậy phân tích theo nhóm có mẫu rất nhỏ. Pool B/C không được xây trong lần test đã khóa; không có so sánh A/B/C.

## 8. Hiệu năng và chi phí

| Đo lường | TF-IDF | LSA k=50 |
|---|---:|---:|
| Thời gian offline tham chiếu | ≈700,940 giây | ≈701,505 giây |
| Online nóng p50 / p95 mỗi query | 2,423 / 4,345 ms | 3,845 / 8,438 ms |
| Dense embedding + components | — | 12.116.000 byte `array.nbytes` |
| CSR TF-IDF arrays | 2.887.992 byte | dùng chung X |

Thời gian offline là tổng các profile riêng (G1 audit/title, corpus/title, TF-IDF, SVD), không phải một lệnh hay một phiên chạy duy nhất. Online là percentile trên 1.200 lượt đo/hệ thống sau khi nạp model/index, gồm diagnostics/tokenize, transform, scoring và Top-10; cold-start chưa đo. LSA dùng khoảng 4,20 lần số byte array của CSR trong cấu hình đo. Peak RSS có cả Python và thư viện. Môi trường là Docker Python 3.13.18, NumPy 2.4.6, ARM64, 8 CPU nhìn thấy; model CPU cụ thể không được ghi.

## 9. Thảo luận và giới hạn

1. **Parser chưa gold-đánh giá.** Kết quả chỉ áp dụng cho title hiện có trong corpus; không thể kết luận title trích đúng hay RQ1 đã đạt.
2. **Một người gán nhãn.** Giao thức đã AMEND trước G7; không có nhãn rater thứ hai hoặc agreement. Mọi kết quả relevance phản ánh judgments của chủ dự án.
3. **Ratification qrels sau metrics.** Chủ dự án đã xác nhận đúng qrels hash sau khi summary được tạo; ghi nhận chronology thật, không diễn đạt thành phê duyệt trước metrics.
4. **Mẫu complete-case nhỏ.** 7/30 test và 2/10 dev đủ điều kiện; nhóm L/P còn ít hơn. CI và breakdown có bất định lớn.
5. **Chọn k không ổn định.** k=50 chỉ thắng các LSA candidate khác trên 2 query dev chung; leave-one-out chỉ khớp ở một fold.
6. **Phạm vi hạn chế.** GIANT cung cấp metadata/chuỗi tham khảo tổng hợp, không phải toàn văn bài báo; title thường ngắn, một DOI có thể xuất hiện ở nhiều citation style nhưng corpus chính giữ một đại diện/DOI. Pool A chỉ gồm union Top-10 của hai hệ thống, không bao phủ toàn bộ 39.021 tài liệu hay toàn bộ GIANT. Query set có 10 development/30 test; số này nhỏ.
7. **Số title v6 chưa hòa giải.** 39.765 trong khảo sát sơ bộ và 39.800 trong corpus hiện hành chênh 35.
8. **Chi phí và phần cứng.** Không đo cold-start; không ghi CPU model; số đo online nóng không suy rộng sang phần cứng khác.
9. **Tái lập công khai có giới hạn.** Code, config, query set và bảng tổng hợp được lưu trong repo; corpus, DOI-level rankings, qrels, mapping, outputs và biên nhận đầy đủ giữ local/được Git bỏ qua. Người clone repo không thể tái tạo chính xác metrics nếu không có các artifact được cấp quyền. Không đưa qrels hay dữ liệu DOI-level vào Git trong bản này.
10. **G11 mở rộng chưa chạy.** Pool B/C, BM25, E3 và E4 chưa thực hiện. Mẫu 9 query theo giao thức “chọn trước khi xem ranking” chưa được đăng ký; không thay thế bằng lựa chọn sau kết quả.

## 10. Kết luận

Trên cấu hình E1 hiện tại, LSA k=50 không cải thiện pooled nDCG@10 so với baseline TF-IDF; nDCG thấp hơn trong 6/7 query complete-case và H1 không được hỗ trợ theo các tiêu chí v6. Đây là kết quả giới hạn trên corpus title-only của 14 CSV được xác nhận, query set đã khóa và Pool A/qrels hiện hành; không khẳng định LSA luôn kém hơn hoặc kết luận cho toàn bộ GIANT.

RQ1 chưa trả lời do không có parser gold. RQ2 không có bằng chứng ủng hộ H1 trong thí nghiệm hiện tại. Lựa chọn k và các phân tích nhóm thiếu mẫu; không dùng kết quả này để tuyên bố một chiến lược SVD tổng quát tốt hơn/kém hơn. Các mở rộng E3/E4/BM25 và Pool B/C chưa chạy.

## 11. Tái lập và hồ sơ nguồn

- Repo: `citation_svd`; nhánh `main`; các commit hiện hành và Git Author được ghi trong checklist.
- Lock G8: [`config/experiment_config.lock.json`](../config/experiment_config.lock.json), SHA-256 `605bc4329a2d442a995d03330157dabf1adc723f0cfd701fa6be2869a718ca57`.
- Query set: `current_14_q40_v1`, SHA-256 `5f284ac6bb81370b1b4766c75384903b8f0660a64cc35b2f849622d37714d7e5`.
- Qrels test: version `qrels_test_current_14_q40_v1_2026-12-19`, 585 cặp, SHA-256 nêu tại §7; label files giữ local.
- G9 metrics summary: local `data_processed/g9_test_pool_current_14_q40_v1/final_metrics_docker/test_metrics_summary.json`, SHA-256 `2b9566948c397106d6936519572d2206b288c2e4f373507632297f515d56ca26`.
- Nguồn ranking Top-5 `DEV-L-01`: local `data_processed/g7_dev_pool_current_14_q40_v1/rankings.csv`, SHA-256 `f72c5f273d5f65eea7587a77ac4160061cb6249d16fa11dd57bc17854caa9b5f`; pool manifest SHA-256 `bad4b6b68417a6130d17295fa915707a0e48f7e982c767b7845c00e6b6f5053d`; development qrels SHA-256 `f9baf838c2b025103f492ee5a2ed69f283bb0c73d8a4b16e270c02e6e5360720`. Các artifact này giữ local, không commit DOI-level outputs hoặc nhãn.
- [Phụ lục tái lập G12](phu_luc_tai_lap_G12.md) ghi manifest, config, seed, hashes, đường dẫn artifact local và lệnh chạy lại query/toy.
- Tham khảo evidence: [G1 CSV](../docs/evidence/G1-csv-audit.md), [G1 title](../docs/evidence/G1-title-audit.md), [G3–G4 corpus/TF-IDF](../docs/evidence/G3-G4-corpus-tfidf-current-14.md), [G4–G5 toy math](../docs/evidence/G4-G5-toy-math.md), [G8 development](../docs/evidence/G8-development-selection-current-14-q40-v1.md), [G9 test](../docs/evidence/G9-test-pool-current-14-q40-v1.md) và [G10 metrics/performance](../docs/evidence/G10-metrics-performance-current-14-q40-v1.md).

### Tài liệu tham khảo

1. Deerwester, S. et al. (1990). “Indexing by Latent Semantic Analysis.” *Journal of the American Society for Information Science*, 41(6), 391–407. [Microsoft Research](https://www.microsoft.com/en-us/research/publication/indexing-by-latent-semantic-analysis/), [Wiley DOI](https://doi.org/10.1002/%28SICI%291097-4571%28199009%2941%3A6%3C391%3A%3AAID-ASI1%3E3.0.CO%3B2-9). Nền tảng lịch sử LSA; không tính vào năm bài Q1/Q2.
2. Berry, M. W., Dumais, S. T., & O’Brien, G. W. (1995). “Using Linear Algebra for Intelligent Information Retrieval.” *SIAM Review*, 37(4), 573–595. [DOI 10.1137/1037127](https://doi.org/10.1137/1037127). Tạp chí hiển thị SJR 2025 Q1 (Computational Mathematics); quartile thuộc tạp chí/ngành, không phải bài riêng. [SCImago](https://www.scimagojr.com/journalsearch.php?clean=0&q=26430&tip=sid).
3. Lochbaum, K. E., & Streeter, L. A. (1989). “Comparing and Combining the Effectiveness of Latent Semantic Indexing and the Ordinary Vector Space Model for Information Retrieval.” *Information Processing & Management*, 25(6), 665–676. [DOI 10.1016/0306-4573(89)90100-3](https://doi.org/10.1016/0306-4573(89)90100-3). Tạp chí hiển thị SJR 2025 Q1. [SCImago](https://www.scimagojr.com/journalsearch.php?q=12689&tip=sid).
4. Kontostathis, A., & Pottenger, W. M. (2006). “A Framework for Understanding Latent Semantic Indexing (LSI) Performance.” *Information Processing & Management*, 42(1), 56–73. [DOI 10.1016/j.ipm.2004.11.007](https://doi.org/10.1016/j.ipm.2004.11.007). Tạp chí hiển thị SJR 2025 Q1. [SCImago](https://www.scimagojr.com/journalsearch.php?q=12689&tip=sid).
5. Qi, Q., Hessen, D. J., & van der Heijden, P. G. M. (2024). “Improving Information Retrieval Through Correspondence Analysis Instead of Latent Semantic Analysis.” *Journal of Intelligent Information Systems*, 62, 209–230. [DOI 10.1007/s10844-023-00815-y](https://doi.org/10.1007/s10844-023-00815-y). Tạp chí hiển thị SJR 2025 Q2. [SCImago](https://www.scimagojr.com/journalsearch.php?q=24361&tip=sid).
6. Gao, J., & Zhang, J. (2005). “Clustered SVD Strategies in Latent Semantic Indexing.” *Information Processing & Management*, 41(5), 1051–1063. [DOI 10.1016/j.ipm.2004.10.005](https://doi.org/10.1016/j.ipm.2004.10.005). Tạp chí hiển thị SJR 2025 Q1. [SCImago](https://www.scimagojr.com/journalsearch.php?q=12689&tip=sid).
7. Grennan, M. et al. (2019). “GIANT: The 1-Billion Annotated Synthetic Bibliographic-Reference-String Dataset for Deep Citation Parsing.” *27th Irish Conference on Artificial Intelligence and Cognitive Science*, CEUR-WS. [Bài báo](https://ceur-ws.org/Vol-2563/aics_25.pdf), [dataset DOI](https://doi.org/10.7910/DVN/LXQXAO). Nguồn dataset, không phải một trong năm bài tạp chí.
8. scikit-learn documentation: [TfidfVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html), [TruncatedSVD and LSA](https://scikit-learn.org/stable/modules/decomposition.html#truncated-singular-value-decomposition-and-latent-semantic-analysis).

Các quartile trên là SJR năm 2025 được xem trong hồ sơ tạp chí; không được gọi là JCR. Năm bài phương pháp không được mô tả như đã dùng GIANT.

## 12. Tình trạng checklist G12

| Mục | Trạng thái trong bản này | Ghi chú |
|---|---|---|
| RPT-01–06 | Có bằng chứng trong bản nộp | Scope, pipeline, TF-IDF toy, SVD toy, query development Top-5, so sánh E1 |
| RPT-07 | Chưa đạt | Parser gold và accuracy/CI chưa có theo chỉ dẫn chủ dự án |
| RPT-08–12 | Có nội dung trong bản nộp | Metrics, U, pooling, limitations, tài liệu tham khảo và kết luận đúng số liệu |
| RPT-13 | Một phần | Có [phụ lục tái lập](phu_luc_tai_lap_G12.md) với manifest/hash/config/lệnh; qrels, mapping, data/output chi tiết vẫn local theo quy tắc dự án |
| RPT-14 | Chưa nghiệm thu | Chủ dự án yêu cầu bỏ qua lượt replay; chưa xác minh khả năng tái lập độc lập |
| RPT-15 | Đã review | `lsa-reviewer-2` đã rà diễn đạt, nguồn và phân biệt trạng thái (`independence=limited`); xem [`G12 draft review`](../docs/proposal_reviews/G12_draft_review.md) và [review cuối](../docs/proposal_reviews/G12_review.md), khuyến nghị BLOCK đóng G12. |

Đây là bản nộp cuối có giới hạn theo quyết định của chủ dự án; không đồng nghĩa với việc nghiệm thu G12. Review cuối khuyến nghị BLOCK do RPT-07 chưa có parser gold, RPT-13 chưa bàn giao đầy đủ artifact và RPT-14 được chủ dự án yêu cầu bỏ qua nên chưa xác minh tái lập độc lập. G11 đang tạm hoãn; chưa phải quyết định `SKIP_OPTIONAL`. Không thay đổi phương pháp hay kết quả đã khóa.
