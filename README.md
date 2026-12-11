# P03 · Warehouse Robot Route Planner

Chương trình đọc bản đồ, tìm đường bằng BFS, DFS, UCS hoặc A* (h=0 / Manhattan + MST) và kiểm chứng đường bằng replay.

## Chạy lần đầu

Mở thư mục chứa `main.py` trong VS Code. Trong Terminal ở thư mục đó, chạy:

```powershell
python main.py
```

Nếu Windows không nhận lệnh `python`, thử `py -3 main.py`.

Kết quả gồm lưới 5×5, trạm gốc `[0, 0]`, hai điểm kiểm hàng `[[0, 2], [2, 2]]` và các hàng chi phí.

## Tìm đường

```powershell
python -X utf8 main.py tests/sample.json --algorithm bfs
python -X utf8 main.py tests/sample.json --algorithm dfs
python -X utf8 main.py tests/maps/map01_trong_so.json --algorithm ucs
python -X utf8 main.py tests/maps/map07_ucs_detour.json --algorithm astar-zero
python -X utf8 main.py tests/maps/map09_ucs_five_targets.json --algorithm astar-mst
python -X utf8 main.py tests/maps/map09_ucs_five_targets.json --algorithm astar-mst-no-cache
```

## Mở giao diện

```powershell
python -X utf8 main.py --gui
```

Chọn bản đồ và BFS, DFS, UCS hoặc một biến thể A*, rồi bấm **Chạy**. Tìm kiếm chạy ở luồng nền để cửa sổ không bị khóa; trong lúc đang tìm, lựa chọn bản đồ và thuật toán tạm thời bị khóa.

- **Thứ tự mở rộng** phát các trạng thái thuật toán đã lấy ra để xét tiếp. Đây không phải đường robot sẽ đi. Bảng trace dùng font đơn cách để căn cột; dòng đầu là tiêu đề cố định, các metric được ghi đồng bộ với từng trạng thái. Cột **Mask** ghi các mục tiêu đã ghé: bit 0 là A, bit 1 là B, tiếp tục theo thứ tự mục tiêu trong JSON; bit có giá trị 1 nghĩa là đã ghé. BFS và DFS hiển thị **d** (độ sâu, số bước từ depot); **UCS** hiển thị **g** (chi phí đã đi); **A*** hiển thị **g**, **h**, **f = g + h**. Các cột được tạo từ metric mà thuật toán ghi vào trace, không phụ thuộc vào tên bản đồ.
- **Hành trình tìm được** chỉ khả dụng khi có lời giải và replay đã xác nhận. Sau khi tìm thành công, GUI tự chuyển sang chế độ này. Danh sách hiển thị tọa độ, phí của bước và chi phí tích lũy; bước đầu tại depot có phí 0.
- **Từng bước**, **Phát**, **Tạm dừng phát** và **Về đầu** điều khiển phát lại, không điều khiển thuật toán đang tìm kiếm. Khi chưa tìm được lời giải, chế độ hành trình sẽ bị khóa.
- Số từ 1 đến 9 trong mỗi ô là chi phí đi vào ô đó. Ký hiệu D là depot; A, B, C… là các mục tiêu theo thứ tự trong JSON. Có thể mở bản đồ khác bằng **Mở JSON…**.

Trong trace, **d** là độ sâu của BFS/DFS, **g** là chi phí tích lũy của UCS, còn A* hiển thị **g**, **h** và **f = g + h**. Khung kết quả của A* còn hiển thị thời gian tính heuristic; A* MST hiển thị số lần cache hit/miss. Chọn `astar-mst-no-cache` để đối chiếu với phiên bản có cache.

Khung kết quả giải thích số trạng thái **Mở rộng** (đã lấy ra để xét các bước tiếp theo) và số bước **Sinh ra** (các bước hợp lệ được tạo, có thể dẫn đến trạng thái đã gặp), cùng thời gian và bộ nhớ đỉnh. GUI lưu vết tìm kiếm để phát lại nên số liệu GUI không phù hợp làm benchmark chính thức; khi lập bảng thực nghiệm, chạy bằng Terminal. GUI dùng Tkinter; nếu bản Python không có Tkinter, vẫn có thể chạy chế độ Terminal.

## Đọc kết quả

BFS tìm lời giải có ít bước nhất; UCS tối ưu tổng terrain cost. A* với h=0 có cùng tiêu chuẩn tối ưu chi phí như UCS. A* Manhattan + MST cũng tối ưu tổng chi phí nếu heuristic admissible. DFS là thuật toán baseline và không bảo đảm tối ưu số bước hoặc tổng chi phí.

