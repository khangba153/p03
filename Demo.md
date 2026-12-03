# Kịch bản thuyết trình và demo P03

**A · 5 phút.** Nêu nhiệm vụ, minh họa vì sao trạng thái cần mask, giải thích BFS/DFS và cách replay kiểm tra điểm cuối, bước đi và chi phí. Dùng lưới mẫu 8 bước, chi phí 8.

**B · 6 phút.** Giải thích ưu tiên chi phí g của UCS, f=g+h của A*, chứng minh MST là cận dưới. Đối chiếu h=0 với MST về số nút, rồi cache bật/tắt về thời gian tính heuristic. Dùng bảng và biểu đồ từ kết quả thật.

**Hai người · 4 phút (demo trực tiếp).** Mở sẵn GUI bằng `python main.py --gui`.

| Thời gian | Ca | Thao tác |
|---|---|---|
| 0:00–1:00 | map01, lưới 8×8 | Chạy BFS, bấm Route rồi Step/Play. Chỉ hai lần đổi mask và lần quay về depot. |
| 1:00–2:30 | map04, ô chi phí 9 | Chạy BFS (6 bước, cost 22), rồi UCS (10 bước, cost 10). Chỉ đường vòng và ô đắt. |
| 2:30–4:00 | map12, lưới 20×20 có 5 mục tiêu | Chạy A* h=0 và A* MST, so chi phí và số nút. Mở Search, bước qua trace rồi chuyển Route để phát lại lời giải. |

Dự phòng lệnh CLI nếu GUI không mở: `python main.py tests/maps/map04.json --algorithm ucs --trace`. Nếu cần minh họa vô nghiệm, chọn map08 và chỉ ô P bị tường bao quanh.

## Tập vấn đáp

- A: Hai trạng thái cùng vị trí tách ra khi nào? Vì sao bước cuối vào depot còn cộng giá? Đích có được tính expanded không? Replay bắt lỗi nào?
- B: Khi nào được dừng UCS? Dùng best_g làm gì? Nêu công thức h ở cả hai trường hợp. Cache theo mask lưu gì? Vì sao nó không đổi expanded?
- Cả hai: Tự chạy một lệnh, chỉ dòng số liệu tương ứng trong CSV, giải thích một phần việc mình đã trực tiếp kiểm tra.
