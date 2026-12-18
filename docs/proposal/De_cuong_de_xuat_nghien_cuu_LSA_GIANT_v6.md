# ĐẶC TẢ NGHIÊN CỨU VÀ GIAO THỨC THỰC NGHIỆM — PHIÊN BẢN 6

## Ứng dụng Latent Semantic Analysis (LSA) dựa trên TF-IDF và Truncated SVD để truy xuất tài liệu tương tự trên bộ dữ liệu GIANT

**Học phần/Bài tập:** Bài 1.6 – Kỹ thuật LSA (bắt buộc, 50 điểm)<br>
**Loại tài liệu:** Đề cương nghiên cứu và giao thức thực nghiệm dự kiến (*research proposal + experimental protocol*)<br>
**Dữ liệu:** GIANT – *The 1-Billion Annotated Synthetic Bibliographic-Reference-String Dataset for Deep Citation Parsing*<br>
**Nguồn dữ liệu chính thức:** https://doi.org/10.7910/DVN/LXQXAO<br>
**Nhóm thực hiện:** [Điền tên nhóm, thành viên, mã lớp]<br>
**Phạm vi GIANT được giao:** [Chờ xác nhận chính thức: tên tệp, danh sách DOI hoặc phân vùng]<br>
**Phiên bản trước** — [Đặc tả v5](De_cuong_de_xuat_nghien_cuu_LSA_GIANT_v5.md).<br>
**Ngày cập nhật:** 14/12/2026<br>
**Trạng thái** — Có 14 CSV cục bộ đã khảo sát. Phạm vi GIANT được giao và manifest chính thức đang chờ xác nhận. Kết quả kiểm định parser, qrels và chỉ số truy xuất đang ở giai đoạn thiết kế.

> **Phạm vi chứng cứ.** Các số liệu tại §5.2, §5.5 và §6.2 mô tả [14 CSV cục bộ](<1 Billion Citation Dataset/>). Manifest, checksum và log của thực nghiệm sẽ được lập theo phạm vi giảng viên xác nhận. Cỡ mẫu và ngưỡng ở §5.2.4 và §6 là tiêu chí thiết kế.

---

## TÓM TẮT ĐỀ XUẤT

Đề tài nghiên cứu khả năng truy xuất các công trình thư mục có chủ đề phù hợp với câu truy vấn trên **đúng phần GIANT được giảng viên giao**. Quy trình cốt lõi gồm: xác thực dữ liệu → trích xuất và kiểm định trường văn bản → tiền xử lý → ma trận **từ khóa × tài liệu (TF-IDF)** → **Truncated Singular Value Decomposition (SVD)** → **Latent Semantic Analysis (LSA)** → chiếu truy vấn → cosine similarity → Top-K. Thiết lập bắt buộc so sánh **TF-IDF + cosine** với **TF-IDF + LSA + cosine** trên cùng tài liệu và tập truy vấn được gán nhãn độc lập.

Khảo sát 14 CSV cục bộ cho thấy **63.364.642 chuỗi trích dẫn**, **40.505 DOI duy nhất** và **39.765 DOI có tiêu đề sơ bộ dùng được** ở khối style `0`. Thực nghiệm chính **E1_T0/E1_T1** dùng corpus Title-only, 10 truy vấn development và 30 truy vấn test đã chốt. Điểm ghép cặp dùng các truy vấn đủ điều kiện của pool, với số truy vấn và lý do loại được báo ở từng kịch bản. Đối chứng **2 × 2** có corpus, pool và mã cấu hình riêng khi được triển khai.

**Câu hỏi chính:** *LSA có cải thiện chất lượng truy vấn so với TF-IDF thuần trên các bản ghi GIANT trong điều kiện kiểm định công bằng, và sự cải thiện (nếu có) xuất hiện với những kiểu truy vấn nào?*

**Từ khóa:** GIANT; bibliographic metadata; Latent Semantic Analysis; Latent Semantic Indexing; TF-IDF; Truncated SVD; information retrieval; cosine similarity; relevance judgments; reproducibility.

### Cập nhật từ v5

- Chốt cách xử lý pool rỗng, nhãn còn `U` và nhãn thiếu. Tính `IDCG` từ toàn bộ pool tương ứng, kể cả ứng viên bổ sung ngoài Top-10.
- Dùng cùng tập development đủ nhãn cho mọi giá trị $k$. Ghi ngưỡng số truy vấn, khoảng tin cậy và độ nhạy trước khi đánh giá H1.
- Quy định khi dùng Wilson và khi cần bootstrap theo cụm DOI cho các chỉ số kiểm định trích xuất.
- Đo riêng độ phủ unigram và đặc trưng do analyzer tạo. Hoàn tất ví dụ SVD bằng giá trị kỳ dị, ma trận xấp xỉ và sai số hạng thấp.
- Cập nhật trạng thái khảo sát CSV cục bộ và bằng chứng cần có cho phân vùng chính thức.

---

# 1. ĐẶT VẤN ĐỀ

## 1.1. Bối cảnh

Trong truy xuất thông tin truyền thống, hệ thống tìm tài liệu thường dựa trên sự trùng khớp trực tiếp của từ vựng giữa truy vấn và văn bản. Cách tiếp cận này dễ bỏ sót tài liệu liên quan khi người dùng và tài liệu dùng từ khác nhau, đồng thời dễ bị nhiễu do các từ có nhiều nghĩa. Latent Semantic Analysis (LSA), còn được gọi là Latent Semantic Indexing (LSI) trong ngữ cảnh lập chỉ mục và tìm kiếm, sử dụng phân rã SVD để mô hình hóa các quan hệ đồng xuất hiện giữa từ và tài liệu trong không gian số chiều thấp [1], [2].

Trong Bài 1.6, giảng viên yêu cầu trình bày cụ thể quy trình xử lý văn bản, xây dựng ma trận TF-IDF và áp dụng SVD để tìm ma trận xấp xỉ tối ưu phục vụ truy vấn tài liệu tương tự. Bộ dữ liệu bắt buộc là GIANT và mỗi nhóm sử dụng phần được phân công.

GIANT được tạo cho **citation parsing**, tức phân tách các trường trong chuỗi tài liệu tham khảo. Nhóm sẽ xây bộ nhãn riêng để đánh giá mức liên quan giữa truy vấn và tài liệu [7].

## 1.2. Vấn đề nghiên cứu

Xét tập tài liệu sau tiền xử lý:

$$
\mathcal{D}=\{d_1,d_2,\ldots,d_n\}
$$

và một câu truy vấn đầu vào $q$. Bài toán là tìm danh sách $\operatorname{TopK}(q)\subseteq\mathcal{D}$ gồm những bản ghi thư mục liên quan nhất, được xếp hạng theo độ tương đồng trong không gian TF-IDF hoặc LSA.

Vấn đề trung tâm không chỉ là tính được ma trận SVD, mà là **chứng minh cách ma trận hạng thấp được xây dựng, cách truy vấn được ánh xạ vào cùng không gian và chất lượng xếp hạng có thay đổi hay không**.

## 1.3. Lý do lựa chọn

- Khớp trực tiếp với yêu cầu bắt buộc của bài tập: tiền xử lý → TF-IDF → SVD → LSA → truy vấn tương tự.
- Có nền tảng lý thuyết rõ ràng từ nghiên cứu về LSA/LSI và ứng dụng SVD trong tìm kiếm [1]–[4].
- Cho phép kiểm chứng định lượng tác động của số chiều giữ lại $k$, cách chọn văn bản từ GIANT và chi phí tính toán.
- Bộc lộ những vấn đề thực tế của dữ liệu tổng hợp: trùng DOI, nhiều citation style và văn bản ngắn.

## 1.4. Tính chất của đề tài

Đây là **nghiên cứu thực nghiệm tái hiện và đánh giá phương pháp**, không tuyên bố phát minh thuật toán SVD/LSA mới. Giá trị đóng góp nằm ở việc xây dựng quy trình đúng, công bố giả định, tái lập phép tính và kiểm chứng có kiểm soát trên GIANT.

---

# 2. MỤC TIÊU, CÂU HỎI VÀ GIẢ THUYẾT

## 2.1. Mục tiêu tổng quát

Thiết kế, triển khai và đánh giá một quy trình truy xuất tài liệu tương tự dựa trên TF-IDF kết hợp Truncated SVD/LSA trên tập con GIANT được giao, bảo đảm tính đúng đắn toán học, tính minh bạch dữ liệu và khả năng tái lập thực nghiệm.

## 2.2. Mục tiêu cụ thể

**MT1 – Nguồn dữ liệu và tính toàn vẹn.** Chốt phần GIANT được giao, tạo manifest tệp, checksum, log đọc CSV; kiểm kê DOI, citation style và tỷ lệ trùng lặp.

**MT2 – Độ chính xác parser.** Thiết lập quy trình trích xuất tiêu đề/trường thư mục và đánh giá trên mẫu được gán nhãn thủ công trước khi lập chỉ mục chính.

**MT3 – TF-IDF.** Trình bày phép tính TF, IDF, chuẩn hóa L2 và xây dựng ma trận từ khóa × tài liệu; đối chiếu một ví dụ tính tay với đầu ra máy tính; định nghĩa rõ `N_fit` và `N_index`.

**MT4 – SVD/LSA.** Xây dựng ma trận xấp xỉ hạng thấp, giải thích $U_k,\Sigma_k,V_k^T$, sai số xấp xỉ, tỷ lệ năng lượng giữ lại, giới hạn của solver gần đúng và lựa chọn $k$ trên development.

**MT5 – Truy vấn tài liệu tương tự.** Chiếu truy vấn bằng cùng vocabulary/IDF và cơ sở SVD, tính cosine, trả Top-5/Top-10 có DOI truy vết được.

**MT6 – Đối chứng công bằng.** So sánh TF-IDF và LSA trên cùng tập DOI Title-only. Khi đủ nguồn lực, đánh giá ảnh hưởng của biểu diễn văn bản bằng đối chứng 2 × 2 và khảo sát tác động của các kiểu trích dẫn trên cùng DOI.

**MT7 – Đánh giá có căn cứ.** Xây dựng bộ truy vấn phân tầng, qrels độc lập; kiểm soát thiên lệch của pooling và nhãn `U`, khóa tham số trước test; báo cáo pooled nDCG@10, P@5, MRR@10, độ phủ truy vấn, thời gian/bộ nhớ và khoảng tin cậy khi phù hợp.

## 2.3. Câu hỏi nghiên cứu

- **RQ1:** Chất lượng và độ tin cậy của quá trình trích xuất tiêu đề từ phần GIANT được giao đạt mức nào, và sai sót ảnh hưởng ra sao tới corpus cuối?
- **RQ2:** Trên cùng tập DOI và qrels, TF-IDF + LSA có cải thiện nDCG@10 so với TF-IDF + cosine hay không?
- **RQ3:** Số chiều $k$ ảnh hưởng thế nào tới năng lượng giữ lại, chất lượng truy vấn, chi phí online/offline, dung lượng sparse/dense và tỷ lệ vector truy vấn bằng 0 sau chiếu?
- **RQ4 (đối chứng khuyến nghị):** Title-only khác Full-reference cleaned như thế nào về hiệu quả truy xuất, đặc biệt giữa nhóm truy vấn trùng từ và nhóm diễn đạt lại?
- **RQ5 (mở rộng):** Việc giữ nhiều citation style cho một DOI thay vì khử trùng lặp ảnh hưởng thế nào tới phân bố từ, thứ hạng và chi phí?

## 2.4. Giả thuyết cần kiểm chứng

- **H1 – Giả thuyết chính:** Với **Title-only** và bộ truy vấn test đã khóa, trung bình $\Delta\mathrm{nDCG@10}=\mathrm{nDCG@10}_{\mathrm{LSA}}-\mathrm{nDCG@10}_{\mathrm{TFIDF}}>0$. Đây là giả thuyết **cần kiểm định**, không phải kết luận trước.
- **H2:** Chất lượng truy xuất theo $k$ có thể không đơn điệu; giữ nhiều năng lượng ma trận không mặc nhiên làm tăng độ liên quan.
- **H3 – Phân tích thứ cấp:** Lợi ích hoặc bất lợi của LSA khác nhau giữa truy vấn trùng từ, diễn đạt lại và truy vấn chuyên ngành; sự khác biệt được diễn giải cùng độ phủ vocabulary và tỷ lệ OOV.
- **H4 – Phân tích thứ cấp:** Biểu diễn Full-reference cleaned làm thay đổi chất lượng truy xuất so với Title-only, nhưng hướng thay đổi chưa được giả định.

**H0 cho H1.** Chênh lệch nDCG@10 trung bình trên truy vấn test $\leq 0$. Báo chênh lệch ghép cặp và khoảng tin cậy bootstrap 95%. Dùng tiêu chí hỗ trợ H1 đã định ở §6.4, với số lượng truy vấn đủ nhãn và mức dao động giữa các kịch bản được chốt trước test.

---

# 3. PHẠM VI NGHIÊN CỨU VÀ GIỚI HẠN

## 3.1. Phạm vi dữ liệu

- **Dữ liệu thực nghiệm.** Xác nhận tên tệp, phạm vi bản ghi hoặc tiêu chí lọc theo phân công của giảng viên. Tính thống kê corpus từ phạm vi đó và lưu manifest.
- **Đơn vị tài liệu:** Một công trình thư mục được định danh bằng DOI chuẩn hóa; mặc định mỗi DOI có một bản đại diện để tránh trùng lặp citation style.
- **Phạm vi thông tin:** GIANT là tập chuỗi tham khảo tổng hợp từ metadata, không phải full text hay benchmark relevance có sẵn; không được tự coi citation parsing labels là nhãn liên quan truy vấn.
- **Ngôn ngữ:** Giữ Unicode; mô hình chính xét truy vấn tiếng Anh, thống kê phân bố ngôn ngữ tiêu đề thay vì suy luận từ locale tạo citation. Kết luận không mặc nhiên mở rộng sang ngôn ngữ khác.
- **Dữ liệu khảo sát.** Các phép đếm đã tái kiểm trên 14 CSV cục bộ ở §5.2 dùng để ước lượng tài nguyên và thiết kế lấy mẫu.

## 3.2. Giới hạn phương pháp

- **Bắt buộc:** TF-IDF, SVD, LSA và cosine similarity.
- **Baseline bắt buộc:** TF-IDF + cosine similarity.
- **Mở rộng tùy nguồn lực:** BM25, lựa chọn nhiều trường văn bản, nghiên cứu ảnh hưởng của citation style, phân tích lỗi.
- Không thay SVD bằng LDA, Word2Vec, BERT hoặc LLM trong mô hình chính, vì sẽ lệch yêu cầu của thầy.
- Không đặt mục tiêu tái tạo toàn bộ gần một tỷ bản ghi GIANT nếu máy tính và phạm vi phân công không cho phép.

## 3.3. Định nghĩa “tài liệu tương tự”

