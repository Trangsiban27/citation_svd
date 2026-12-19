# Đối chiếu diễn giải E1

- Tóm tắt, bảng kết quả, thảo luận và kết luận trong [báo cáo](../../report/bao_cao_lsa_giant_v6_ban_nop.md) thống nhất TF-IDF 0,7442, LSA 0,1564 và Δ −0,5878 với CI 95% [−0,8128; −0,3236] trên 7/30 test complete-case. Ba kịch bản U đều có Δ âm. H1 không được ủng hộ trong thiết lập E1 đã đo.
- [Bảng B](G10-metrics-performance-current-14-q40-v1.md) có bốn mức k development, nDCG, R_k^proj/E_k^proj và thời gian fit. Giữ P@5 dev ở trạng thái chưa đo. [Hồ sơ độ nhạy](development_eligibility_audit.md) ghi k50 chỉ giữ ở một trong hai fold.
- Quy ước nhãn trong [sổ tay](G7-huong-dan-qrels-v1.2.md) là 0 không liên quan, 1 liên quan một phần, 2 liên quan rõ, U thiếu chứng cứ. [Đối chiếu test](test_eligibility_audit.md) xác nhận cả 23 query ngoài complete-case đều còn U. Ba kịch bản đồng nhất U→0/1/2 kiểm tra đúng ba giả định này. Nếu có thêm nhãn sau test, cần qrels version riêng và ghi là hậu kiểm.
