# Giao diện chung của P03

Khang phụ trách luật di chuyển và replay. Thuần phụ trách tìm kiếm theo chi phí. Hai bạn dùng chung các hàm dưới đây và cùng rà PR nếu cần đổi giao diện.

| Điểm kết nối | Đầu vào và đầu ra |
|---|---|
| `Problem.load(path)` | Đọc JSON và xác thực lưới, chi phí, depot và targets. Trả về `Problem` hoặc báo lỗi dữ liệu. |
| `problem.start()` | Trả `(row, col, visited_mask)`, mask ban đầu là 0. |
| `problem.neighbors(state)` | Sinh các bộ `(action, next_state, step_cost)` hợp lệ theo thứ tự R, D, L, U. |
| `problem.goal(state)` | Trả `True` khi vị trí là depot và mọi bit mục tiêu đều bật. |
| `replay(problem, actions)` | Chạy lại từ depot, trả danh sách trạng thái có cả điểm đầu và tổng chi phí. Báo lỗi nếu bước đi hoặc trạng thái cuối sai. |
| `solve(problem, algorithm, ...)` | Điều phối thuật toán, kiểm tra replay và trả kết quả thống nhất cho CLI, GUI và benchmark. |

`solve` dùng `status`, `algorithm`, `actions`, `coordinates`, `path_length`, `total_cost`, `expanded`, `generated`, `runtime_ms`, `peak_memory_mb`, `cache_hits`, `cache_misses`, `heuristic_time_ms` và `replay_verified`. Chế độ trace bổ sung `trace` và `route_states`. Khi chưa tìm được lời giải, số bước và chi phí là `null`. CLI dùng `INVALID` nếu không đọc được đầu vào. Xem [README](../README.md) để biết quy ước đếm nút và giới hạn tài nguyên.

[config.py](config.py) là nguồn mặc định cho tên thuật toán, thứ tự di chuyển, giới hạn 10 giây, bộ nhớ 128 MiB và ba lần đo. Chạy thử với [bản đồ mẫu](../tests/sample.json) trước khi thử dữ liệu riêng. Không đổi đơn phương schema JSON, cấu trúc trạng thái, mã trạng thái hoặc cách tính chỉ số.