Một tài liệu được coi là có mức liên quan khi **tiêu đề và metadata khoa học** cung cấp bằng chứng đáp ứng nhu cầu thông tin của truy vấn; trùng DOI, tác giả, năm hoặc kiểu trình bày trích dẫn **không đủ** để coi là liên quan về chủ đề. Mức liên quan được đánh giá độc lập theo thang 0–2; trường hợp không thể suy ra từ metadata phải được xử lý theo giao thức ở §6.2, không mặc định gán 0.

## 3.4. Phân cấp bằng chứng và điều kiện đưa dữ liệu vào nghiên cứu

| Loại thông tin | Nguồn | Cách trình bày bắt buộc |
|---|---|---|
| **A – khảo sát cục bộ** | 14 CSV ở §5.2 và các phép đếm đã kiểm tra lại | Ghi phạm vi, mẫu số và cách thu số liệu |
| **B – kết quả được xác minh trên phân vùng chính thức** | Manifest, SHA-256, log, corpus mapping, parser gold và qrels có thể truy vết | Ghi phiên bản dữ liệu, cấu hình, công thức đối soát, số đo thực và thời điểm |
| **C – tham số thiết kế** | Đặc tả v6 | Ghi số lượng mục tiêu, ngưỡng và quy tắc đã chốt |
| **D – tài liệu học thuật bên ngoài** | Nhà xuất bản, Dataverse, SCImago, scikit-learn | Dẫn DOI/URL, phân biệt công bố và dữ liệu tự đo |

**Tiêu chí đưa DOI vào chỉ mục chính.** DOI chuẩn hóa hợp lệ, có tiêu đề trích xuất dùng được và có vector TF-IDF Title-only khác 0 theo cấu hình đã khóa. Ghi số DOI bị loại theo từng lý do. Đối chứng Title-only/Full-reference cleaned, nếu chạy, lấy giao của hai tập DOI có vector hợp lệ theo §5.3 và §5.8.

---

# 4. CƠ SỞ LÝ THUYẾT VÀ TỔNG QUAN NGHIÊN CỨU

## 4.1. Truy xuất thông tin bằng mô hình không gian vector

Mỗi tài liệu được biểu diễn bằng một vector trọng số từ khóa. Truy vấn được đưa về cùng bộ từ vựng; độ tương đồng giữa truy vấn và tài liệu có thể tính bằng cosine similarity. Mô hình truyền thống phụ thuộc vào trùng khớp từ, trong khi LSI tìm các quan hệ tiềm ẩn thông qua cấu trúc đồng xuất hiện [1], [3].

## 4.2. TF-IDF và hai mẫu số cần phân biệt

Gọi $D_{\mathrm{fit}}$ là tập tài liệu hợp lệ được đưa vào quá trình **học vocabulary và IDF**. Đặt $N_{\mathrm{fit}}=|D_{\mathrm{fit}}|$; $c_{ij}$ là số lần từ $t_i$ xuất hiện trong tài liệu $d_j$; $df_{\mathrm{fit}}(t_i)$ là số tài liệu trong $D_{\mathrm{fit}}$ có từ $t_i$.

Với `sublinear_tf=True` và `smooth_idf=True`, lựa chọn nhất quán với scikit-learn [9] là:

$$
\operatorname{tf}(t_i,d_j)=\begin{cases}1+\log c_{ij},&c_{ij}>0\\0,&c_{ij}=0\end{cases}
$$

$$
\operatorname{idf}(t_i)=\log\left(\frac{1+N_{\mathrm{fit}}}{1+df_{\mathrm{fit}}(t_i)}\right)+1,
\qquad w_{ij}=\operatorname{tf}(t_i,d_j)\operatorname{idf}(t_i).
$$

Nếu `norm='l2'`, chia mỗi **vector tài liệu** cho chuẩn Euclid của chính nó. Với vector không rỗng, đặt $\tilde w_{ij}=w_{ij}/\sqrt{\sum_{a=1}^{m}w_{aj}^{2}}$; đây là trọng số **sau chuẩn hóa** được dùng để lập chỉ mục. Cấu hình phải thống nhất với ví dụ tính tay, ma trận và phép biến đổi truy vấn.

Sau khi học TF-IDF, có thể phát sinh tài liệu có vector bằng 0 do ngưỡng `min_df`, vocabulary hoặc tiền xử lý. Đặt:

$$
N_{\mathrm{index}}=\#\{d\in D_{\mathrm{fit}}:\lVert\mathrm{tfidf}(d)\rVert_2>0\}.
$$

**Phân biệt bắt buộc:** Nếu **lọc vector 0 sau khi fit** mà không fit lại, IDF vẫn dùng $N_{\mathrm{fit}}$ (không dùng $N_{\mathrm{index}}$). Báo cáo cả hai và tỷ lệ rơi rụng. Nếu lựa chọn *fit lại* trên tập lọc, toàn bộ vocabulary/IDF và ma trận phải tính lại từ đầu và công bố như cấu hình khác; không âm thầm trộn hai quy trình.

## 4.3. Ma trận từ khóa × tài liệu

Đặt $m$ là số đặc trưng trong vocabulary đã fit, $n=N_{\mathrm{index}}$ là số DOI có vector khác 0 được lập chỉ mục. Ma trận có dạng:

$$
A=[\tilde w_{ij}]\in\mathbb{R}^{m\times n},\qquad X=A^T\in\mathbb{R}^{n\times m}.
$$

- **Hàng của $A$:** từ/đặc trưng; **cột của $A$:** công trình DOI.
- **Hàng của $X$:** DOI; **cột của $X$:** từ/đặc trưng. Đây là quy ước lưu trữ thông dụng của scikit-learn.
- Dùng ma trận thưa CSR/CSC và chỉ chuyển vị ở mức logic hoặc thao tác sparse; không được tạo ma trận đặc kích thước lớn.
- Bảo đảm mapping `row_index ↔ document_id ↔ normalized_doi ↔ file/record/style` nhất quán sau mọi lần lọc.

Khi trình bày ma trận cho thầy, dùng $A$ theo định dạng **từ khóa × tài liệu**, còn khi triển khai thuật toán có thể dùng $X=A^T$ và phải nêu rõ thao tác chuyển vị.

## 4.4. Singular Value Decomposition và xấp xỉ hạng thấp

Với $r=\operatorname{rank}(A)$, SVD có dạng:

$$
A=U\Sigma V^T,
$$

trong đó các cột của $U$ và $V$ trực chuẩn; $\Sigma$ chứa các giá trị kỳ dị $\sigma_1\geq\cdots\geq\sigma_r>0$.

Giữ $k<r$ thành phần đầu:

$$
A_k=U_k\Sigma_k V_k^T,
$$

với $U_k\in\mathbb{R}^{m\times k}$, $\Sigma_k\in\mathbb{R}^{k\times k}$, $V_k^T\in\mathbb{R}^{k\times n}$.

Theo định lý Eckart–Young–Mirsky, **SVD cắt ngọn chính xác** cho ma trận xấp xỉ hạng không quá $k$ có sai số tối thiểu theo chuẩn Frobenius:

$$
A_k\in\underset{\operatorname{rank}(B)\leq k}{\arg\min}\,\lVert A-B\rVert_F.
$$

Sai số và tỷ lệ năng lượng giữ lại:

$$
E_k=\frac{\lVert A-A_k\rVert_F}{\lVert A\rVert_F}, \qquad
R_k=\frac{\sum_{i=1}^{k}\sigma_i^2}{\sum_{i=1}^{r}\sigma_i^2}.
$$

**Lưu ý:** Truncated SVD bằng thuật toán ngẫu nhiên thường chỉ *xấp xỉ* nghiệm cắt ngọn tối ưu. Không được tuyên bố ma trận đầu ra luôn đạt tối ưu chính xác nếu chỉ sử dụng một thuật toán SVD gần đúng. Ngoài ra, tối ưu sai số ma trận **không đồng nghĩa** với tối ưu độ liên quan của kết quả tìm kiếm.

## 4.5. Biểu diễn LSA và truy vấn

Với quy ước ma trận $A$ là **từ × tài liệu**, chọn hệ tọa độ nhất quán:

- Vector tài liệu trong không gian LSA: $z_j=\Sigma_k V_k^T[:,j]\in\mathbb{R}^{k}$.
- Truy vấn $q\in\mathbb{R}^{m}$ được biến đổi TF-IDF bằng **chính bộ từ vựng và IDF của tập tài liệu**.
- Phép chiếu truy vấn: $z_q=U_k^Tq\in\mathbb{R}^{k}$.
- Độ tương đồng:

$$
\operatorname{sim}(q,d_j)=\frac{z_q^Tz_j}{\lVert z_q\rVert_2\,\lVert z_j\rVert_2}.
$$

Các tài liệu có $\operatorname{sim}$ lớn nhất được xếp đầu danh sách. Đây là một lựa chọn tọa độ có tính nhất quán; **không được** dùng $z_q=U_k^Tq$ nhưng tự ý thay $z_j$ bằng $V_k^T[:,j]$ mà không giải thích phép cân trọng số theo giá trị kỳ dị.

Khi vector TF-IDF của truy vấn hoặc vector truy vấn sau phép chiếu có chuẩn bằng 0, hệ thống trả về danh sách rỗng kèm thông báo “không đủ thông tin để xếp hạng”.

Với scikit-learn, đặt $X=A^T$ và $W=\texttt{components\_.T}\in\mathbb{R}^{m\times k}$. Dùng cùng `TruncatedSVD.transform` để tính tọa độ tài liệu $XW$ và tọa độ truy vấn $q^TW$. Chuẩn hóa L2 các tọa độ hợp lệ trước khi tính cosine. Với cơ sở cột trực chuẩn $W$, tỷ lệ năng lượng Frobenius giữ lại và sai số tương đối của phép chiếu được tính trực tiếp từ ma trận thưa và tọa độ đã chiếu [9].

$$
R_k^{\mathrm{proj}}=\frac{\lVert XW\rVert_F^2}{\lVert X\rVert_F^2},
\qquad E_k^{\mathrm{proj}}=\sqrt{1-R_k^{\mathrm{proj}}}.
$$

Các đại lượng trên tương ứng với xấp xỉ $XWW^T$. Có thể đo chúng mà không tạo ma trận tái dựng đặc. Nếu báo cáo thêm `explained_variance_ratio_`, ghi rõ chỉ số này đo phương sai giải thích [9].

## 4.6. Các công trình tham khảo và mức liên quan

**Năm công trình tạp chí phục vụ yêu cầu Q1/Q2** là [2]–[6]. Quartile của tạp chí được kiểm tra theo **SCImago/SJR năm 2025** (không phải xếp hạng riêng từng bài và không mặc nhiên là JCR); bài [1] là công trình khởi nguyên LSA, bài [7] là nguồn GIANT.

| Mã | Công trình | Tạp chí / SJR 2025 | Đóng góp dùng trong bài tập | Không được suy diễn |
|---|---|---|---|---|
| [1] | Deerwester et al. (1990) | *JASIS* – không gán Q lịch sử | LSA/LSI, chiếu truy vấn, SVD | Không tính vào năm bài Q1/Q2 |
| [2] | Berry, Dumais & O’Brien (1995) | *SIAM Review* – **Q1** | SVD cho ma trận thưa, chi phí và truy xuất | Không dùng GIANT |
| [3] | Lochbaum & Streeter (1989) | *Information Processing & Management* – **Q1** | So sánh LSI/VSM, trọng số từ, baseline | Không dùng GIANT |
| [4] | Kontostathis & Pottenger (2006) | *Information Processing & Management* – **Q1** | Giải thích hiệu năng và đồng xuất hiện từ | Không dùng GIANT |
| [5] | Qi, Hessen & van der Heijden (2024) | *Journal of Intelligent Information Systems* – **Q2** | Tác động trọng số, số chiều, giới hạn LSA | Không dùng GIANT |
| [6] | Gao & Zhang (2005) | *Information Processing & Management* – **Q1** | Clustered SVD trên corpus không đồng nhất | Không triển khai clustered SVD trong phương pháp bắt buộc |
| [7] | Grennan et al. (2019) | Kỷ yếu AICS, không phải bài journal Q1/Q2 | Nguồn gốc, cấu trúc và giới hạn dữ liệu GIANT | Không phải benchmark IR có sẵn qrels |

**Lưu ý hệ quy chiếu:** SCImago ghi nhận SJR 2025 cho *SIAM Review* = 2,331 (Q1), *Information Processing & Management* = 1,845 (Q1) và *Journal of Intelligent Information Systems* = 0,775 (Q2) [8]. Nếu thầy yêu cầu JCR/Web of Science hoặc quartile đúng **năm xuất bản**, phải kiểm tra theo hệ tương ứng và sửa nhãn; không coi SJR 2025 là minh chứng của JCR.

**Phân tích so sánh:** [2] củng cố cơ sở thuật toán SVD; [3] chứng minh cần có baseline lexical; [4] gợi ý giải thích hiện tượng ngữ nghĩa tiềm ẩn; [5] cho thấy LSA không luôn tối ưu; [6] cho biết SVD trên corpus không đồng nhất có thể bị giảm hiệu quả. Vì vậy, nghiên cứu hiện tại tập trung vào **đánh giá có kiểm soát trên chuỗi trích dẫn ngắn**, không tuyên bố tự phát triển SVD mới.

## 4.7. Khoảng trống ứng dụng trong phạm vi bài tập

Các công trình [1]–[6] đặt nền tảng cho phương pháp LSA, nhưng chưa được xác minh là đã chạy trên GIANT. GIANT được tạo chủ yếu cho citation parsing [7], không cung cấp sẵn qrels về độ liên quan theo chủ đề. Vì vậy, phạm vi đóng góp **thực tế** là xây dựng corpus truy xuất từ metadata GIANT, kiểm soát trùng DOI, kiểm định parser và đánh giá LSA so với TF-IDF dưới giao thức minh bạch. Đây là **động cơ của bài tập**, chưa đủ căn cứ để tuyên bố phát hiện khoảng trống nghiên cứu toàn cầu.

---

# 5. PHƯƠNG PHÁP NGHIÊN CỨU

## 5.1. Thiết kế tổng thể

```text
Xác nhận phần GIANT được giảng viên phân công
    ↓
Manifest + SHA-256 + kiểm tra schema/CSV + kiểm kê DOI/style
    ↓
Parser title/metadata → kiểm định bộ gold thủ công → sửa parser nếu không đạt
    ↓
Khử trùng DOI, chọn bản ghi đại diện, lưu lineage
    ↓
Corpus Title-only cho so sánh chính T0/T1
    ↓
Tiền xử lý nhất quán, TF-IDF (lưu N_fit và N_index)
    ├── TF-IDF + cosine (baseline)
    └── Truncated SVD → LSA + cosine (mô hình chính)
    ↓
Tập truy vấn phân tầng đã chốt → development → khóa k/cấu hình
    ↓
Test T0/T1 → pool Top-10 theo DOI → chấm mù → chỉ số ghép cặp
    ↓
Phân tích sai số, sai lệch theo loại truy vấn, tài nguyên và tái lập
```