## A* và heuristic Manhattan + MST

Với trạng thái `s = (row, col, visited_mask)`, A* ưu tiên theo `f(s) = g(s) + h(s)`. `g(s)` là chi phí đã trả từ depot đến trạng thái; `h(s)` là lower bound cho chi phí còn lại.

Nếu còn target chưa thăm, heuristic dùng:

`h(s) = min Manhattan(position, remaining_target) + MST(remaining_targets ∪ {depot})`

Nếu không còn target, `h(s) = Manhattan(position, depot)`.

Mỗi bước có chi phí ít nhất 1, nên Manhattan không lớn hơn chi phí thực tế của đoạn đường tương ứng. Mọi hành trình hoàn tất phải nối vị trí hiện tại với tất cả target còn lại rồi kết thúc tại depot; MST trên các điểm đó không lớn hơn tổng chiều dài các đoạn cần đi. Tường bị bỏ qua trong Manhattan, vì vậy khoảng cách chỉ lạc quan hơn hoặc bằng đường đi thực tế. Do đó `h(s)` là lower bound. Tại goal, không còn target và robot ở depot nên `h(goal) = 0`.

MST được tính bằng Prim trên khoảng cách Manhattan. Cache lưu riêng trọng số MST theo `visited_mask`; phần khoảng cách từ vị trí robot đến target gần nhất vẫn được tính theo từng state. Cache được tạo mới cho mỗi lần tìm kiếm để số liệu các lần chạy độc lập. Dùng `astar-mst` và `astar-mst-no-cache` để đo tác động của cache.

Chương trình in `SOLVED`, chuỗi hướng đi, tọa độ, số bước và chi phí sau khi replay xác nhận đường hợp lệ. Danh sách tọa độ có cả ô xuất phát và giữ các ô đi qua nhiều lần. Nếu thuật toán kết thúc trong giới hạn mà không tìm được đường, Terminal và GUI báo `UNSOLVABLE` kèm tọa độ các điểm bị tường cách ly khỏi trạm gốc, nếu có. Việc kiểm tra các điểm bị cách ly diễn ra sau khi đo thuật toán.

Cả hai trạng thái đều có `expanded` và `generated`. `expanded` đếm các trạng thái đã được xét bước kế tiếp, nên đích vừa lấy ra không được tính. `generated` đếm mọi bước hợp lệ sinh ra trước khi lọc trạng thái trùng, không tính trạng thái xuất phát.

Thời gian tìm đường tính bằng mili giây, từ trước khi gọi thuật toán đến khi thuật toán trả kết quả. Thời gian đọc bản đồ, replay và in kết quả nằm ngoài khoảng đo.

Mỗi lần tìm đường có giới hạn mặc định 10 giây, có thể đổi bằng `--timeout`. Chương trình kiểm tra giới hạn trước mỗi lần lấy nút để xét và khi thuật toán kết thúc. Nếu đã hết giờ, chương trình báo `TIMEOUT` và giữ các chỉ số đã ghi. Dùng `--timeout 0` để thử nhánh này.

Bộ nhớ đỉnh là mức cấp phát Python cao nhất mà `tracemalloc` ghi nhận trong khoảng chạy thuật toán, tính bằng MiB. Số này khác tổng RAM của tiến trình. Công cụ theo dõi có thể làm thời gian đo tăng, nên hãy bật cùng chế độ đo khi so sánh các thuật toán.

Giới hạn bộ nhớ mặc định là 128 MiB, có thể đổi bằng `--memory-mib`. Chương trình kiểm tra mức đỉnh mà `tracemalloc` ghi được trước khi lấy mỗi nút và khi thuật toán kết thúc. Nếu đã chạm giới hạn, chương trình báo `OUT_OF_MEMORY` và vẫn in số liệu đã ghi. Đây là giới hạn do chương trình kiểm tra định kỳ. Dùng `--memory-mib 0` để thử.

## Tệp đang dùng

| Tệp | Mục đích |
|---|---|
| `main.py` | Đọc lệnh, hiển thị bản đồ hoặc kết quả tìm đường. |
| `Source/engine.py` | Đọc JSON, xử lý di chuyển và kiểm chứng đường bằng replay. |
| `Source/bfs.py`, `Source/dfs.py`, `Source/ucs.py`, `Source/astar.py` | Các thuật toán BFS, DFS, UCS và A*. |
| `Source/heuristics.py` | Manhattan, MST bằng Prim và cache MST theo `visited_mask`. |
| `tests/sample.json` | Bản đồ mẫu từ đề P03. |
| `requirements.txt` | Danh sách phụ thuộc. Chương trình dùng thư viện chuẩn. |

