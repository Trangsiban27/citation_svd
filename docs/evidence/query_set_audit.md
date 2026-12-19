# Kiểm tra query set đã khóa

Đọc [manifest](../../queries/query_set_current_14_v1_manifest.json) và CSV đã khóa. SHA-256 `5f284ac6bb81370b1b4766c75384903b8f0660a64cc35b2f849622d37714d7e5` khớp manifest, lock và danh sách runs. Tất cả 40 query giữ `current_14_q40_v1` và mốc freeze `2026-12-18T12:23:19Z`. Có 27 nhu cầu thông tin, mỗi nhu cầu thuộc đúng một split.

| Split | L | P | S | Runs | Dòng ranking |
|---|---:|---:|---:|---:|---:|
| Development | 4 | 3 | 3 | 5 | 500 |
| Test | 10 | 10 | 10 | 2 | 600 |

Đối chiếu thấy mỗi run có đủ query ID của split và mỗi query có 10 dòng. Đây là kiểm tra phiên bản và độ đầy đủ; độ phù hợp của từng câu đã được ghi riêng trong [hồ sơ G7](G7-query-set-current-14-v1.md).