Chốt nhu cầu thông tin và tập truy vấn trước khi xem thứ hạng, sau đó chọn cấu hình bằng development. Nếu chạy đối chứng 2 × 2, áp dụng quy trình riêng ở §5.8 và §6.2.2.

## 5.2. Kiểm toán GIANT, trích xuất và độ tin cậy dữ liệu

### 5.2.1. Schema và phạm vi

Cả 14 CSV cục bộ có header `"doi","articleType","citationStyle","citationStringAnnotated",`. Dấu phẩy cuối tạo cột thứ năm rỗng. Giữ bốn trường theo đặc tả GIANT [7] sau khi xác minh cột cuối rỗng. Với phần được giao, dùng bộ đọc CSV hỗ trợ trường có dấu phẩy, ngoặc kép và xuống dòng, rồi kiểm tra lại cách mã hóa và schema.

| Trường | Vai trò |
|---|---|
| `doi` | Định danh DOI gốc; chuẩn hóa DOI riêng để gom trùng; giữ bản gốc để truy vết |
| `articleType` | Phân tầng mô tả nguồn; đối chiếu index GIANT khi giải thích mã |
| `citationStyle` | Kiểm kê định dạng, chọn bản đại diện, thí nghiệm tác động kiểu trích dẫn |
| `citationStringAnnotated` | Chuỗi tham khảo gắn nhãn để trích `title`, `container-title`, tác giả... |
| Cột rỗng (nếu có) | Chỉ bỏ khi đã xác minh đúng rỗng ở từng bản ghi |

**14 tệp đã khảo sát** có tên `1 Billion Citation Dataset, v1 (N).csv`, với $N\in\{17,124,125,126,127,168,169,170,171,211,212,213,214,215\}$. Phạm vi giảng viên giao đang chờ xác nhận.

### 5.2.2. Khảo sát 14 CSV cục bộ

14 CSV có sẵn trong thư mục dữ liệu cục bộ. Kiểm tra lại trên tệp nguồn gồm quét cấu trúc bản ghi và đếm DOI/style, đọc toàn bộ khối style `0` và kiểm tra độ phủ từ vựng sơ bộ. Hai tỷ lệ trên mẫu 140.000 bản ghi đến từ 140 cửa sổ của khảo sát cục bộ, mỗi cửa sổ đọc 1.000 bản ghi sau khi xác định ranh giới CSV. Manifest của phân vùng chính thức đang chờ xác nhận phạm vi.

| Chỉ số trên 14 CSV | Giá trị khảo sát | Cách đối soát khi lập manifest chính thức |
|---|---:|---|
| Dung lượng 14 CSV | 28.104.963.125 byte (28,10 GB) | File listing và tổng `file_size_bytes` từ manifest |
| Tổng chuỗi trích dẫn | 63.364.642 | `row_count` theo từng CSV và log bộ đọc chuẩn |
| DOI duy nhất | 40.505 | Danh sách DOI chuẩn hóa/đối soát cardinality trên phép hợp tập |
| Bản ghi thiếu DOI | 0 | Log `missing_doi_count` theo tệp |
| Dòng dư nếu một bản/DOI | 63.324.137 (99,94%) | `row_count_total - unique_doi_global` và mẫu số công bố |
| Mã citation style khác nhau | 1.564 | Danh sách mã và tần suất sau hợp các tệp |
| Khối style `0` | 40.521 bản ghi; 40.505 DOI | Log bộ lọc style theo mỗi tệp |
| DOI có tiêu đề sơ bộ dùng được | 39.765 | `parser_audit.csv`, quy tắc hợp lệ và danh sách DOI |
| XML parse lỗi ở style `0` | 2.454/40.521 (6,06%) | Log parser theo bản ghi + phiên bản quy tắc |
| Thiếu cặp thẻ `<title>` trên mẫu cửa sổ | 6.217/140.000 (4,44%) | Mẫu đã chọn, seed, phương pháp cửa sổ |
| XML parse lỗi trên mẫu nhiều style | 33.439/140.000 (23,89%) | Mẫu và log parser cùng cấu hình |

Tỷ lệ 4,44% và 23,89% chỉ mô tả các cửa sổ được chọn. Tỷ lệ 6,06% đo lỗi parse XML nghiêm ngặt ở khối style `0`. Độ chính xác trích tiêu đề được đo trên mẫu chuẩn ở §5.2.4. Khi chốt phân vùng chính thức, tính lại thống kê với manifest và log của chính phân vùng đó theo §5.2.3.

### 5.2.3. Manifest, quy tắc đối soát và chuẩn hóa DOI

Đối với **phân vùng chính thức** đã được giảng viên xác nhận, xuất `manifest.csv`, **mỗi hàng một tệp**:

`file_name,relative_path,file_size_bytes,sha256,file_version,row_count,parse_error_count,missing_doi_count,unique_doi_count,distinct_style_count,scan_utc,parser_version`

Đồng thời xuất `doi_audit.csv`/`style_counts.csv` và `audit_log.jsonl` để có thể xác thực số liệu tổng hợp. Các bước đối soát tối thiểu:

1. **Phạm vi đầu vào:** đối chiếu `assigned_files.csv` (tên, phạm vi, ngày xác nhận phân công) với tệp thật; kiểm tra kích thước và SHA-256. Không cộng tệp ngoài danh sách.
2. **Đọc dữ liệu:** dùng parser CSV hỗ trợ dấu phẩy, quote và trường nhiều dòng; đếm theo **bản ghi CSV** (không theo số newline); thống kê lỗi và bản ghi bị bỏ có lý do.
3. **Tổng số bản ghi:** `total_rows == sum(manifest.row_count)`; so sánh với số hàng đã nhận và số bị loại; lỗi parse không được lặng lẽ biến mất khỏi mẫu số.
4. **DOI toàn cục:** chuẩn hóa DOI nhất quán, tạo danh sách DOI duy nhất ở cấp **toàn bộ phân vùng**; không cộng `unique_doi_count` theo tệp để suy ra DOI toàn cục vì DOI có thể lặp xuyên tệp.
5. **Kiểm tra style:** đếm tần suất mỗi `citationStyle` và kiểm tra `sum(style_counts)==count(valid_style_rows)`; làm rõ bản ghi style thiếu/sai mã.
6. **Kiểm tra tiêu đề:** lưu `title_raw`, `title_clean`, `extraction_method`, `parse_status`, lỗi phục hồi và lý do loại; đối chiếu số DOI qua từng bước bằng bảng funnel.
7. **Phép thử hậu kiểm:** chọn ngẫu nhiên một số DOI từ danh sách cuối và truy vết ngược `DOI → file → record_number → citationStringAnnotated → title`.
8. **Xác nhận:** `audit_validation.md` chỉ đánh dấu *pass* khi các điều kiện và chênh lệch so với bản báo cáo cũ được ghi rõ.

Chuẩn hóa DOI bằng trim khoảng trắng, bỏ tiền tố `doi:`/URL DOI hợp lệ và hạ ASCII case để tạo khóa; luôn giữ giá trị `doi_raw` và nguyên chuỗi tham khảo để đối soát. DOI không hợp lệ vào nhóm lỗi riêng, không tự ý gộp. Với DOI có nhiều title khác nhau, lưu `title_conflict`; không coi các DOI khác nhau có cùng title là một DOI.

**Chọn bản đại diện:** ưu tiên bản `citationStyle=0` có tiêu đề hợp lệ; bản dự phòng được chọn theo mã style, đường dẫn và thứ tự bản ghi cố định. Ghi `normalized_doi,source_file,record_number,citationStyle,extraction_method,title_raw,title_clean,exclusion_reason` và trạng thái parser. Chỉ được tối ưu đọc khối style đầu tiên sau khi đã xác minh bố cục trên **phân vùng thực tế được giao**.

**Lấy mẫu EDA/kiểm định.** Lấy mẫu theo bản ghi CSV hợp lệ, ghi seed, kích thước tầng và xác suất chọn nếu có. Có thể dùng reservoir sampling phân tầng khi duyệt tuần tự. Với mẫu cửa sổ cục bộ, báo tỷ lệ theo các bản ghi đã đọc và nêu cách chọn cửa sổ.

**Gói bằng chứng tối thiểu:** `assigned_files.csv`, `manifest.csv`, `doi_audit.csv`, `style_counts.csv`, `parser_audit.csv`, `audit_log.jsonl`, `audit_validation.md` và script/lệnh tái tạo cùng phiên bản môi trường; các tệp này là **đầu ra phải tạo**, không phải tệp đã có sẵn.

### 5.2.4. Kiểm định chất lượng trích xuất trước TF-IDF

**Quy mô kế hoạch:** 300 **bản ghi** từ phần GIANT được giao; khoảng 150 cho tập chỉnh quy tắc và 150 cho holdout kiểm tra, tách hoàn toàn theo DOI chuẩn hóa. Đây là **mục tiêu**, chưa có bộ gold gán nhãn.

**Phân tầng hai chiều:** nghiệp vụ **style `0` / style dự phòng** × kết quả trích sơ bộ **`parse_ok` / `recovered` / `missing_or_failed`**, tối đa sáu tầng không rỗng. Trước khi phân mẫu, báo `N_h` (quy mô đủ điều kiện) của từng tầng. Nếu số lượng đủ, cố gắng dành **ít nhất 20 mẫu holdout cho mỗi tầng không rỗng** (tối đa 120 trong sáu tầng), phần dư phân theo tỷ trọng hoặc tập trung vào tầng có nguy cơ cao theo kế hoạch đã chốt. Nếu một tầng quá nhỏ, lấy hết và công bố `n_h`, không tuyên bố thống kê chính xác cho tầng đó. Ca lỗi hiếm có thể thêm riêng để phân tích chất lượng nhưng **không cộng vào mẫu ước lượng xác suất**.

**Tách mẫu theo DOI.** Một DOI chỉ xuất hiện ở tập chỉnh hoặc ở tập kiểm tra, kể cả khi có nhiều citation styles. Ghi số DOI khác nhau, số bản ghi và xác suất lấy mẫu theo tầng nếu có. Khóa quy tắc parser trước khi mở nhãn holdout. Nếu sửa sau khi xem holdout, dùng một holdout mới gồm các DOI độc lập để kiểm tra lần sửa.

**Gold:** hai người gán nhãn độc lập trên chuỗi gốc (không nhìn kết quả parser), chọn `title_text`, `not_present` hoặc `unrecoverable`; bất đồng được phân xử, lưu nhãn từng người và bằng chứng từ bản ghi. Parser tắt DTD/external entity, phục hồi XML có giới hạn và lưu lý do thất bại; không nhận mọi chuỗi không rỗng là title đúng.

**Báo cáo holdout, không chỉ điểm trung bình:**

| Chỉ số | Định nghĩa/ước lượng | Bất định phải công bố |
|---|---|---|
| Exact Match (EM) | Tỷ lệ khớp gold sau chuẩn hóa trên mọi trường hợp gold đọc được, tính bỏ sót là sai | Wilson 95% hoặc bootstrap theo DOI theo quy tắc bên dưới |
| Token Precision/Recall/F1 | Tính theo token dựa trên gold; trích thiếu một title có gold thì F1=0 | Trung bình macro theo bản ghi và CI bootstrap **theo cụm DOI** khi đủ dữ liệu |
| Extraction coverage | Tỷ lệ bản ghi xuất được title sử dụng được trong từng nhóm | Tỷ lệ, mẫu số và khoảng tin cậy theo cùng quy tắc với EM |
| False acceptance | Trả title dù gold `not_present` | Tỷ lệ trong nhóm gold tương ứng và số ca tuyệt đối |
| Lỗi theo tầng | `parse_ok`, `recovered`, `missing_or_failed` × style | `N_h`, `n_h`, điểm, CI và 3–5 ví dụ lỗi điển hình |

**Quy tắc khoảng tin cậy.** Dùng Wilson 95% cho EM và extraction coverage trong tầng lấy mẫu ngẫu nhiên với trọng số đều, tối đa một bản ghi mỗi DOI và số mẫu đủ. Khi giữ nhiều phiên bản cùng DOI, bootstrap theo cụm DOI cho cả EM, coverage và token F1. Mỗi lần lấy lại mẫu giữ các bản ghi của DOI cùng nhau và áp dụng trọng số của thiết kế lấy mẫu khi có. Với ước lượng gộp qua nhiều tầng, giữ quan hệ của cùng DOI qua các tầng. Nếu không đủ DOI độc lập, báo số đếm, tỷ lệ và giới hạn của mẫu.

Nếu lấy dư nhóm lỗi, chỉ ước lượng tổng thể khi có xác suất lấy mẫu hoặc trọng số phù hợp. Với EM chung, chia tổng có trọng số của số trường hợp khớp cho tổng có trọng số của các trường hợp có gold đọc được. Báo số ca `unrecoverable` riêng.

**Ngưỡng kỹ thuật dự kiến.** Đặt EM ≥ 95% và macro token F1 ≥ 0,98 cho ước lượng điểm trên holdout có gold đọc được. Báo khoảng tin cậy theo thiết kế mẫu và lưu ý khi cận dưới EM thấp hơn 95%. Nếu ước lượng điểm dưới mục tiêu, sửa trên tập chỉnh và đánh giá bằng holdout mới khi đủ nguồn lực. Nếu chưa thể đánh giá lại, ghi mức đạt và giới hạn trước khi chốt corpus.

**Điều kiện P0 trước corpus chính:** có `parser_gold.csv`, `parser_eval.md`, bảng EM/F1 và CI theo nhóm khả thi, báo cáo false acceptance và ít nhất 10 lỗi khó kèm DOI hoặc ID bản ghi. Với cấu hình Full-reference cleaned ở E3, thêm đánh giá riêng cho author/container-title/publisher trong mẫu đủ lớn; không tự suy rộng EM title sang chất lượng trường khác.

## 5.3. Biểu diễn văn bản và phạm vi lập chỉ mục

`E1_T0`/`E1_T1` dùng biểu diễn **T**, với một bản ghi đại diện cho mỗi DOI có tiêu đề hợp lệ. E3 tạo cả T và R từ cùng bản ghi đại diện của từng DOI tham gia đối chứng.

- **T – Title-only:** văn bản chỉ chứa tiêu đề công trình đã được xác minh/trích xuất hợp lệ; đây là **thiết lập chính** của giả thuyết H1.
- **R – Full-reference cleaned:** ghép tiêu đề, tác giả, tên nơi xuất bản và nhà xuất bản nếu trường đó có trong bản ghi; bỏ DOI, URL, năm, số tập, số kỳ, trang và thông tin máy móc không đại diện chủ đề. Không áp dụng quy tắc loại metadata tùy ý khác nhau theo từng hệ thống.

`E1_T0`/`E1_T1` học một vocabulary và một bộ IDF trên tập tiêu đề hợp lệ, sau đó dùng chung ma trận đã lọc vector rỗng. Với E3, học TF-IDF của T và R trên cùng danh sách DOI ứng viên của đối chứng. Lấy giao các DOI có vector khác 0 sau khi biến đổi, lọc hàng trong cả hai ma trận và giữ IDF đã fit. Sau đó huấn luyện SVD của từng biểu diễn trên ma trận đã lọc. Ghi rõ `N_fit`, `N_index` và danh sách DOI của từng thực nghiệm. Trong mỗi biểu diễn, baseline và LSA dùng chung ma trận.

