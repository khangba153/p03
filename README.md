# P03 · Warehouse Robot Route Planner

Bản khởi đầu đọc và hiển thị bản đồ mẫu.

## Chạy lần đầu

Mở thư mục chứa `main.py` trong VS Code. Trong Terminal ở thư mục đó, chạy:

```powershell
python main.py
```

Nếu Windows không nhận lệnh `python`, thử `py -3 main.py`.

Kết quả gồm lưới 5×5, trạm gốc `[0, 0]`, hai điểm kiểm hàng `[[0, 2], [2, 2]]` và các hàng chi phí.

## Tệp khởi đầu

| Tệp | Mục đích |
|---|---|
| `main.py` | Chạy chương trình và in dữ liệu đã đọc. |
| `Source/engine.py` | Đọc JSON bằng thư viện chuẩn Python. |
| `tests/sample.json` | Bản đồ mẫu từ đề P03. |
| `requirements.txt` | Danh sách phụ thuộc. Bản khởi đầu dùng thư viện chuẩn. |

Trong dữ liệu, `grid` là lưới (`.` là sàn, `#` là tường), `terrain` là chi phí đi vào từng ô, `start` là vị trí đầu, `depot` là trạm gốc và `targets` là danh sách điểm kiểm hàng. Tọa độ viết theo `[hàng, cột]`, đếm từ 0.
