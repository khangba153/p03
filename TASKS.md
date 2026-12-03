# P03 · Phân công và tiêu chí hoàn thành

Hạn nội bộ **10/12/2026**, hạn nộp **13/12/2026**. A và B mỗi người 2 giờ/ngày. Mã hiện tại là bản nền có hỗ trợ AI. Từng người kiểm tra, chỉnh sửa phần mình nhận và ghi lại kết quả xác minh thực tế.

| Task | Người phụ trách | Đến ngày | Tiêu chí hoàn thành |
|---|---|---|---|
| A1 · Mô hình, parser và replay | A | 05/12 | Giải thích bitmask và tính cost từng bước. Chạy mẫu ra 8 bước, cost 8. Thử một bước xuyên tường và một đường quay về sớm. |
| A2 · BFS, DFS và CLI | A | 06/12 | Chạy riêng được từng thuật toán, chống lặp theo cả trạng thái. Xem lại truy vết và quy ước đếm. |
| A3 · Bản đồ 01–06 và tài liệu chạy | A | 07/12 | Tự rà soát 6 bản đồ được giao; ghi mục đích từng bản đồ. Đổi thiết kế nếu nhóm muốn dùng bản đồ tự xây riêng. Người B thử README từ một bản clone sạch. |
| A4 · Mô hình hóa và replay trong báo cáo | A | 09/12 | Có bảng chạy tay, giải thích state/goal/cost và bằng chứng replay đúng. Điền phần đóng góp thực tế của A. |
| B1 · UCS và A* h=0 | B | 05/12 | Giải thích điều kiện dừng, best_g và bản ghi heap cũ. UCS và A* h=0 khớp chi phí. |
| B2 · Manhattan–MST và cache | B | 06/12 | Tính tay h cho một trạng thái; tự giải thích cận dưới và lý do cache theo mask. MST bật/tắt cache cho cùng expanded. |
| B3 · Bản đồ 07–12 và benchmark | B | 07/12 | Tự rà soát 6 bản đồ được giao. Chạy 12 bản đồ trên cùng cấu hình; kiểm tra chi phí, xuất CSV/JSON và chốt số liệu. |
| B4 · Thuật toán và thực nghiệm trong báo cáo | B | 09/12 | Có giả mã, phân tích và số liệu thật; phân biệt tác dụng của heuristic với cache. Điền phần đóng góp thực tế của B. |
| AB1 · GUI điểm cộng và demo | A chủ trì GUI, B kiểm tra | 09/12 | Mở/chọn bản đồ, đổi thuật toán, Step/Play/Pause, phát lại search và route. Chạy ba ca tăng dần độ khó. |
| AB2 · Kiểm tra chéo và đóng gói | A và B | 10/12 | Clone sạch, chạy test và demo. Hoàn thành Report.pdf, ghi nguồn và sử dụng AI, diễn tập 15 phút và đóng ZIP theo hai MSSV. Slide triển khai sau khi chốt phần nền. |

## Giao ước khi làm song song

- A sở hữu `Source/engine.py`, `Source/uninformed.py`, `Source/gui.py`, `main.py` và README. B sở hữu `Source/weighted.py`, `Source/heuristic.py`, `bench.py` và `outputs/`. A/B kiểm tra chéo bằng pull request.
- `Source/search.py` là điểm điều phối và cấu trúc kết quả dùng chung. Nếu cần đổi giao diện, tạo một pull request riêng để hai người cùng xem. A sửa các ca thử theo API của engine; B thêm thử heuristic và benchmark.
- Tạo một nhánh cho mỗi task, ví dụ `a/verify-engine` hoặc `b/verify-mst`. Mỗi pull request ghi lệnh đã chạy và kết quả mong đợi. Giữ `main` ở trạng thái có thể chạy thử.
- Hợp đồng đầu vào và quy ước đếm nằm trong README. Các thuật toán gọi `problem.start()`, `problem.neighbors(state)` và `problem.goal(state)`. Bước đi trả `(action, next_state, step_cost)`. Nhóm không thay cấu trúc `State` và kết quả ở riêng một thuật toán.
- Chỉ lưu kết quả benchmark đã chốt vào nhánh chính. Không đưa danh sách lớp, điểm, thông tin đăng nhập hoặc tệp cá nhân vào repo.
