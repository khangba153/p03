# P03 · Warehouse Robot Route Planner

Chương trình đọc bản đồ, tìm đường bằng BFS hoặc DFS và kiểm chứng đường bằng replay.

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
```

Chương trình in `SOLVED`, chuỗi hướng đi, số bước và chi phí sau khi replay xác nhận đường hợp lệ. Nếu thuật toán trả `None`, chương trình in `UNSOLVABLE`.

## Tệp đang dùng

| Tệp | Mục đích |
|---|---|
| `main.py` | Đọc lệnh, hiển thị bản đồ hoặc kết quả tìm đường. |
| `Source/engine.py` | Đọc JSON, xử lý di chuyển và kiểm chứng đường bằng replay. |
| `Source/bfs.py`, `Source/dfs.py` | Hai thuật toán tìm đường. |
| `tests/sample.json` | Bản đồ mẫu từ đề P03. |
| `requirements.txt` | Danh sách phụ thuộc. Chương trình dùng thư viện chuẩn. |

Trong dữ liệu, `grid` là lưới (`.` là sàn, `#` là tường), `terrain` là chi phí đi vào từng ô, `start` là vị trí đầu, `depot` là trạm gốc và `targets` là danh sách điểm kiểm hàng. Tọa độ viết theo `[hàng, cột]`, đếm từ 0.