Trong dữ liệu, `grid` là lưới (`.` là sàn, `#` là tường), `terrain` là chi phí đi vào từng ô, `start` là vị trí đầu, `depot` là trạm gốc và `targets` là danh sách điểm kiểm hàng. Tọa độ viết theo `[hàng, cột]`, đếm từ 0.

Chương trình kiểm tra lưới chữ nhật, chi phí từ 1 đến 9, `start` trùng `depot` và từ 1 đến 8 mục tiêu riêng biệt trên ô đi được, ngoài trạm gốc. Ký hiệu `D` và `P` có thể xuất hiện trên lưới nếu khớp với trường tọa độ. Khi đầu vào sai, chương trình báo `INVALID` trước khi tìm đường. Ví dụ thử riêng:

```powershell
python -X utf8 main.py tests/invalid_target.json --algorithm bfs
```

## Kiểm thử UCS và A*

Chạy các kiểm thử bằng thư viện `unittest` có sẵn trong Python:

```powershell
uv run --no-project python -m unittest discover -s tests -p "test_*.py" -v
```

Bộ kiểm thử bao gồm tính tối ưu của UCS/A*, heuristic MST, tính admissible trên các trạng thái của bản đồ mẫu, cache hit/miss, stale entry và tích hợp runner kèm replay. GitHub Actions cũng chạy toàn bộ bộ `unittest` khi có push hoặc pull request. `map07` và `map09` kiểm tra UCS chọn đường dài hơn nhưng rẻ hơn. `map08` kiểm tra việc ghé bốn mục tiêu qua các hành lang chung trên bản đồ chi phí đồng nhất.

## Tái lập benchmark

```powershell
python -X utf8 benchmark.py
```

Chương trình chạy tuần tự 6 thuật toán/cấu hình trên 12 bản đồ, 6 lượt cho mỗi cặp. Kết quả gồm `outputs/benchmark.csv` (trung vị), `outputs/benchmark_runs.csv` (dữ liệu từng lượt), `outputs/solutions.json` (hành động và tọa độ của lượt đầu) và `outputs/environment.json` (môi trường, cấu hình và bộ bản đồ). Có thể chạy trực tiếp từ bản ZIP đã giải nén. Tệp môi trường ghi mã SHA-256 của các tệp dùng để chạy và mã commit nếu có thông tin Git. `outputs/benchmark.xlsx` và các biểu đồ đi kèm phản ánh lần đo được dùng trong báo cáo.

## Bản đồ thực nghiệm 01–12

Bộ thực nghiệm gồm 12 bản đồ 8×8 đến 16×16, mỗi bản đồ có 2–5 mục tiêu. Tối thiểu ba map có terrain cost không đồng nhất; hai map được thiết kế vô nghiệm do tường. `sample.json` và `invalid_target.json` là ca thử riêng, ngoài bộ thực nghiệm.

