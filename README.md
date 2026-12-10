# P03 · Warehouse Robot Route Planner

Chương trình đọc bản đồ, tìm đường bằng BFS, DFS hoặc UCS và kiểm chứng đường bằng replay.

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
```

## Mở giao diện

```powershell
python -X utf8 main.py --gui
```

Chọn bản đồ và BFS, DFS hoặc UCS, rồi bấm **Chạy**. Tìm kiếm chạy ở luồng nền để cửa sổ không bị khóa; trong lúc đang tìm, lựa chọn bản đồ và thuật toán tạm thời bị khóa.

- **Thứ tự mở rộng** phát các trạng thái thuật toán đã lấy ra để xét tiếp. Đây không phải đường robot sẽ đi. Cột **Mask** ghi các mục tiêu đã ghé: bit 0 là A, bit 1 là B, tiếp tục theo thứ tự mục tiêu trong JSON; bit có giá trị 1 nghĩa là đã ghé. Khi chọn **UCS**, cột **g** hiển thị chi phí tích lũy từ depot đến trạng thái đang xét. Các giá trị được ghi theo thứ tự lấy trạng thái hợp lệ khỏi priority queue; BFS và DFS không có cột này.
- **Hành trình tìm được** chỉ khả dụng khi có lời giải và replay đã xác nhận. Sau khi tìm thành công, GUI tự chuyển sang chế độ này. Danh sách hiển thị tọa độ và chi phí của từng bước; bước đầu tại depot có phí 0.
- **Từng bước**, **Phát**, **Tạm dừng phát** và **Về đầu** điều khiển phát lại, không điều khiển thuật toán đang tìm kiếm. Khi chưa tìm được lời giải, chế độ hành trình sẽ bị khóa.
- Số từ 1 đến 9 trong mỗi ô là chi phí đi vào ô đó. Ký hiệu D là depot; A, B, C… là các mục tiêu theo thứ tự trong JSON. Có thể mở bản đồ khác bằng **Mở JSON…**.

Khung kết quả giải thích số trạng thái **Mở rộng** (đã lấy ra để xét các bước tiếp theo) và số bước **Sinh ra** (các bước hợp lệ được tạo, có thể dẫn đến trạng thái đã gặp), cùng thời gian và bộ nhớ đỉnh. GUI lưu vết tìm kiếm để phát lại nên số liệu GUI không phù hợp làm benchmark chính thức; khi lập bảng thực nghiệm, chạy bằng Terminal. GUI dùng Tkinter; nếu bản Python không có Tkinter, vẫn có thể chạy chế độ Terminal.

## Đọc kết quả

BFS tìm lời giải có ít bước nhất; UCS tối ưu tổng terrain cost. DFS là thuật toán baseline và không bảo đảm tối ưu số bước hoặc tổng chi phí. Với bản đồ có trọng số, hai thuật toán BFS và UCS có thể trả về các hành trình khác nhau.

Chương trình in `SOLVED`, chuỗi hướng đi, tọa độ, số bước và chi phí sau khi replay xác nhận đường hợp lệ. Danh sách tọa độ có cả ô xuất phát và giữ các ô đi qua nhiều lần. Nếu thuật toán trả `None`, chương trình in `UNSOLVABLE`.

Cả hai trạng thái đều có `expanded` và `generated`. `expanded` đếm các trạng thái đã được xét bước kế tiếp, nên đích vừa lấy ra không được tính. `generated` đếm mọi bước hợp lệ sinh ra trước khi lọc trạng thái trùng, không tính trạng thái xuất phát.

Thời gian tìm đường tính bằng mili giây, từ trước khi gọi thuật toán đến khi thuật toán trả kết quả. Thời gian đọc bản đồ, replay và in kết quả nằm ngoài khoảng đo.

Mỗi lần tìm đường có giới hạn mặc định 10 giây, có thể đổi bằng `--timeout`. Thuật toán kiểm tra giới hạn trước mỗi lần lấy nút để xét. Nếu hết giờ khi còn nút chờ, chương trình báo `TIMEOUT` và giữ các chỉ số đã ghi. Dùng `--timeout 0` để thử nhánh này.

Bộ nhớ đỉnh là mức cấp phát Python cao nhất mà `tracemalloc` ghi nhận trong khoảng chạy thuật toán, tính bằng MiB. Số này khác tổng RAM của tiến trình. Công cụ theo dõi có thể làm thời gian đo tăng, nên hãy bật cùng chế độ đo khi so sánh các thuật toán.

Giới hạn bộ nhớ mặc định là 128 MiB, có thể đổi bằng `--memory-mib`. Trước khi lấy mỗi nút, thuật toán kiểm tra mức đỉnh mà `tracemalloc` ghi được. Nếu đã chạm giới hạn, chương trình báo `OUT_OF_MEMORY` và vẫn in số liệu đã ghi. Đây là giới hạn do chương trình kiểm tra định kỳ. Dùng `--memory-mib 0` để thử.

## Tệp đang dùng

| Tệp | Mục đích |
|---|---|
| `main.py` | Đọc lệnh, hiển thị bản đồ hoặc kết quả tìm đường. |
| `Source/engine.py` | Đọc JSON, xử lý di chuyển và kiểm chứng đường bằng replay. |
| `Source/bfs.py`, `Source/dfs.py`, `Source/ucs.py` | Các thuật toán BFS, DFS và UCS. |
| `tests/sample.json` | Bản đồ mẫu từ đề P03. |
| `requirements.txt` | Danh sách phụ thuộc. Chương trình dùng thư viện chuẩn. |

Trong dữ liệu, `grid` là lưới (`.` là sàn, `#` là tường), `terrain` là chi phí đi vào từng ô, `start` là vị trí đầu, `depot` là trạm gốc và `targets` là danh sách điểm kiểm hàng. Tọa độ viết theo `[hàng, cột]`, đếm từ 0.

