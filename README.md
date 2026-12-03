# P03 · Warehouse Robot Route Planner

Dự thảo thực hành cho INF509042. Nhóm điền thông tin bìa, xác minh ai thực hiện phần nào và tự diễn tập trước khi nộp.

## Chạy trong thư mục giải nén

```powershell
python main.py tests/sample.json --algorithm bfs
python main.py tests/maps/map04.json --algorithm ucs --trace
python main.py --gui
python -m unittest discover -s tests -v
python bench.py --runs 3
```

Dùng Python 3.10 trở lên. GUI dùng Tkinter. Nếu hệ điều hành đóng gói Tkinter riêng, hãy cài mô-đun Tk tương ứng. CLI và kiểm thử không cần cài package ngoài. Các lựa chọn là `bfs`, `dfs`, `ucs`, `astar-zero`, `astar-mst`, `astar-mst-uncached`. Có thể đổi giới hạn bằng `--timeout` (giây) và `--memory-mb` (MiB).

Khang và Thuần bắt đầu từ [TASKS.md](TASKS.md). Xem [giao diện chung](Source/CONTRACT.md) trước khi đổi schema hoặc đầu ra. [Source/config.py](Source/config.py) giữ các mặc định mà CLI, GUI và benchmark dùng chung.

## Bản đồ và quy ước

- JSON có `grid`, `terrain`, `start`, `depot` và `targets`. Tất cả tọa độ là `[row, col]` tính từ 0. Thứ tự target xác định bit. `start` phải bằng `depot`.
- `grid` dùng `.` cho sàn và `#` cho tường. Có thể dùng thêm `D` và `P` nếu toàn bộ dấu của loại đó khớp với trường tọa độ. `terrain` là các chuỗi ký tự 1–9 cùng kích thước với `grid`. Chi phí ô tường không được dùng. Parser hỗ trợ 1–8 target khác nhau; bộ chính dùng 2–5 theo đề.
- Xét bước R, D, L, U. Đi vào ô nào trả chi phí ô đó, kể cả khi quay về depot. Chi phí ban đầu là 0. Game state là `(row, col, visited_mask)`.
- `expanded` đếm lần sinh kế tiếp thực sự. `generated` đếm mọi bước hợp lệ đã sinh trước lọc trùng, không tính điểm đầu. Bản ghi heap cũ và đích không được tính là expanded. A* dùng thứ tự thêm vào heap để giải quyết ưu tiên bằng nhau.
- `SOLVED` cho biết replay đã xác thực đích và chi phí. `INVALID` là lỗi đọc/định dạng. `UNSOLVABLE` chỉ xuất khi cạn frontier. `TIMEOUT` và `OUT_OF_MEMORY` là giới hạn tài nguyên. Bộ nhớ đo bằng cấp phát Python do tracemalloc theo dõi, không phải RSS; giá trị giới hạn được kiểm tra giữa các lần lấy nút.

## Thực nghiệm và GUI

`tests/sample.json` là ca mẫu ngoài bộ chính. Trong 12 bản đồ chính, map04–06 có trọng số, map07–08 vô nghiệm, map09–10 có đường vòng bắt buộc. Có thể tái tạo bộ bản đồ bằng `python build_maps.py`. `outputs/benchmark.csv` là bảng tổng hợp, `solutions.json` chứa từng chuỗi bước và tọa độ, `environment.json` ghi cách đo. Chạy ba lần, báo trung vị, dùng cùng giới hạn, loại I/O và replay khỏi thời gian giải. Công cụ đo bộ nhớ làm tăng thời gian quan sát nên số tuyệt đối chỉ so sánh trong cấu hình đã công bố.

GUI có bản đồ dựng sẵn và mở JSON. Chọn thuật toán rồi bấm Run. Chế độ Search phát lại thứ tự mở rộng và hiển thị g, frontier, mask; chế độ Route phát lại đường đã kiểm chứng. Dùng Step, Play, Pause hoặc Reset để điều khiển.

## Nộp bài

Xem `Report.pdf` và `Demo.md`. Thay tên/MSSV, cập nhật đóng góp theo công việc thực tế và ghi cách đã dùng AI. Chạy lại trong thư mục giải nén. Dùng tên ZIP `MSSV_A_MSSV_B.zip` khi đã có mã thật. Đề cho phép demo trực tiếp; nếu nhóm chọn quay video, chèn liên kết video thật vào báo cáo.