Báo cáo số DOI ban đầu, số có title, số loại do parser, số loại do vector rỗng ở T/R và số DOI trong tập giao; so sánh độ dài token, phần trăm từ chuyên ngành, tỷ lệ văn bản trùng/đồng nhất và ảnh hưởng của tên tác giả/nơi xuất bản. Không coi tên tác giả trùng là bằng chứng đủ về liên quan ngữ nghĩa.

## 5.4. Tiền xử lý văn bản và kiểm chứng

| Bước | Quy tắc dự kiến | Bằng chứng bắt buộc |
|---|---|---|
| 1 | Lấy các trường văn bản từ parser đã qua kiểm định | `extraction_method`, tỉ lệ lỗi và gold evaluation |
| 2 | Chuẩn Unicode (nêu NFC/NFKC), khoảng trắng và chữ thường | 10 ví dụ trước/sau, bao gồm ký hiệu khoa học |
| 3 | Tokenizer Unicode; xử lý dấu nối, từ ghép, dấu câu | Version tokenizer và ví dụ `svd`, `C++`, `R`, `AI` |
| 4 | Xử lý URL, DOI, năm, số trang và entity trong từng cấu hình | Không để DOI/URL trở thành tín hiệu chính ngoài ý muốn |
| 5 | Stopwords (bật/tắt trên pilot); tùy chọn lemmatization | Danh sách stopwords, lý do và độ phủ truy vấn |
| 6 | `min_df`, `max_df`, n-gram và giới hạn vocabulary | Số đặc trưng, vector 0, tỷ lệ từ bị loại |
| 7 | Áp dụng giống nhau cho truy vấn và corpus | Dùng `vectorizer.transform`, không `fit` lại truy vấn |

Điểm xuất phát có thể là biểu thức tokenizer Unicode `(?u)\b\w\w+\b`, **nhưng đây chỉ là cấu hình thử nghiệm**, vì nó loại nhiều token một ký tự hoặc ký hiệu như `R`, `C`, `C++`. Không tuyên bố hỗ trợ từ ghép/ký hiệu khoa học cho đến khi có ví dụ kiểm định. GIANT được định dạng citation bằng locale tiếng Anh không bảo đảm tiêu đề chỉ có tiếng Anh; thống kê ngôn ngữ ở mức có thể và báo cáo giới hạn đối với truy vấn tiếng Anh.

**Kiểm soát thay đổi:** Chốt cấu hình TF-IDF/vocabulary trên pilot/development; nếu chỉnh tokenizer sau khi xem test, phải xem đó là thực nghiệm mới và không dùng chung kết quả test cũ để tuyên bố thắng mô hình.

## 5.5. Xây dựng TF-IDF và ví dụ tính tay có thể đối chiếu

### 5.5.1. Cấu hình khởi tạo (chưa phải tối ưu)

- `ngram_range=(1,1)`; thử `(1,2)` trên development nếu nguồn lực và độ phủ truy vấn cho phép.
- `min_df=2`, `max_df=0.95` để bắt đầu; pilot so sánh `min_df ∈ {1,2,5}` theo kích thước từ vựng, số tài liệu vector 0 và khả năng biểu diễn truy vấn.
- `sublinear_tf=True`, `smooth_idf=True`, `norm='l2'` để nhất quán §4.2.
- `max_features=30000` chỉ là trần thử nghiệm; đổi trần phải làm trên pilot/development, ghi chính xác cấu hình cuối.
- `N_fit` được ghi **trước** lọc vector rỗng; `N_index` ghi **sau** lọc. Trong một cấu hình, baseline và LSA dùng cùng `vocabulary_`, `idf_` và ma trận $X$.
- Lưu `tfidf_config.json`, phiên bản tokenizer, `vocabulary`, `idf`, shape, số phần tử khác 0 (`nnz`), số vector rỗng và ánh xạ DOI sau lọc.

**Khảo sát đã tái kiểm trên 39.765 tiêu đề cục bộ.** Dùng unigram, `max_df=0.95`, tách token Unicode tối thiểu hai ký tự, chưa lọc stopwords và chưa áp trần `max_features`. `min_df=1` giữ 60.825 đặc trưng, `min_df=2` giữ 21.564 đặc trưng và có 742 vector rỗng (1,87%), `min_df=5` giữ 9.087 đặc trưng và có 1.286 vector rỗng (3,23%). Đo lại các chỉ số này trên pilot của phần được giao khi chọn cấu hình chính.

### 5.5.2. Ví dụ tính tay

Ví dụ dùng văn bản tự tạo, unigram, `min_df=1`, `max_df=1.0`, `max_features=None`, `sublinear_tf=True`, `smooth_idf=True`, `stop_words=None` và `norm='l2'`. Đối chiếu các hàng theo thứ tự từ vựng được ghi dưới đây.

| ID | Chuỗi sau tiền xử lý |
|---|---|
| $d_1$ | `svd matrix retrieval` |
| $d_2$ | `lsa svd retrieval` |
| $d_3$ | `tfidf retrieval matrix` |

Với $N_{\mathrm{fit}}=3$, mọi token đều xuất hiện đúng một lần trong tài liệu chứa nó, nên $\operatorname{tf}=1$. Thống kê $df$ và IDF theo §4.2:

| Term | $df$ | $\operatorname{idf}$ (làm tròn 4 chữ số) |
|---|---:|---:|
| `svd` | 2 | 1,2877 |
| `matrix` | 2 | 1,2877 |
| `retrieval` | 3 | 1,0000 |
| `lsa` | 1 | 1,6931 |
| `tfidf` | 1 | 1,6931 |

Theo thứ tự hàng `[svd, matrix, retrieval, lsa, tfidf]`, **ma trận TF-IDF chưa chuẩn hóa L2** là:

$$
A_{\mathrm{toy}}=\begin{bmatrix}
1.2877 & 1.2877 & 0\\
1.2877 & 0 & 1.2877\\
1 & 1 & 1\\
0 & 1.6931 & 0\\
0 & 0 & 1.6931
\end{bmatrix}\in\mathbb{R}^{5\times3}.
$$

Chuẩn Euclid của cột $d_1$ là $\sqrt{1.2877^2+1.2877^2+1^2}\approx2.0776$, nên cột sau L2 có các trọng số tương ứng xấp xỉ `[0.6198, 0.6198, 0.4813, 0, 0]^T`. Sử dụng toàn bộ giá trị chưa làm tròn khi lập trình.

**Ví dụ SVD chính xác.** Gọi $\widehat A$ là ma trận $5\times3$ sau chuẩn hóa L2 cả ba cột. Tính trị riêng của $\widehat A^{T}\widehat A$ từ các trọng số TF-IDF chưa làm tròn. Căn bậc hai của các trị riêng theo thứ tự giảm dần cho $\sigma_1\approx1{,}3659$, $\sigma_2\approx0{,}9050$, $\sigma_3\approx0{,}5616$. Với $V_k$ chứa các vector riêng tương ứng, $\widehat A_k=\widehat A V_kV_k^{T}$. Theo thứ tự hàng của bảng TF-IDF, xấp xỉ hạng 2 là:

$$
\widehat A_2\approx
\begin{bmatrix}
0.4661 & 0.6445 & 0.0967\\
0.4661 & 0.0967 & 0.6445\\
0.5113 & 0.4066 & 0.4066\\
0.2529 & 0.5613 & -0.1591\\
0.2529 & -0.1591 & 0.5613
\end{bmatrix}.
$$

| Hạng $k$ | Năng lượng giữ lại $R_k$ | Sai số tương đối $\lVert\widehat A-\widehat A_k\rVert_F/\lVert\widehat A\rVert_F$ |
|---:|---:|---:|
| 1 | 0,6219 | 0,6149 |
| 2 | 0,8949 | 0,3242 |

Vì ba cột có chuẩn L2 bằng 1, $\lVert\widehat A\rVert_F^2=3$. Do đó $E_1=\sqrt{(\sigma_2^2+\sigma_3^2)/3}$, còn $E_2=\sigma_3/\sqrt{3}$. Dấu âm trong xấp xỉ hạng 2 xuất hiện do phép chiếu SVD. Với corpus thực nghiệm, lưu ma trận thưa và đo sai số theo §5.6.

**Kiểm tra bắt buộc:** đối chiếu ít nhất 5 ô TF-IDF tính tay, chuẩn L2, thứ tự từ vựng, `NaN/inf`, mapping hàng–DOI và việc `transform(query)` không fit lại IDF.

## 5.6. Áp dụng Truncated SVD

- **Đầu vào:** $A\in\mathbb{R}^{m\times n}$ (từ × DOI) hoặc $X=A^T\in\mathbb{R}^{n\times m}$ khi gọi thư viện; giữ quy ước không đổi trong cả báo cáo.
- **Thuật toán:** lựa chọn `TruncatedSVD` phù hợp ma trận thưa; ghi `algorithm`, `random_state`, `n_iter`, `n_oversamples`, số thành phần, `dtype`, phiên bản scikit-learn và thời gian. So sánh ARPACK/randomized trên toy hoặc pilot nếu cần, không bắt buộc chạy mọi solver ở quy mô lớn.
- **Lưới $k$ trên development:** $\{25,50,100,200\}$ sau khi xác minh $k<\min(m,n)$; nếu dữ liệu quá nhỏ dùng các mức nhỏ hơn được chốt trước. Không chọn $k$ trên test.
- **Đầu ra:** $U_k,\Sigma_k,V_k^T$ hoặc các biểu diễn tương đương trong scikit-learn, kích thước embedding, thời gian huấn luyện, các giá trị kỳ dị và tỷ lệ năng lượng chiếu.
- **Sai số:** đo $R_k^{\mathrm{proj}}=\lVert XW\rVert_F^2/\lVert X\rVert_F^2$ và $E_k^{\mathrm{proj}}=\sqrt{\max(0,1-R_k^{\mathrm{proj}})}$ khi cơ sở $W=\mathrm{components\_}^T$ đủ trực chuẩn về số học. Không dùng tổng `explained_variance_ratio_` thay cho tỷ lệ năng lượng Frobenius của ma trận không được center [9].
- **Kiểm chứng tối ưu:** dùng SVD chính xác trên toy (hoặc một ma trận nhỏ có thể đối chiếu) để minh họa Eckart–Young–Mirsky; với randomized SVD quy mô lớn, chỉ tuyên bố **xấp xỉ** nghiệm cắt ngọn tối ưu.

**Lập luận cần bảo vệ:** Ma trận hạng thấp nắm cấu trúc đồng xuất hiện nổi bật nhưng cũng có thể loại mất từ khóa hiếm, khiến chất lượng tìm kiếm giảm dù sai số Frobenius giảm. Năng lượng ma trận và nDCG là **hai mục tiêu khác nhau**.

## 5.7. Truy vấn, xếp hạng và độ phủ từ vựng

1. Nhận truy vấn văn bản tự nhiên tiếng Anh; áp dụng **chính pipeline chuẩn hóa/tokenizer** đã khóa của corpus.
2. Chuyển truy vấn bằng `vectorizer.transform` đã fit trên corpus; **không fit lại vocabulary hoặc IDF** trên truy vấn.
3. `E1_T0`: cosine giữa vector TF-IDF truy vấn và tài liệu trong không gian gốc.
4. `E1_T1`: chiếu cả tài liệu và truy vấn bằng cùng `components_.T`, chuẩn hóa L2 các vector sau chiếu rồi tính cosine; xử lý trường hợp vector truy vấn hoặc tài liệu bằng 0.
5. Xếp theo cosine giảm dần, hòa điểm theo DOI chuẩn hóa tăng dần; trả Top-5/Top-10 gồm `normalized_doi`, title, điểm và lineage.
6. Khi vector TF-IDF truy vấn bằng 0, cả baseline lẫn LSA không có tín hiệu từ vựng; báo truy vấn không tạo xếp hạng thay vì dựng kết quả giả. Khi TF-IDF truy vấn khác 0 nhưng chiếu LSA bằng 0, LSA cũng phải ghi lỗi này và không âm thầm thay bằng điểm 0 cho các DOI bất kỳ.

**Chỉ số thu cho mọi truy vấn theo nhóm L/P/S (§6.2.1).**

- `unigram_coverage(q)` là số lần xuất hiện của token đơn có trong vocabulary chia cho số lần xuất hiện token đơn sau tiền xử lý và lọc stopwords. `unique_unigram_coverage(q)` dùng số token đơn phân biệt. Ghi số và tên unigram ngoài vocabulary.
- `feature_coverage(q)` là tỷ lệ đặc trưng có trong vocabulary trên toàn bộ đặc trưng do `vectorizer.build_analyzer()(q)` sinh ra. Tính theo số lần xuất hiện, bao gồm các n-gram theo cấu hình. `unigram_oov_rate` và `feature_oov_rate` lần lượt bằng 1 trừ độ phủ tương ứng. Mẫu số bằng 0 được ghi là không xác định.
- `tfidf_query_zero` được lấy từ vector thực của `vectorizer.transform`. Tính `lsa_query_zero` bằng chuẩn vector chiếu đối với các truy vấn có TF-IDF khác 0, và ghi không áp dụng khi đầu vào TF-IDF bằng 0. Chốt dung sai chuẩn vector dùng cho phép chiếu trong cấu hình.
- `index_document_zero_after_svd`: số DOI có embedding bằng 0 sau chiếu, dù vector TF-IDF gốc khác 0.

Thu các chỉ số trên **toàn bộ tập truy vấn đã khóa** trước khi xác định truy vấn nào được tính điểm. Khi dùng unigram và bigram, truy vấn mất toàn bộ unigram vẫn có thể tạo vector TF-IDF nhờ bigram trong vocabulary. Dùng trạng thái vector thực để báo khả năng xếp hạng và quy tắc pool ở §6.2.2 để xác định khả năng chấm điểm. [TfidfVectorizer và build_analyzer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)

## 5.8. Thực nghiệm chính, đối chứng và định danh mô hình

**E1 là thực nghiệm chính kiểm tra H1.** Khóa corpus Title-only (`corpus_id=E1_T_<hash>`) và ma trận TF-IDF chung. `E1_T0` là baseline TF-IDF + cosine; `E1_T1` là TF-IDF + Truncated SVD/LSA + cosine. Chỉ thay đổi phép giảm chiều và chiếu; cùng corpus, vocabulary, IDF, query set và bộ qrels của E1.

**E3 là đối chứng tùy nguồn lực trên giao DOI giữa T và R, có corpus, TF-IDF và pool riêng.**