Chương trình kiểm tra lưới chữ nhật, chi phí từ 1 đến 9, `start` trùng `depot` và từ 1 đến 8 mục tiêu riêng biệt trên ô đi được, ngoài trạm gốc. Ký hiệu `D` và `P` có thể xuất hiện trên lưới nếu khớp với trường tọa độ. Khi đầu vào sai, chương trình báo `INVALID` trước khi tìm đường. Ví dụ thử riêng:

```powershell
python -X utf8 main.py tests/invalid_target.json --algorithm bfs
```

## Kiểm thử UCS

Chạy các kiểm thử bằng thư viện `unittest` có sẵn trong Python:

```powershell
uv run --no-project python -m unittest discover -s tests -p "test_*.py" -v
```

Bộ kiểm thử hiện bao gồm bản đồ trọng số, bản đồ có chi phí đồng đều, trường hợp vô nghiệm, entry cũ trong priority queue và tích hợp UCS qua runner kèm replay. `map07` và `map09` kiểm tra UCS chọn đường dài hơn nhưng rẻ hơn; `map08` cô lập việc thu thập bốn mục tiêu và quay lại qua các hành lang chung trên bản đồ chi phí đồng nhất. Bộ dữ liệu hiện có 9 bản đồ; vẫn cần bổ sung ít nhất 3 bản đồ và thêm một trường hợp vô nghiệm do tường để hoàn thành checklist 12 bản đồ của đề.

## Bản đồ thực nghiệm 01–09

Chọn một file trong `tests/maps/` và chạy với `--algorithm bfs`, `--algorithm dfs` hoặc `--algorithm ucs`. `sample.json` và `invalid_target.json` là ca thử riêng, ngoài bộ thực nghiệm.

| Bản đồ | Lưới / mục tiêu | Điều cần kiểm tra |
|---|---|---|
| `map01_trong_so.json` | 8×8 / 2 | Đường ngắn qua ô 7 và 8 có 8 bước, chi phí 34 (BFS); UCS chọn đường vòng 12 bước, chi phí tối ưu 12. |
| `map02_duong_vong.json` | 8×8 / 2 | Vách giữa buộc robot vòng qua hàng 5 hoặc thấp hơn. BFS cho 24 bước, chi phí 24. |
| `map03_vo_nghiem.json` | 8×8 / 2 | Một mục tiêu nằm trên sàn nhưng bị tường bao kín. Kết quả là `UNSOLVABLE`. |
| `map04_ba_muc_tieu.json` | 10×10 / 3 | Ba mục tiêu và trạm tạo thành hình vuông trên sàn giá 1. BFS cho 16 bước, chi phí 16. |
| `map05_phi_ve_tram.json` | 8×8 / 2 | Hành lang có phí khác nhau, ô trạm giá 4. Phí trạm chỉ tính khi robot đi vào. Đường ít bước nhất có 8 bước, chi phí 22. |
| `map06_nam_muc_tieu.json` | 12×12 / 5 | Lưới có kệ chắn, nhiều mức giá và 5 mục tiêu. Replay phải xác nhận ghé đủ cả 5 rồi về trạm. |
| `map07_ucs_detour.json` | 8×8 / 3 | Một vòng đường cost 1 nối depot với cả ba mục tiêu; mọi ô còn lại cost 5. BFS chọn 20 bước, cost 68; UCS chọn 26 bước, cost 26. |
| `map08_ucs_four_targets.json` | 10×10 / 4 | Mê cung dạng nhánh với bốn mục tiêu ở cuối hành lang; robot phải quay lại các hành lang chung. Mọi ô đi được cost 1; BFS và UCS đều cho 36 bước, cost 36. |
| `map09_ucs_five_targets.json` | 12×12 / 5 | Năm mục tiêu, tường tạo các lối nối và terrain chia thành nhiều vùng cost 1–9. BFS cho 38 bước, cost 152; UCS chọn 56 bước, cost 104. |