| Bản đồ | Lưới / mục tiêu | Kịch bản cần quan sát |
|---|---:|---|
| `map01_trong_so.json` | 8×8 / 2 | Đường ít bước đi qua ô giá 7 và 8: BFS có 8 bước, cost 34; UCS chọn đường vòng 12 bước, cost 12. Phân biệt tối ưu số bước và tối ưu chi phí. |
| `map02_duong_vong.json` | 8×8 / 2 | Vách giữa buộc robot đi vòng. Kiểm tra khả năng tìm đường khi khoảng cách Manhattan không phải đường đi thực tế. |
| `map03_vo_nghiem.json` | 8×8 / 2 | Một mục tiêu bị tường bao kín. Tất cả thuật toán phải kết luận `UNSOLVABLE`. |
| `map04_ba_muc_tieu.json` | 10×10 / 3 | Ba mục tiêu trên lưới trống, cost đồng nhất. Làm baseline cho bài toán nhiều mục tiêu nhưng không có chênh lệch terrain. |
| `map05_phi_ve_tram.json` | 8×8 / 2 | Hành lang có phí khác nhau và depot cost 4. Phí depot chỉ tính khi robot đi vào, không tính ở trạng thái xuất phát. |
| `map06_nam_muc_tieu.json` | 12×12 / 5 | Nhiều mục tiêu, kệ chắn và vùng terrain khác giá. Kiểm tra replay ghé đủ cả năm mục tiêu rồi quay về depot. |
| `map07_ucs_detour.json` | 8×8 / 3 | Vòng đường cost 1 nối depot với ba mục tiêu, phần còn lại cost 5. BFS: 20 bước / cost 68; UCS: 26 bước / cost 26. Đường rẻ nhất có thể dài hơn. |
| `map08_ucs_four_targets.json` | 10×10 / 4 | Bốn nhánh chung hành lang, mọi ô cost 1. Robot phải quay lại các hành lang đã đi; BFS và UCS có 36 bước / cost 36. |
| `map09_ucs_five_targets.json` | 12×12 / 5 | Năm mục tiêu, tường và các vùng terrain cost 1–9. BFS: 38 bước / cost 152; UCS: 56 bước / cost 104. |
| `map10_uniform_five_targets.json` | 14×14 / 5 | Lưới mở, mọi ô cost 1. BFS, UCS và A* h=0: 54 bước / cost 54 / 6.189 trạng thái mở rộng. A* Manhattan + MST: cùng lời giải tối ưu nhưng chỉ mở rộng 769 trạng thái. DFS tìm được lời giải nhưng đi 240 bước. |
| `map11_astar_maze_weighted.json` | 16×16 / 5 | Mê cung có bốn vách dọc với cửa nối lệch nhau và nhiều vùng terrain. BFS và UCS đều đi 148 bước, nhưng cost lần lượt là 298 và 243. A* MST giữ cost 243, mở rộng 5.192 trạng thái so với 6.186 của A* h=0. |
| `map12_vo_nghiem_phan_khu.json` | 12×12 / 3 | Vách tường chia map thành hai khu không kết nối; một mục tiêu nằm ở khu robot không thể tới. Tất cả thuật toán phải trả về `UNSOLVABLE`. Đây là ca vô nghiệm thứ hai, khác với mục tiêu bị bao kín ở map03. |

### Cách dùng bộ map để so sánh

Không có một thuật toán tốt nhất cho mọi map. Hãy chọn map theo câu hỏi thực nghiệm:

- **Muốn ít bước nhất:** dùng map01 hoặc map11 để thấy BFS tối ưu số bước nhưng không đảm bảo tổng terrain cost nhỏ nhất. Trên map11, BFS và UCS có cùng 148 bước, nhưng UCS giảm chi phí từ 298 xuống 243.
- **Muốn thấy A* có thực sự đáng dùng không:** so sánh A* h=0 với A* Manhattan + MST trên cùng một map. Map10 cho thấy heuristic mạnh khi không gian mở và các mục tiêu phân tán: số trạng thái mở rộng giảm từ 6.189 xuống 769. Map11 cho thấy mức cải thiện chỉ còn khoảng 16% trong mê cung có tường, vì Manhattan bỏ qua các đoạn đường vòng bắt buộc.
- **Muốn so sánh BFS, UCS và A* khi cost đồng nhất:** map04, map08 và map10. Khi mọi bước có cùng cost 1, tối ưu số bước cũng đồng nghĩa tối ưu tổng cost; A* h=0 hoạt động tương đương UCS về thứ tự ưu tiên.
- **Muốn kiểm tra DFS:** map10 và map11 cho thấy DFS có thể tìm được lời giải nhanh theo số trạng thái mở rộng, nhưng đường tìm được không nhất thiết ngắn hoặc rẻ. Vì vậy không nên dùng số expanded đơn lẻ để kết luận DFS tốt hơn.
- **Muốn kiểm tra tính đầy đủ:** map03 và map12. Không thuật toán nào được phép báo thành công khi có mục tiêu không thể tới.
- **Muốn đo cache MST:** chạy `astar-mst` và `astar-mst-no-cache` trên cùng map. So sánh cost và số expanded để xác nhận kết quả tìm kiếm không đổi; sau đó so sánh heuristic time và tổng elapsed time để thấy lợi ích hiệu năng của cache.

Số trạng thái mở rộng và sinh ra là các chỉ số xác định theo thứ tự tìm kiếm; thời gian chạy phụ thuộc máy và môi trường. Không kết luận thuật toán nhanh hơn chỉ từ một map hoặc chỉ từ số expanded: cần xem đồng thời mục tiêu tối ưu (steps hay cost), expanded, generated, thời gian heuristic và elapsed time. GUI phù hợp để quan sát thứ tự tìm kiếm; dùng Terminal và cùng cấu hình đo để lập bảng benchmark chính thức.