| `run_id` | Corpus/biểu diễn | Mô hình | Vai trò |
|---|---|---|---|
| `E1_T0` | Title-only chính | TF-IDF + cosine | Baseline chính |
| `E1_T1` | Title-only chính | TF-IDF + LSA + cosine | LSA chính |
| `E3_T0` | Giao DOI, Title-only | TF-IDF + cosine | Baseline đối chứng biểu diễn |
| `E3_T1` | Giao DOI, Title-only | TF-IDF + LSA + cosine | LSA trên title trong đối chứng |
| `E3_R0` | Giao DOI, Full-reference cleaned | TF-IDF + cosine | Baseline metadata mở rộng |
| `E3_R1` | Giao DOI, Full-reference cleaned | TF-IDF + LSA + cosine | LSA metadata mở rộng |

**Định danh phải truy ngược:** mỗi `run_id` gắn `experiment_id`, `corpus_id`, `corpus_doi_sha256` (hash danh sách DOI được sắp xếp), `tfidf_config_sha256`, `svd_config_sha256` nếu có, `query_set_id`, `pool_id`, `qrels_version`, `code_commit` (nếu có) và `run_utc`. Dùng mã chạy có hậu tố seed/k khi cùng một cấu hình chạy nhiều lần, ví dụ `E1_T1_k100_seed42`.

**Giới hạn so sánh:** không dùng điểm nDCG tuyệt đối của E1 và E3 để so sánh trực tiếp nếu IDCG được tính từ pool khác nhau hoặc corpus DOI khác nhau. Trong E3, hai biểu diễn dùng **cùng giao DOI**, qrels và pool đánh giá của E3. Lựa chọn mặc định là một mức $k$ chung cho hai cấu hình LSA, chọn trên development theo tiêu chí đã đăng ký. Nếu chọn hai $k$ riêng, ghi thành hai quy trình được tinh chỉnh chứ không xem đó là so sánh chỉ thay biểu diễn.

**Những thí nghiệm được đăng ký:**

- **E1:** `E1_T1` so với `E1_T0` trên Title-only, đo chênh lệch pooled nDCG@10 ghép cặp.
- **E2:** chọn $k\in\{25,50,100,200\}$ trên development của `E1_T1`; chỉ dùng một $k$ đã khóa trên test chính.
- **E3 (khuyến nghị):** đối chứng 2 × 2 trong cùng corpus giao, pool riêng có ứng viên từ tất cả mô hình E3.
- **E4 (mở rộng):** cùng DOI có hai kiểu style; gộp kết quả theo DOI trước Top-K để không đếm trùng tài liệu.
- **BM25 (mở rộng):** baseline hoặc nguồn bổ sung ứng viên cho kiểm tra độ nhạy pooling, không thay baseline bắt buộc E1.

Ưu tiên hoàn thành E1/E2 đúng trước khi triển khai E3/E4. Việc bổ sung mô hình sau khi nhìn test chỉ được ghi là *exploratory*.

# 6. THIẾT KẾ THỰC NGHIỆM VÀ ĐÁNH GIÁ

## 6.1. Quy mô thực nghiệm, khả năng thực thi và ngân sách

1. **Phân vùng.** Xác nhận danh sách tệp và phạm vi bản ghi theo phân công. Lập manifest thực nghiệm và giữ số liệu khảo sát 14 CSV ở §5.2.2 để tham chiếu quy mô.
2. **Pilot:** mục tiêu tối đa 5.000 DOI được chọn theo DOI/seed và lưu danh sách; số DOI nhỏ hơn mục tiêu thì dùng toàn bộ, nhưng không xem kết quả pilot có sử dụng test để chọn tham số là test độc lập.
3. **Parser gold:** 300 lượt gán nhãn bản ghi (150 chỉnh, 150 holdout), hai người đọc độc lập => tối đa 600 lượt gán nhãn ban đầu; thêm nếu phải tạo holdout mới sau sửa.
4. **E1/E2:** 10 truy vấn development + 30 truy vấn test. Với 4 giá trị $k$ và 1 baseline ở development, cộng hai mô hình trên test, tối đa `(10×5×10 + 30×2×10) × 2 = 2.200` **lượt gán nhãn theo người** trước khi gộp DOI trùng và phân xử. Tổng trần kế hoạch E1/E2 + parser gold = **2.800 lượt**; đây là ngân sách lý thuyết, không phải số người đã chấm.
5. **Phân tích pooling mở rộng:** nếu chọn trước 9 truy vấn test (3 L/3 P/3 S) để đánh giá pool Top-20 của hai mô hình thay vì Top-10, tối đa có thêm `9×(2×20−2×10)×2=360` lượt gán nhãn, trước loại DOI trùng. Nguồn BM25 độc lập làm tăng thêm ngân sách và cần ước lượng riêng.
6. **E3 tùy nguồn lực:** bốn cấu hình + k dev cần ngân sách gán nhãn riêng. Có thể tái sử dụng nhãn cùng cặp `information_need_id–DOI` nếu quy tắc đánh giá và nguồn thông tin hiển thị không thay đổi.
7. **Hiệu năng:** đo trên CPU, RAM, ổ đĩa, OS, Python, solver, thư viện, dtype và seed cố định; chi phí đọc CSV/parser, fit TF-IDF, fit SVD và truy vấn online phải tách riêng.

Ưu tiên dựng TF-IDF dạng sparse và embedding LSA dạng dense `N_index × k`; không tái tạo ma trận đặc `n × m` trên corpus lớn. Bố trí đủ thời gian cho gán nhãn, xử lý `U` và kiểm tra file provenance trước khi kết luận.

## 6.2. Bộ câu truy vấn, relevance judgments (qrels) và kiểm soát thiên lệch

### 6.2.1. Thiết kế truy vấn **trước khi** xem kết quả retrieval

GIANT cung cấp nhãn trường thư mục [7]. Nhóm xây bộ qrels riêng cho **40 truy vấn**, gồm 10 development và 30 test.

**Ba nhóm truy vấn dự kiến:**

| Nhóm | Định nghĩa | Chỉ tiêu test (30 queries) | Lý do |
|---|---|---:|---|
| L – Lexical | Truy vấn trùng từ đáng kể với title | 10 | Đo baseline dựa từ khóa trực tiếp |
| P – Paraphrase | Cách diễn đạt khác title, đồng nghĩa/gần nghĩa, không chỉ đảo từ | 10 | Kiểm tra mục tiêu tiềm ẩn của LSA |
| S – Specialized | Thuật ngữ chuyên môn, từ ghép, truy vấn nhiều khái niệm | 10 | Kiểm tra tổn thất từ hiếm và tokenization |

Development dự kiến 4/L, 3/P, 3/S. Soạn câu diễn đạt lại từ nhu cầu thông tin và khảo sát corpus trước khi xem bảng xếp hạng. Gán một nhóm chính cho mỗi truy vấn theo tiêu chí đã chốt. Lưu `query_id`, `information_need_id`, `information_need`, `query_text`, `category`, `language`, `split`, `author`, `creation_method`, `frozen_at`.

**Không rò rỉ giữa tập:** các truy vấn diễn đạt khác nhau của cùng một nhu cầu thông tin/chủ đề gần như trùng phải thuộc **cùng split**. Định nghĩa nhu cầu và tiêu chí chấp nhận truy vấn trước khi nhìn thứ hạng; có thể khảo sát corpus để bảo đảm tồn tại chủ đề nhưng không lựa chọn câu truy vấn sau khi thấy LSA thắng/thua.

**Độ phủ từ khóa đã tái kiểm.** Đếm DOI có tiêu đề chứa đủ token của truy vấn trong 39.765 tiêu đề sơ bộ ở khối style `0`, với thứ tự từ tự do. Dùng kết quả để sàng lọc chủ đề trước khi gán nhãn thủ công.

| Truy vấn khảo sát | DOI có tiêu đề chứa đủ từ |
|---|---:|
| `magnetic resonance imaging` | 23 |
| `data mining` | 14 |
| `machine learning` | 13 |
| `finite element analysis` | 8 |
| `singular value decomposition` | 2 |
| `machine learning classification` | 1 |
| `natural language processing` | 1 |
| `graph clustering algorithms` | 0 |
| `neural networks medical imaging` | 0 |

### 6.2.2. Pooling, gán nhãn `U` và kiểm soát thiên lệch chọn truy vấn

- **Development E1/E2.** Với mỗi truy vấn, hợp Top-10 của `E1_T0` và `E1_T1` tại **tất cả** mức $k$ ứng viên. Gộp trùng theo DOI và dùng cùng pool để chấm mọi cấu hình ở development.
- **Test E1:** sau khi khóa $k$, union theo DOI từ Top-10 của `E1_T0` và `E1_T1`. Không được sửa thứ hạng của mô hình sau khi xem nhãn.
- **E3:** pool riêng trên corpus giao và kết quả E3; không dùng lại danh sách pool E1 như thể đã bao phủ bốn cấu hình E3.
- **Chấm mù:** ẩn hệ thống, điểm cosine và vị trí; xáo DOI, hiển thị cùng những trường bằng chứng đã định nghĩa trước. Hai người gán nhãn độc lập, ghi bất đồng, phân xử.

| Nhãn | Định nghĩa |
|---|---|
| `2` | Metadata đủ bằng chứng liên quan rõ tới nhu cầu thông tin |
| `1` | Có liên quan một phần, dựa trên bằng chứng cụ thể |
| `0` | Đủ bằng chứng bác bỏ liên quan |
| `U` | Không đủ bằng chứng phân loại 0/1/2 từ nguồn cho phép |

**Phân xử và xác định mẫu số.** Chốt các trường bằng chứng trước khi chấm và áp dụng chung cho mọi ứng viên. Nếu đã đăng ký nguồn ngoài, lưu nguồn và phiên bản. Phân xử `U` trong điều kiện ẩn nguồn. Sau khi khóa nhãn, gán đúng một trạng thái cho mỗi cặp truy vấn–pool.

| Trạng thái | Điều kiện | Cách tính điểm |
|---|---|---|
| `empty_pool` | Pool không có DOI | Giữ truy vấn trong danh sách đã chốt và báo số trường hợp pool rỗng. Bỏ khỏi mẫu số của pool trong mọi phân tích điểm. |
| `missing_label` | Pool có DOI nhưng còn thiếu nhãn cuối hoặc nhãn không hợp lệ | Hoàn tất gán nhãn trước khi khóa qrels. Nếu chưa xử lý được, bỏ khỏi mẫu số của pool và ghi lỗi. |
| `unresolved_u` | Pool có DOI, đủ trường nhãn cuối và còn ít nhất một `U` sau phân xử | Dùng truy vấn trong ba kịch bản độ nhạy. |
| `complete_case` | Pool có DOI và toàn bộ ứng viên có nhãn 0/1/2 | Dùng truy vấn trong phân tích chính và các kịch bản độ nhạy. |

Nếu một mô hình trả danh sách rỗng nhưng pool chung có ứng viên và truy vấn đủ điều kiện, mô hình đó nhận điểm 0 cho các chỉ số truy xuất trên truy vấn này. Nếu pool đủ nhãn và IDCG bằng 0 thì quy ước nDCG bằng 0 cho mọi mô hình và đếm riêng. Một truy vấn có thể đủ điều kiện ở Pool C nhờ có ứng viên bổ sung, còn trạng thái của truy vấn đó ở Pool A được giữ theo pool đã khóa.

**So sánh chính.** Tính pooled nDCG@10 complete-case trên cùng tập truy vấn của cả hai mô hình E1. Dùng quy tắc cùng tập truy vấn cho mọi giá trị $k$ ở development và các cấu hình E3. Báo số truy vấn đã chốt, số complete-case, số có `U`, số pool rỗng và số thiếu nhãn theo nhóm L/P/S.

**Độ nhạy với `U`.** Khi còn `U`, chạy ba kịch bản `U→0`, `U→1`, `U→2` trên cùng tập gồm các truy vấn `complete_case` và `unresolved_u` của pool. Báo số truy vấn thực sự được tính trên tổng số đã chốt, có thể ít hơn 30 ở test. Tái tính DCG và IDCG bằng nhãn giả định của từng kịch bản. Dùng cùng một giá trị giả định cho cùng cặp truy vấn–DOI trong mọi mô hình và trong mọi pool đang so sánh. Các kịch bản biểu thị ba giả định đồng nhất để kiểm tra độ nhạy. Kết luận H1 theo §6.4.

**IDCG chung.** Tính IDCG từ toàn bộ DOI trong pool đã khóa, gồm cả ứng viên nằm ngoài Top-10 của từng mô hình. Mỗi truy vấn dùng cùng IDCG cho các cấu hình trong cùng pool và kịch bản.

### 6.2.3. Lược đồ dữ liệu qrels, pool và định danh thí nghiệm

Các tệp bắt buộc, được đánh phiên bản và hash theo §5.8:

| Tệp | Trường tối thiểu |
|---|---|
| `queries.csv` | `query_id,information_need_id,information_need,query_text,category,split,query_set_id,frozen_at` |
| `runs.csv` | `experiment_id,run_id,corpus_id,corpus_doi_sha256,tfidf_config_sha256,svd_config_sha256,query_set_id,code_commit,run_utc` |
| `pool.csv` | `pool_id,experiment_id,corpus_id,split,query_id,normalized_doi,source_run_id,source_rank` |
| `qrels.csv` | `pool_id,qrels_version,query_id,normalized_doi,rel_rater1,rel_rater2,rel_final,adjudication_reason,evidence_source` |
| `evaluation_eligibility.csv` | `experiment_id,pool_id,query_id,status,pool_size,u_count,missing_label_count,category` |
| `query_diagnostics.csv` | `run_id,query_id,unigram_count,unigram_oov_count,unigram_coverage,unique_unigram_coverage,feature_count,feature_oov_count,feature_coverage,tfidf_query_zero,lsa_query_zero` |

`pool.csv` có thể chứa nhiều hàng nguồn cho cùng DOI; tạo union DOI duy nhất trước khi chuyển sang màn hình chấm. Trong `qrels.csv`, mỗi `pool_id–query_id–DOI` có **một nhãn cuối**. Nếu E1 và E3 dùng chung nhãn cho một DOI/query, ghi rõ chính sách dùng lại và metadata đã hiển thị, không tự động đồng nhất các qrels khi chứng cứ chấm khác nhau.

**Kiểm tra liên kết:** mọi `run_id` thuộc một `corpus_id`; mọi DOI trong Top-K thuộc corpus có hash đã khóa; mọi query thuộc `query_set_id`; mọi kết quả chấm có `qrels_version`. Đối chiếu độ phủ Top-10, số nhãn `U`, số truy vấn complete-case và số truy vấn có IDCG=0. Lưu `audit_log.jsonl` cho thay đổi có lý do; không ghi đè âm thầm sau khi đọc test.

### 6.2.4. Kiểm tra độ nhạy của pooling (đăng ký trước, không tinh chỉnh mô hình)

**Mục đích:** kiểm tra mức pooled nDCG@10 phụ thuộc vào độ sâu và nguồn ứng viên, vì union Top-10 của hai mô hình có thể bỏ sót các tài liệu liên quan mà cả hai cùng chưa xếp cao.

