# P03 · Bản đồ thực nghiệm

Manifest của bộ 12 bản đồ dùng để so sánh BFS, DFS, UCS và các biến thể A*. `sample.json` là ví dụ nhỏ để kiểm tra luồng cơ bản; `invalid_target.json` là dữ liệu đầu vào lỗi, cả hai không thuộc bộ 12 map thực nghiệm.

| ID | Kích thước | Targets | Tình huống | Kết quả kỳ vọng |
|---|---:|---:|---|---|
| map01 | 8×8 | 2 | Lối tắt ít bước nhưng terrain cost cao; có đường vòng rẻ hơn. | SOLVED; BFS ít bước hơn nhưng cost cao hơn UCS. |
| map02 | 8×8 | 2 | Vách chắn dọc buộc robot đi vòng qua lối nối. | SOLVED; kiểm tra tìm đường qua chướng ngại. |
| map03 | 8×8 | 2 | Một target nằm trong vùng bị tường bao kín. | UNSOLVABLE. |
| map04 | 10×10 | 3 | Không gian mở, terrain cost đồng nhất. | SOLVED; baseline nhiều target. |
| map05 | 8×8 | 2 | Hành lang hẹp, terrain khác nhau và depot có cost riêng. | SOLVED; kiểm tra phí khi đi vào depot. |
| map06 | 12×12 | 5 | Kệ chắn, nhiều vùng terrain và năm target. | SOLVED; kiểm tra state có visited mask lớn hơn. |
| map07 | 8×8 | 3 | Vòng chi phí thấp nối các target, khu vực còn lại đắt hơn. | SOLVED; BFS ngắn hơn, UCS rẻ hơn. |
| map08 | 10×10 | 4 | Các nhánh target dùng chung hành lang. | SOLVED; nhiều lần quay lại hành lang. |
| map09 | 12×12 | 5 | Nhiều vùng terrain cost 1–9 và các đoạn tường. | SOLVED; so sánh khoảng cách với tổng cost trên map lớn hơn. |
| map10 | 14×14 | 5 | Lưới mở, cost đồng nhất, target phân tán. | SOLVED; đo hiệu quả heuristic MST trên không gian mở. |
| map11 | 16×16 | 5 | Mê cung có vách dọc, các cửa nối lệch nhau và vùng terrain khác giá. | SOLVED; đo khi Manhattan bị giảm sức mạnh bởi tường. |
| map12 | 12×12 | 3 | Tường chia map thành hai khu không kết nối, một target ở khu đối diện. | UNSOLVABLE; ca vô nghiệm thứ hai. |

## Nhóm kịch bản

- **Tối ưu số bước và tối ưu cost:** map01, map07 và map11. Chúng tách biệt số bước với tổng terrain cost; map11 còn cho trường hợp BFS và UCS có cùng số bước nhưng cost khác nhau.
- **Tường và đường vòng:** map02, map03, map08, map11 và map12. Dùng để kiểm tra lối đi bắt buộc, hành lang chung và trạng thái không thể tới.
- **Cost đồng nhất:** map04, map08 và map10. Khi mọi bước đều cost 1, đường ít bước nhất cũng có tổng cost thấp nhất.
- **Hiệu quả heuristic A*:** so sánh A* h=0 và A* Manhattan + MST trên map10 với map11. Map10 mở, target phân tán; map11 có tường khiến Manhattan đánh giá thấp các đường vòng.
- **Cache MST:** so sánh `astar-mst` với `astar-mst-no-cache` trên cùng map. Cost và thứ tự mở rộng phải giữ nguyên; heuristic time và elapsed time có thể khác.
- **Tính đầy đủ:** map03 và map12 phải trả về `UNSOLVABLE` với mọi thuật toán.

## Kết quả tham chiếu cho map bổ sung

Các số expanded/generated bên dưới được kiểm thử cố định cho phiên bản thuật toán hiện tại. Thời gian chạy không cố định giữa các máy.

| Map | Thuật toán | Steps | Total cost | Expanded |
|---|---|---:|---:|---:|
| map10 | BFS / UCS / A* h=0 | 54 | 54 | 6.189 |
| map10 | A* Manhattan + MST | 54 | 54 | 769 |
| map10 | DFS | 240 | 240 | 389 |
| map11 | BFS | 148 | 298 | 6.184 |
| map11 | UCS / A* h=0 | 148 | 243 | 6.186 |
| map11 | A* Manhattan + MST | 148 | 243 | 5.192 |
| map11 | DFS | 182 | 451 | 579 |
| map12 | Tất cả thuật toán | — | — | UNSOLVABLE |

Không dùng riêng expanded để kết luận thuật toán tốt hơn: DFS có thể mở rộng ít trạng thái nhưng cho ra hành trình dài và đắt. Khi so sánh, phải nhìn đúng mục tiêu tối ưu, steps, total cost, expanded, generated và thời gian chạy.