- Chọn **9 truy vấn test** trước khi chạy mô hình, bằng seed cố định và phân tầng **3 L, 3 P, 3 S**. Đây là **mẫu kiểm tra độ nhạy**, không phải tập để chọn lại $k$.
- **Pool A (chính):** union Top-10 từ `E1_T0` và `E1_T1` đã khóa.
- **Pool B (mở rộng):** union Top-20 từ cùng hai mô hình, giữ nguyên thứ hạng Top-10; chấm thêm DOI mới ẩn nguồn và dùng cùng nhãn cũ cho DOI đã chấm.
- **Pool C (tùy nguồn lực).** Hợp Pool B với Top-20 từ một nguồn tạo ứng viên độc lập, chẳng hạn BM25 trên cùng corpus. Dùng BM25 để mở rộng phạm vi gán nhãn ở test.
- Chấm toàn bộ ứng viên bổ sung trong B/C, kể cả các DOI ngoài Top-10 của T0/T1. Dùng toàn bộ DOI có nhãn của pool tương ứng để tính IDCG. Với `U`, áp dụng cả ba kịch bản cho toàn bộ pool theo §6.2.2. Giữ Top-10 của mỗi mô hình cố định.
- Dùng 9 truy vấn đã chọn làm danh sách ban đầu. So sánh A/B hoặc A/B/C trên **giao các truy vấn đủ điều kiện** ở mọi pool tham gia, với một giao cho complete-case và một giao cho phân tích độ nhạy. Báo từng mẫu số thực tế trên 9, số DOI liên quan mới, chênh lệch T1−T0 và mức đổi dấu. Khi giao rỗng, ghi chưa thể so sánh.
- Ghi riêng số truy vấn được bổ sung ứng viên ở C khi A rỗng. So sánh pool trên giao đã định ở bước trên. Kết quả E1 chính tiếp tục dùng toàn bộ danh sách test đã khóa cùng quy tắc chấm của Pool A.

Phần này là đối chứng đánh giá, không phải điều kiện bắt buộc của bài 50 điểm; nếu không đủ ngân sách phải ghi "chưa chạy" thay vì suy diễn rằng pool chính đã bao phủ mọi tài liệu liên quan.

## 6.3. Chỉ số đánh giá, độ phủ truy vấn và chi phí

### Chất lượng truy xuất

**Chỉ số chính trên những truy vấn có nhãn đầy đủ: pooled nDCG@10** với `rel∈{0,1,2}`:

$$
\mathrm{DCG@10}=\sum_{i=1}^{10}\frac{2^{rel_i}-1}{\log_2(i+1)},\qquad
\mathrm{nDCG@10}=\frac{\mathrm{DCG@10}}{\mathrm{IDCG@10}}.
$$

`IDCG@10` lấy từ toàn bộ DOI của pool trong cùng kịch bản. Nếu pool đủ điều kiện và IDCG bằng 0, quy ước nDCG bằng 0 cho mọi mô hình và báo riêng. Vị trí trống có độ lợi 0. Trạng thái pool rỗng, nhãn thiếu và `U` được xử lý theo §6.2.2.

- **P@5:** số DOI có nhãn 1/2 trong Top-5 chia 5; thiếu vị trí được tính 0.
- **MRR@10:** nghịch đảo thứ hạng của DOI đầu tiên có nhãn 1/2; nếu không có thì 0.
- **L/P/S:** báo số truy vấn đã chốt, complete-case và mất nhãn theo từng nhóm, cùng mean/median Δ T1−T0; nếu nhóm còn quá ít truy vấn, chỉ mô tả không suy rộng.
- **Bất định.** Báo số thắng/hòa/thua và khoảng tin cậy percentile bootstrap ghép cặp 95% trên tập complete-case của E1. Dùng 10.000 mẫu lại với seed đã khóa. Lấy lại mẫu theo truy vấn khi mỗi nhu cầu chỉ có một truy vấn. Khi một nhu cầu sinh nhiều truy vấn, lấy lại mẫu theo `information_need_id` và giữ các truy vấn thành viên cùng nhau. Nếu chỉ có một cụm, ghi kết quả mô tả và tình trạng khoảng tin cậy.
- **Độ nhạy với `U`.** Khi còn `U`, chạy ba kịch bản trên tập truy vấn thực sự chấm được sau gán giả định, dùng chung tập cho cả hai mô hình và báo mẫu số.
- **Độ nhạy theo pool.** Nếu đăng ký, so Pool A/B/C trên giao truy vấn tương ứng và giữ nguyên thứ hạng mô hình.

### Độ phủ truy vấn và tình trạng vector

| Chỉ số | Đơn vị & quy tắc | Đối tượng so sánh |
|---|---|---|
| `unigram_coverage`, `unique_unigram_coverage` | Tỷ lệ unigram có trong vocabulary theo số lần xuất hiện và theo loại phân biệt | L/P/S và toàn bộ tập truy vấn |
| `feature_coverage` | Tỷ lệ đặc trưng analyzer tạo ra có trong vocabulary, bao gồm n-gram theo cấu hình | L/P/S và toàn bộ tập truy vấn |
| `unigram_oov_rate`, `feature_oov_rate` | 1 trừ độ phủ tương ứng khi mẫu số dương | L/P/S |
| `zero_vector_query_rate` | Tỷ lệ truy vấn TF-IDF bằng 0 | Cả baseline và đầu vào LSA |
| `latent_zero_vector_rate` | Tỷ lệ vector chiếu LSA bằng 0 trên các truy vấn có TF-IDF khác 0 | Riêng LSA, ghi mẫu số |
| `projected_doc_zero_count` | DOI có TF-IDF khác 0 nhưng embedding LSA bằng 0 | Riêng LSA |

Ghi số truy vấn có mẫu số độ phủ bằng 0 và số truy vấn có vector TF-IDF bằng 0. Báo độ phủ và tỷ lệ vector bằng 0 cùng từng mẫu số. Dùng các chỉ số này để mô tả trường hợp truy vấn mất tín hiệu trước hoặc sau phép chiếu.

### Hiệu năng, cấu trúc ma trận và bộ nhớ

**Phải đo cả sparse TF-IDF và dense LSA:** số chiều giảm **không** chứng minh bộ nhớ giảm. Với ma trận CSR có `nnz` phần tử khác 0:

$$
M_{\mathrm{CSR}}\approx nnz\,(b_{\mathrm{value}}+b_{\mathrm{index}})+(n+1)b_{\mathrm{indptr}},
\qquad M_{\mathrm{LSA-doc}}=n\,k\,b_{\mathrm{dense}}.
$$

Trong đó $n=N_{\mathrm{index}}$. Chi phí LSA còn có ma trận cơ sở thành phần $W\in\mathbb R^{m\times k}$, với $M_W\approx m\,k\,b_{\mathrm{dense}}$, vector giá trị kỳ dị và overhead khác. Cả CSR và dense phụ thuộc dtype/index dtype, không được so chỉ bằng số chiều.

**Ví dụ minh họa, không phải kết quả GIANT đã đo:** giả sử $n=39.000$, trung bình 10 nonzero/tài liệu, CSR dùng giá trị `float64` (8 byte), chỉ số/`indptr` 32-bit (4 byte), thì dung lượng lõi CSR xấp xỉ $390.000\times12+39.001\times4\approx4,84$ MB. Dense embedding LSA tại $k=200$ `float32` dùng $39.000\times200\times4=31,2$ MB, **chưa kể** $W$, vocabulary và overhead. Số liệu chỉ dùng giải thích vì sao LSA không mặc nhiên tiết kiệm RAM.

Báo cáo thực tế:

1. `X.data.nbytes+X.indices.nbytes+X.indptr.nbytes` cho CSR; file kích thước ma trận sparse lưu xuống đĩa và overhead khác nếu có.
2. `embeddings.nbytes`, `components_.nbytes`, `singular_values_.nbytes`, dtype và file mô hình LSA; bộ nhớ cực đại trong lúc fit/transform/query.
3. `N_fit,N_index,m,nnz`, mật độ, $R_k^{\mathrm{proj}}$, $E_k^{\mathrm{proj}}$; không gọi tổng `explained_variance_ratio_` là tỷ lệ năng lượng Frobenius trên ma trận chưa center.
4. **Offline:** CSV decode/parser, fit vectorizer, xây sparse TF-IDF, fit SVD và lưu index.
5. **Online end-to-end:** nhận/query preprocess → TF-IDF transform → (LSA transform nếu có) → xếp hạng Top-K, đo p50/p95 trên cùng tập query, warm-up và lặp lại đủ số lần. Nếu báo thời gian riêng phép cosine, định nghĩa khác với end-to-end.

Nếu kết luận mô hình nào hiệu quả hơn, xác định **mục tiêu đo**: độ trễ truy vấn, RAM đỉnh, kích thước lưu trữ, hay thời gian lập chỉ mục; không dùng một nhãn "nhanh hơn" chung cho tất cả.

## 6.4. Chọn tham số, khóa test và điều kiện kết luận

1. **Chốt dữ liệu và parser:** chỉ sau khi có phân vùng được giao, manifest đối soát và parser gold (§5.2). Chọn tokenizer/TF-IDF trên pilot hoặc development, không trên test.
2. **Đăng ký tập truy vấn:** khóa 10 development + 30 test, nhóm L/P/S, và nhóm `information_need_id` trước khi xem đầu ra. Chọn 9 test queries cho kiểm tra độ nhạy pooling bằng seed đã lưu nếu chạy §6.2.4.
3. **Development.** Chạy `E1_T0` và `E1_T1` ở các mức $k\in\{25,50,100,200\}$ hợp lệ. Chốt pool chung rồi gán nhãn. Chỉ dùng các truy vấn complete-case của pool hợp để tính cùng IDCG và chọn $k$ theo nDCG@10 trung bình cao nhất. Nếu hòa, chọn $k$ nhỏ hơn. Tính lại sau khi bỏ lần lượt từng truy vấn khi có ít nhất hai truy vấn hợp lệ. Nếu tập complete-case rỗng sau khi rà nhãn development, ghi chưa chọn được $k$ theo giao thức.
4. **Khóa cấu hình.** Lưu `experiment_config.lock.json` gồm phạm vi, `corpus_id`, hash danh sách DOI, cấu hình TF-IDF/SVD, `query_set_id`, phiên bản giao thức pool và `U`, seed và số lượt bootstrap, $k$, dung sai vector, phiên bản mã, ngưỡng số truy vấn và ngưỡng dao động. Khi E3 được đăng ký, khóa thiết lập và tên run riêng.
5. **Test.** Chạy `E1_T0/E1_T1`, lập Pool A, gán nhãn mù và phân xử. Ghi trạng thái của cả 30 truy vấn. Tính chỉ số complete-case trên mẫu chung và chạy `U→0/1/2` khi còn nhãn `U`, với mẫu số theo §6.2.2. Khi đăng ký B/C, báo giao truy vấn đủ điều kiện của các pool trong 9 truy vấn đã chọn trước.
6. **Điều kiện hỗ trợ H1 trong Pool A.** Yêu cầu ít nhất **24/30 truy vấn complete-case** và cận dưới của khoảng tin cậy bootstrap 95% của chênh lệch T1−T0 lớn hơn 0. Nếu còn `U`, yêu cầu cả ba chênh lệch theo kịch bản đều dương và khoảng cách giữa chênh lệch lớn nhất và nhỏ nhất **không vượt 0,02 nDCG**. Đây là ngưỡng phân tích nội bộ của v6. Khi thiếu điều kiện, báo kết quả có điều kiện hoặc chưa đủ bằng chứng cho H1. Nếu đã chạy B/C và chênh lệch đổi dấu hoặc dao động quá 0,02 giữa các độ sâu trên tập chung trong cùng kịch bản, nêu rõ kết luận phụ thuộc phạm vi Pool A.
7. **Báo cáo E3 (nếu có):** đánh giá trong giao DOI và pool E3, không trộn nDCG tuyệt đối giữa E1 và E3.

Mọi thay đổi sau khi thấy kết quả test phải được ghi vào `posthoc_changes.md` và chỉ được gọi là phân tích khám phá. Với 10 development queries, công bố bất định chọn k; không dùng test để chọn lại.

## 6.5. Bảng kết quả mẫu — KHÔNG điền số giả

**Bảng A0 – Nguồn số liệu**

| Tập dữ liệu | Trạng thái | Mục đích |
|---|---|---|
| 14 CSV cục bộ ở §5.2.2 | Tệp nguồn có sẵn, đã kiểm tra lại số đếm | Khảo sát schema, DOI, kiểu trích dẫn và quy mô |
| Phân vùng giảng viên giao | Chờ xác nhận phạm vi và lập manifest, checksum, log | Đầu vào chính thức của E1 và các đối chứng đã đăng ký |

**Bảng A – Kiểm kê trên phân vùng được giao**

| Biến/đầu ra | Giá trị thực nghiệm | Nguồn bằng chứng |
|---|---|---|
| Danh sách tệp, SHA-256 và số dòng CSV hợp lệ | Chưa đo | `manifest.csv` + log |
| DOI gốc, DOI hợp lệ và DOI duy nhất | Chưa đo | `doi_audit.csv` |
| DOI có title, DOI thiếu title, DOI bị xung đột | Chưa đo | `parser_audit.csv` |
| Exact Match, token F1 và tỷ lệ chấp nhận sai theo style `0` và style dự phòng | Chưa đo | `parser_gold.csv` + đánh giá holdout |
| DOI lập chỉ mục ở E1 và DOI của corpus giao E3 nếu chạy | Chưa đo | Danh sách DOI theo từng thực nghiệm |
| $N_{\mathrm{fit}},N_{\mathrm{index}},m,nnz$ theo thực nghiệm và biểu diễn | Chưa đo | metadata TF-IDF |
| Phân bố ngôn ngữ và độ dài title | Chưa đo | EDA + phương pháp nhận diện ngôn ngữ |

**Bảng B – Độ nhạy theo $k$ trên development của E1/E2**

| Corpus | Mô hình | $k$ | nDCG@10 dev | P@5 dev | $R_k^{\mathrm{proj}}$ | $E_k^{\mathrm{proj}}$ | Fit SVD (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| T | `E1_T0` TF-IDF | — | Chưa đo | Chưa đo | — | — | — |
| T | `E1_T1` LSA | 25 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| T | `E1_T1` LSA | 50 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| T | `E1_T1` LSA | 100 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| T | `E1_T1` LSA | 200 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |

**Bảng C1 – Kết quả test E1 trên corpus Title-only**

| Cấu hình | $k$ | nDCG@10 test ↑ | P@5 ↑ | MRR@10 ↑ | Time offline ↓ | Latency/query ↓ |
|---|---:|---:|---:|---:|---:|---:|
| `E1_T0` – Title TF-IDF | — | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| `E1_T1` – Title LSA | $k$ đã khóa | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |

**Bảng C2 – Đối chứng E3 trên corpus giao, điền nếu triển khai**

| Cấu hình chạy trên corpus giao | $k$ | nDCG@10 test ↑ | P@5 ↑ | MRR@10 ↑ |
|---|---:|---:|---:|---:|
| `E3_T0` – Title TF-IDF | — | Chưa đo | Chưa đo | Chưa đo |
| `E3_T1` – Title LSA | $k$ của E3 | Chưa đo | Chưa đo | Chưa đo |
| `E3_R0` – Full-ref TF-IDF | — | Chưa đo | Chưa đo | Chưa đo |
| `E3_R1` – Full-ref LSA | $k$ của E3 | Chưa đo | Chưa đo | Chưa đo |

Báo cáo số DOI, độ phủ pool, số truy vấn đủ điều kiện và quy tắc chọn $k$ cho mỗi bảng. Nếu E3 chạy với hai $k$ tối ưu riêng, ghi từng giá trị ở hàng tương ứng và trình bày là kết quả của hai cấu hình đã tinh chỉnh.

**Bảng C3 – Độ nhạy với nhãn U và pooling trên E1 (không điền số giả)**

| Phạm vi | Xử lý U | Truy vấn chấm được / đã chốt | Δ pooled nDCG@10 (`E1_T1−E1_T0`) | Trạng thái kết luận |
|---|---|---:|---:|---|
| Pool A chính | Complete-case | Chưa đo / 30 | Chưa đo | Chưa đánh giá |
| Pool A chính | Giả định U→0 | Chưa đo / 30 | Chưa đo | Chưa đánh giá |
| Pool A chính | Giả định U→1 | Chưa đo / 30 | Chưa đo | Chưa đánh giá |
| Pool A chính | Giả định U→2 | Chưa đo / 30 | Chưa đo | Chưa đánh giá |
| Pool A trên giao truy vấn của đối chứng độ sâu | Nhãn đủ hoặc ghi kịch bản U | Chưa đo / 9 | Chưa đo | Chưa đánh giá |
| Pool B trên cùng giao | Nhãn đủ hoặc ghi kịch bản U | Chưa đo / 9 | Chưa đo | Chưa đánh giá |
| Pool C trên cùng giao nếu chạy | Nhãn đủ hoặc ghi kịch bản U | Chưa đo / 9 | Chưa đo | Chưa đánh giá |

Khi báo cáo nhiều kịch bản cho A/B/C, ghi một hàng trên mỗi cặp pool–kịch bản. Đính kèm số truy vấn theo bốn trạng thái ở §6.2.2.

**Bảng C4 – Bộ nhớ/độ trễ (giá trị cần đo, không suy diễn từ số chiều)**

| `run_id` | CSR TF-IDF bytes | Embedding bytes | SVD components bytes | Peak RAM bytes | Online p50 ms | Online p95 ms |
|---|---:|---:|---:|---:|---:|---:|
| `E1_T0` | Chưa đo | — | — | Chưa đo | Chưa đo | Chưa đo |
| `E1_T1` | Cùng X | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |

**Bảng D – Phân tích chất lượng theo kiểu truy vấn (test)**

| Nhóm test | Số truy vấn hợp lệ | `E1_T0` nDCG | `E1_T1` nDCG | $\Delta$(T1–T0) | `E1_T1` thắng/hòa/thua |
|---|---:|---:|---:|---:|---|
| L – Lexical | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| P – Paraphrase | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| S – Specialized | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa đo |

**Bảng D2 – Độ phủ truy vấn theo nhóm trên tập đã chốt**

| Nhóm | Tổng truy vấn đã chốt | Độ phủ unigram | Độ phủ đặc trưng | TF-IDF bằng 0 | LSA bằng 0 trên truy vấn TF-IDF khác 0 |
|---|---:|---:|---:|---:|---:|
| L – Lexical | 10 (dự kiến) | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| P – Paraphrase | 10 (dự kiến) | Chưa đo | Chưa đo | Chưa đo | Chưa đo |
| S – Specialized | 10 (dự kiến) | Chưa đo | Chưa đo | Chưa đo | Chưa đo |

**Bảng E – Truy xuất ví dụ và nguyên nhân**

| Query ID | Information need | `E1_T0` Top-5 (DOI + nhãn) | `E1_T1` Top-5 (DOI + nhãn) | Giải thích khác biệt |
|---|---|---|---|---|
| Q01 | Chưa chốt | Chưa đo | Chưa đo | Chưa đánh giá |
| Q02 | Chưa chốt | Chưa đo | Chưa đo | Chưa đánh giá |

**Khi trình bày kết quả.** Nêu số truy vấn theo từng trạng thái, số IDCG bằng 0, mẫu số thực, chênh lệch ghép cặp và khoảng tin cậy. Báo ngưỡng H1 đã chốt và độ dao động giữa các kịch bản. Truy vết kết quả qua `corpus_id`, `pool_id` và `qrels_version` của từng thực nghiệm.

## 6.6. Các phép kiểm tra bắt buộc trước khi nộp bài

1. **Nguồn dữ liệu.** Có bằng chứng phân công, manifest, checksum và log của phân vùng chính thức. Thống kê khảo sát ghi rõ 14 CSV cục bộ.
2. **Parser.** Mẫu gold tách theo DOI. Báo `N_h/n_h`, EM, coverage, token F1 và false acceptance, kèm khoảng tin cậy phù hợp với thiết kế mẫu.
3. **TF-IDF:** ví dụ tính tay đúng cấu hình, IDF lấy `N_fit`, ma trận thực sau lọc dùng `N_index`, CSR, mapping hàng–DOI và bước biến đổi truy vấn.
4. **SVD/LSA:** chiều ma trận $A,U_k,\Sigma_k,V_k^T$ đúng; toy SVD chính xác, randomized SVD xấp xỉ; phép chiếu truy vấn dùng đúng cơ sở.
5. **Đánh giá:** khóa `query_set_id`, `run_id`, `corpus_id`, `pool_id`, `qrels_version`, $k$ và cấu hình trước test; không trộn các hệ thống trên corpus/pool khác nhau.
6. **Nhãn U.** Ghi một trong bốn trạng thái cho mỗi truy vấn trong 30 truy vấn đã chốt. Công bố mẫu số complete-case và mẫu số các kịch bản U→0/1/2. Đối chiếu quy tắc hỗ trợ H1 ở §6.4.
7. **Pooling.** Mọi mô hình cùng dùng IDCG của toàn bộ pool trong mỗi kịch bản. So B/C trên giao truy vấn đủ điều kiện đã định từ danh sách 9 truy vấn, giữ nguyên thứ hạng mô hình.
8. **Độ phủ truy vấn.** Đo riêng unigram, đặc trưng analyzer, vector TF-IDF bằng 0 và vector mất tín hiệu sau chiếu.
9. **Hiệu năng:** đo byte CSR, byte dense embedding, byte component SVD, RAM đỉnh và offline/online; không suy luận LSA tiết kiệm RAM chỉ vì k nhỏ.
10. **Kết luận:** có số liệu thật, nêu bất định, báo cả trường hợp LSA kém TF-IDF, không suy rộng quá phạm vi GIANT và judged pool.

---

# 7. RỦI RO, THỨ TỰ ƯU TIÊN VÀ BIỆN PHÁP KIỂM SOÁT

| Mã | Rủi ro | Mức ưu tiên | Hậu quả | Kiểm soát hoặc hành động bắt buộc |
|---|---|---|---|---|
| R01 | Chưa xác nhận phần GIANT được giao | **P0** | Sai dữ liệu đề bài | Chốt danh sách tệp/DOI do giảng viên phân; manifest riêng |
| R02 | Dùng số khảo sát cục bộ để mô tả phân vùng thực nghiệm | **P0** | Sai phạm vi số liệu | Lập manifest, checksum và log riêng cho phân vùng được giao |
| R03 | XML lỗi, trích sai hoặc lẫn `container-title` | **P0** | TF-IDF/SVD chạy trên văn bản sai | Mẫu chuẩn tách DOI, báo theo tầng và dùng khoảng tin cậy phù hợp với thiết kế lấy mẫu |
| R04 | Cách đọc CSV bỏ sót trường nhiều dòng | **P0** | Sai số đếm bản ghi | Dùng bộ đọc CSV và lấy mẫu theo bản ghi đã xác minh |
| R05 | IDF tính từ tập fit nhưng báo số tài liệu sau lọc | **P1** | Sai mô tả công thức và quy mô | Khai báo riêng $N_{\mathrm{fit}}$, $N_{\mathrm{index}}$, lưu cấu hình |
| R06 | Tiêu đề quá ngắn, LSA mất các từ hiếm | **P1** | Có thể kém TF-IDF | So sánh T/R và phân tích nhóm truy vấn chuyên ngành |
| R07 | Qrels sinh từ truy vấn lexical hoặc từ Top-K LSA | **P1** | Thiên lệch kết quả | Cố định query trước model, ba nhóm L/P/S, blind pooling |
| R08 | Nhãn `U` hoặc pool rỗng làm thay đổi tập truy vấn được chấm | **P1** | So sánh thiếu cặp hoặc thiên lệch chọn mẫu | Phân xử, dùng mẫu số chung, báo trạng thái của cả 30 truy vấn và áp dụng ngưỡng H1 đã chốt |
| R09 | Qrels pool bỏ sót tài liệu liên quan | **P1** | Độ nhạy nDCG theo nguồn/độ sâu pool | Pool A/B trên 9 test cố định, tùy chọn BM25 Pool C, không retune k; không suy ra recall toàn GIANT |
| R10 | Chọn $k$ và thay tiền xử lý theo test | **P0** | Rò rỉ đánh giá | Khóa cấu hình sau development, giám sát log thay đổi |
| R11 | Randomized SVD không hội tụ, hoặc hiểu sai năng lượng | **P1** | Sai kết luận toán học | Toy SVD chính xác, đo $R_k^{\mathrm{proj}}$, lưu solver và seed |
| R12 | Tệp trùng DOI hoặc style khác nhau làm phình corpus | **P1** | Top-K lặp và sai IDF | Lập chỉ mục một DOI; E4 chỉ chạy khi gộp DOI đúng |
| R13 | Thời gian gán nhãn vượt nguồn lực | **P1** | Thiếu qrels/holdout và không đủ kiểm chứng | Dự trù 2.800 lượt gốc và tối đa 360 lượt bổ sung cho Pool B; ưu tiên E1/E2 |
| R14 | Bài tham khảo bị gọi Q1/Q2 sai hệ | **P1** | Sai chuẩn khoa học | Dẫn SJR 2025 của tạp chí; không đồng nhất JCR và quartile lịch sử |
| R15 | Dùng `T0/T1` chung cho E1 và E3 | **P1** | Lẫn corpus, IDF, qrels và kết quả | `run_id`, `corpus_id`, hash và pool riêng cho mỗi cấu hình |
| R16 | Giả định LSA giảm chiều sẽ tiết kiệm RAM | **P2** | So sánh hiệu năng sai | Đo bytes CSR, embedding dense, components và RAM đỉnh theo dtype |
| R17 | Truy vấn OOV/zero-vector không được ghi nhận | **P2** | Đánh giá sai nguyên nhân truy vấn thất bại | Theo dõi token coverage/OOV và zero-query trước/sau SVD trên L/P/S |

**Nguyên tắc học thuật:** Nếu P0 chưa giải quyết, chưa được tuyên bố đã hoàn thành thực nghiệm chính. LSA không phải mô hình ngôn ngữ có khả năng suy luận như LLM; giả thuyết về lợi ích LSA phải được kiểm định, không viết trước kết luận thắng baseline.

---

# 8. KẾ HOẠCH TRIỂN KHAI

## 8.1. Tiến độ khuyến nghị (4 tuần, điều chỉnh theo lịch học)

| Giai đoạn | Công việc | Điều kiện chuyển giai đoạn / đầu ra |
|---|---|---|
| **Tuần 1 – Audit dữ liệu** | Xác nhận phân vùng, tạo manifest/checksum, kiểm tra CSV và DOI/style, lập kế hoạch lấy mẫu chuẩn | `assigned_files.csv`, manifest, audit validation, `N_h` và kế hoạch lấy mẫu |
| **Tuần 2 – Chất lượng corpus và TF-IDF** | Chia tập kiểm định theo DOI, tính khoảng tin cậy phù hợp, chọn DOI đại diện, tạo corpus Title-only và khóa truy vấn | `parser_eval.md`, corpus DOI/hash, ví dụ TF-IDF/SVD, query set và danh sách 9 truy vấn nếu chạy B/C |
| **Tuần 3 – LSA và development** | Xây `E1_T0/E1_T1`, đo OOV/zero query, gán nhãn development, chọn k và khóa run/config/corpus | `runs.csv`, `query_diagnostics.csv`, `experiment_config.lock.json`, qrels dev |
| **Tuần 4 – Test và báo cáo** | Chạy test, phân xử U, đánh giá complete-case + U→0/1/2, Pool B nếu đăng ký, đo CSR/dense/RAM/latency | Bảng Δ/CI có n truy vấn, robustness/pooling, hiệu năng và giới hạn; E3 riêng nếu chạy |

Nếu thời hạn thực tế chỉ còn 3 tuần, ưu tiên kiểm kê, kiểm định trích xuất, ví dụ TF-IDF/SVD và đánh giá T0/T1. Chốt khối lượng gán nhãn trước test và ghi số truy vấn thực tế khi báo cáo.

## 8.2. Phân công vai trò và trách nhiệm kiểm tra chéo

- **Data steward:** xác nhận phân vùng, manifest/checksum, CSV, chuẩn hóa DOI, lineage và bảng số liệu.
- **Parser & QA:** xây parser title/metadata, tổ chức gold và kiểm tra hiệu suất; **không tự đánh giá kết quả của mình mà thiếu kiểm tra chéo**.
- **Algorithm owner:** TF-IDF, SVD, truy vấn, kiểm chứng toy; bảo đảm cùng ma trận và quy tắc chuẩn hóa.
- **Evaluation lead:** soạn truy vấn, tổ chức blind labeling, adjudication, metrics, kiểm định và split integrity.
- **Report reviewer:** kiểm tra DOI, SJR, bài tham khảo và đối chiếu yêu cầu thầy; không sửa số liệu không có log.

Nếu nhóm ít người, có thể kiêm nhiệm nhưng người tạo parser không nên là **người chấm gold duy nhất** và người chạy mô hình không nên quyết định nhãn relevance dựa trên kết quả xếp hạng của mình.

---

# 9. KẾT QUẢ DỰ KIẾN VÀ SẢN PHẨM BÀN GIAO

## 9.1. Kết quả dự kiến — **chưa có kết quả thực nghiệm**

1. Tập DOI được lập chỉ mục từ **đúng phân vùng GIANT**, có manifest/checksum, mapping DOI–file–record–citation style và lý do loại bỏ.
2. Parser trích tiêu đề có báo cáo đánh giá trên gold độc lập; thống kê các loại lỗi và độ bao phủ.
3. Ma trận TF-IDF từ khóa × tài liệu có công thức nhất quán, ví dụ tính tay, kích thước, $N_{\mathrm{fit}}/N_{\mathrm{index}}$ và độ thưa được báo cáo.
4. Ma trận/biểu diễn SVD hạng $k$ và minh họa tối ưu xấp xỉ trên toy; phép chiếu và Top-K chạy đúng.
5. So sánh chính T0/T1 với qrels ẩn nguồn và phân tích theo ba nhóm L/P/S. Nếu triển khai E3, nộp thêm kết quả của bốn cấu hình trên corpus giao và pool riêng.
6. Bảng so sánh nDCG@10, P@5, MRR@10, thời gian/bộ nhớ và chênh lệch ghép cặp; kết luận theo kết quả đo, **không dự đoán trước LSA thắng**.

## 9.2. Sản phẩm cần nộp

- **Báo cáo học thuật** gồm dữ liệu, phương pháp, phép tính, thực nghiệm, kết quả thật, giới hạn và tài liệu tham khảo.
- **Phụ lục toán học:** ví dụ TF-IDF tính tay, biểu diễn ma trận $A$, toy SVD chính xác, công thức chiếu truy vấn, cách tính cosine.
- **Phụ lục dữ liệu.** `assigned_files.csv`, manifest, hash, log của phân vùng được giao, ánh xạ corpus, mẫu chuẩn theo DOI, khoảng tin cậy và phân tích lỗi. Chia sẻ theo giấy phép dữ liệu.
- **Phụ lục đánh giá** — `queries.csv`, `runs.csv`, `pool.csv`, `qrels.csv`, `evaluation_eligibility.csv`, `query_diagnostics.csv`, phân tích U→0/1/2, pooling A/B/C nếu chạy, Top-K và CI.
- **Phụ lục tái lập:** cấu hình đã khóa, `corpus_id/run_id/pool_id/qrels_version`, phiên bản thư viện, seed, phần cứng, nhật ký chạy, so sánh CSR/dense và hướng dẫn tái tạo; không bắt buộc chèn mã nguồn vào đề cương này.

**Giấy phép:** kiểm tra giấy phép dataset tại Harvard Dataverse và quy định phân phối dữ liệu trước khi nộp hoặc chia sẻ corpus; không suy diễn giấy phép dataset từ giấy phép kho GitHub tạo GIANT.

---

# 10. ĐỐI CHIẾU VỚI BÀI 1.6 – LSA (50 ĐIỂM)

Đề bài cho biết tổng 50 điểm nhưng **không đưa thang điểm chi tiết từng mục**. Bảng dưới đây là **checklist nghiệm thu nội bộ**, không phải rubric chính thức.

| Hạng mục của giảng viên | Mức độ | Vị trí trong đặc tả v6 | Bằng chứng cần trình bày trong báo cáo cuối |
|---|---|---|---|
| Đúng tập GIANT nhóm được phân | **Bắt buộc / P0** | §3.1, §5.2 | Xác nhận phân vùng, manifest, checksum và log đối soát |
| Xử lý văn bản | **Bắt buộc** | §5.2.4–5.4 | Quy trình/parser, ví dụ trước–sau, lỗi và kiểm định |
| Ma trận từ khóa × tài liệu TF × IDF | **Bắt buộc** | §4.2–4.3, §5.5 | Công thức, toy ma trận, $N_{\mathrm{fit}}$, IDF, shape |
| Áp dụng SVD cho TF-IDF | **Bắt buộc** | §4.4–4.5, §5.6 | $U_k,\Sigma_k,V_k^T$, $k$, lỗi chiếu, thuật toán |
| Tính ma trận xấp xỉ hạng k tối ưu | **Bắt buộc** | §4.4, §5.5–5.6 | Eckart–Young–Mirsky, toy chính xác, giới hạn solver gần đúng |
| Truy vấn tài liệu tương tự | **Bắt buộc** | §4.5, §5.7 | Query transform, cosine, Top-5/Top-10 có DOI |
| Đánh giá phương pháp | **Thực nghiệm chính của đề tài** | §5.8, §6 | `E1_T0/E1_T1`, qrels mù, pooled nDCG@10, U sensitivity và OOV |
| Chất lượng parser và audit dữ liệu | **Điều kiện nghiên cứu P0** | §5.2 | Gold title, log, hash, trạng thái hậu kiểm |
| Title-only/Full-ref 2 × 2 | **Đối chứng khuyến nghị** | §5.3, §5.8, §6 | T0/T1/R0/R1 trên DOI giao, với pool riêng và tập truy vấn hợp lệ chung của E3 |
| Năm bài tạp chí Q1/Q2 | **Yêu cầu nghiên cứu đã được người học đặt thêm** | §4.6, §12 | [2]–[6], SJR 2025 và DOI từng công trình |

**Điều kiện nghiệm thu quan trọng:** (i) đúng dữ liệu được giao; (ii) đúng toán và ma trận **term × document**; (iii) SVD/chiếu truy vấn nhất quán; (iv) Top-K thật từ GIANT; (v) nếu đánh giá thì nhãn độc lập và mô hình được khóa; (vi) kết luận không vượt bằng chứng.

---

# 11. CẤU TRÚC BÁO CÁO CUỐI CÙNG

1. **Giới thiệu và phát biểu bài toán:** yêu cầu 50 điểm, GIANT, LSA và câu hỏi nghiên cứu.
2. **Tổng quan lý thuyết và nghiên cứu trước:** TF-IDF, SVD/LSA, 5 bài Q1/Q2 + 1 bài LSA nền tảng + 1 bài GIANT.
3. **Nguồn dữ liệu và audit:** phần GIANT được giao, manifest, CSV/DOI, parser gold, quy tắc chọn trường văn bản.
4. **Phương pháp:** tiền xử lý, công thức TF-IDF, term×document, SVD, chọn k và phép chiếu truy vấn.
5. **Giao thức thực nghiệm.** `E1_T0/E1_T1` trên Title-only, khóa development/test, nguồn dữ liệu; định danh corpus/run/pool/qrels và quy tắc U. E3 báo riêng nếu triển khai.
6. **Kết quả:** EDA có log, toy SVD, Top-K, pooled nDCG/P@5/MRR, U/pooling sensitivity, OOV và so sánh bộ nhớ sparse/dense.
7. **Thảo luận:** sai số parser, ảnh hưởng số chiều, Title-only/Full-ref, trường hợp LSA thắng/thua và giới hạn.
8. **Kết luận:** trả lời RQ1–RQ5 theo những câu đã đo, không tuyên bố thắng baseline nếu thiếu căn cứ.
9. **Tài liệu tham khảo và phụ lục:** manifest, kiểm định parser, queries/qrels, cấu hình và log tái lập.

---

# 12. TÀI LIỆU THAM KHẢO VÀ KIỂM CHỨNG XẾP HẠNG

### A. Nghiên cứu nền tảng (không tính vào 5 bài Q1/Q2)

[1] Deerwester, S., Dumais, S. T., Furnas, G. W., Landauer, T. K., & Harshman, R. (1990). *Indexing by Latent Semantic Analysis*. **Journal of the American Society for Information Science, 41**(6), 391–407. [Trang học thuật Microsoft Research](https://www.microsoft.com/en-us/research/publication/indexing-by-latent-semantic-analysis/); [nhà xuất bản Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1002/%28SICI%291097-4571%28199009%2941%3A6%3C391%3A%3AAID-ASI1%3E3.0.CO%3B2-9). **Vai trò:** công trình khởi nguyên LSA, không gắn nhãn SJR 2025 cho bài xuất bản năm 1990.

### B. Năm bài báo tạp chí Q1/Q2 theo SJR 2025

[2] Berry, M. W., Dumais, S. T., & O’Brien, G. W. (1995). *Using Linear Algebra for Intelligent Information Retrieval*. **SIAM Review, 37**(4), 573–595. DOI: https://doi.org/10.1137/1037127. **SJR 2025: Q1**. [Xếp hạng SIAM Review](https://www.scimagojr.com/journalsearch.php?q=26430&tip=sid).

[3] Lochbaum, K. E., & Streeter, L. A. (1989). *Comparing and Combining the Effectiveness of Latent Semantic Indexing and the Ordinary Vector Space Model for Information Retrieval*. **Information Processing & Management, 25**(6), 665–676. DOI: https://doi.org/10.1016/0306-4573(89)90100-3. **SJR 2025: Q1**. [Nhà xuất bản](https://www.sciencedirect.com/science/article/pii/0306457389901003). [Xếp hạng IP&M](https://www.scimagojr.com/journalsearch.php?q=12689&tip=sid).

[4] Kontostathis, A., & Pottenger, W. M. (2006). *A Framework for Understanding Latent Semantic Indexing (LSI) Performance*. **Information Processing & Management, 42**(1), 56–73. DOI: https://doi.org/10.1016/j.ipm.2004.11.007. **SJR 2025: Q1**. [Xếp hạng IP&M](https://www.scimagojr.com/journalsearch.php?q=12689&tip=sid).

[5] Qi, Q., Hessen, D. J., & van der Heijden, P. G. M. (2024). *Improving Information Retrieval Through Correspondence Analysis Instead of Latent Semantic Analysis*. **Journal of Intelligent Information Systems, 62**, 209–230. DOI: https://doi.org/10.1007/s10844-023-00815-y. Đăng online 09/09/2023, vào tập tạp chí 2024. **SJR 2025: Q2**. [Nhà xuất bản](https://link.springer.com/article/10.1007/s10844-023-00815-y). [Xếp hạng JIIS](https://www.scimagojr.com/journalsearch.php?q=24361&tip=sid).

[6] Gao, J., & Zhang, J. (2005). *Clustered SVD Strategies in Latent Semantic Indexing*. **Information Processing & Management, 41**(5), 1051–1063. DOI: https://doi.org/10.1016/j.ipm.2004.10.005. **SJR 2025: Q1**. [Trang nhà xuất bản](https://www.sciencedirect.com/science/article/abs/pii/S0306457304001384); [Xếp hạng IP&M](https://www.scimagojr.com/journalsearch.php?q=12689&tip=sid).

### C. Nguồn dataset và kỹ thuật triển khai

[7] Grennan, M., Schibel, M., Collins, A., & Beel, J. (2019). *GIANT: The 1-Billion Annotated Synthetic Bibliographic-Reference-String Dataset for Deep Citation Parsing*. **27th Irish Conference on Artificial Intelligence and Cognitive Science**, CEUR Workshop Proceedings, Vol. 2563, pp. 260–271. [PDF bài gốc](https://ceur-ws.org/Vol-2563/aics_25.pdf). [Harvard Dataverse](https://doi.org/10.7910/DVN/LXQXAO). [Kho mã tạo GIANT](https://github.com/BeelGroup/GIANT-The-1-Billion-Annotated-Synthetic-Bibliographic-Reference-String-Dataset). **Không phải một trong năm bài tạp chí Q1/Q2.**

[8] SCImago Journal & Country Rank (SJR). **Năm 2025**. [SIAM Review](https://www.scimagojr.com/journalsearch.php?q=26430&tip=sid); [Information Processing & Management](https://www.scimagojr.com/journalsearch.php?q=12689&tip=sid); [Journal of Intelligent Information Systems](https://www.scimagojr.com/journalsearch.php?q=24361&tip=sid). **Quartile là thuộc tính tạp chí theo chuyên ngành/năm, không phải thuộc tính từng bài; không dùng thay cho JCR nếu trường yêu cầu JCR.**

[9] scikit-learn, tài liệu kỹ thuật: [TruncatedSVD API](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.TruncatedSVD.html), [Truncated SVD and LSA user guide](https://scikit-learn.org/stable/modules/decomposition.html#truncated-singular-value-decomposition-and-latent-semantic-analysis), [TfidfVectorizer API](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).

**Điểm cần tránh:** Không công bố rằng năm bài [2]–[6] đã sử dụng GIANT; chúng là **tài liệu phương pháp**. Nếu giảng viên yêu cầu thứ hạng **JCR hoặc Q đúng năm công bố**, phải kiểm chứng lại theo yêu cầu đó trước khi nộp; SJR 2025 chỉ trả lời đúng tiêu chí SJR 2025.

---

# 13. CHECKLIST TRIỂN KHAI V6

**P0 – Không được bỏ qua**

- [ ] Nhận xác nhận chính thức phần GIANT được giao, lưu `assigned_files.csv`/danh sách DOI.
- [ ] Kiểm kê phân vùng được giao, xuất manifest/SHA-256, log và bảng đối soát của phạm vi thực nghiệm.
- [ ] Lấy mẫu theo bản ghi CSV đã xác minh, chia tập chỉnh và kiểm tra theo DOI, đối chiếu style `0` và các style dự phòng.
- [ ] Chấm mẫu chuẩn hai người. Báo `N_h/n_h`, khoảng tin cậy theo thiết kế mẫu, false acceptance và giới hạn mỗi tầng.
- [ ] Chốt quy tắc chọn một bản đại diện/DOI và kiểm tra lineage.
- [ ] Tính tay TF-IDF và SVD trên toy; xác minh chiều $A,U,\Sigma,V^T$ và phép chiếu truy vấn.
- [ ] Chốt 10 development, 30 test và 9 truy vấn khảo sát độ sâu nếu triển khai. Khóa corpus, cấu hình, quy tắc U, mẫu số và ngưỡng H1 trước test.

**P1 – Cần hoàn thành để bảo vệ nghiên cứu có đánh giá**

- [ ] Phân biệt $N_{\mathrm{fit}}/N_{\mathrm{index}}$ trong báo cáo TF-IDF.
- [ ] Xây `E1_T0/E1_T1` trên cùng ma trận và thử k trên development; không dùng chung nhãn run với E3.
- [ ] Tạo pool E1, chấm mù, phân xử `U` và lập bảng trạng thái cho cả 30 truy vấn. Báo complete-case và các kịch bản U→0/1/2 với mẫu số thực tế.
- [ ] Báo pooled nDCG@10, P@5, MRR@10, khoảng tin cậy, phân tích L/P/S, độ phủ và chi phí. Nếu đã đăng ký B/C, so sánh trên giao truy vấn đủ điều kiện.
- [ ] Đối chiếu đủ 5 bài tạp chí Q1/Q2 theo SJR 2025 và phân biệt với bài nền tảng 1990.

**Mở rộng tùy nguồn lực**

- [ ] Đăng ký E3 trước test, chạy `E3_T0/E3_T1/E3_R0/E3_R1` trên corpus giao, khóa k và lập pool/qrels riêng.
- [ ] E4 hai citation style/DOI, lọc trùng theo DOI trước đo Top-K.
- [ ] BM25, kiểm tra thêm k hoặc tokenizer nếu ghi nhãn *exploratory* khi phát sinh sau khi khóa test.

---

## KẾT LUẬN ĐỀ XUẤT

V6 đặc tả quy trình từ TF-IDF từ khóa × tài liệu đến SVD/LSA và Top-K. Kết quả E1 sẽ dùng chênh lệch nDCG@10 ghép cặp theo mẫu số thực tế của Pool A, cùng độ nhạy với `U` và khoảng tin cậy. Phạm vi giảng viên giao, qrels test và các số đo truy xuất đang chờ triển khai.
