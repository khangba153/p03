# P03 · Kế hoạch triển khai của Khang và Thuần

**Khang là thành viên A. Thuần là thành viên B.** Mỗi người có 2 giờ/ngày từ 04 đến 09/12 và ngày 10/12 để dự phòng, hoàn thiện bản nộp. Hạn nộp 13/12/2026.

Repo có bản nền do AI hỗ trợ. Mỗi người rà và chạy phần mình nhận, sửa khi phát hiện vấn đề, lưu bằng chứng kiểm tra và ghi đóng góp thực tế. Slide triển khai sau khi chốt mã và số liệu.

## Khang · Engine, BFS/DFS và kiểm chứng

| Việc | Mô tả và yêu cầu | Kết quả bàn giao |
|---|---|---|
| **K1 · 04/12 · Engine và bản đồ mẫu** | Rà `Problem.load`, tọa độ từ 0, `start = depot`, chi phí ô đi vào và luật cập nhật mask. Chạy tay đường mẫu qua hai mục tiêu. | PR cập nhật engine nếu cần, bảng gồm vị trí/mask/cost, kết quả CLI **8 bước / cost 8**. |
| **K2 · 05/12 · BFS, DFS, replay** | Kiểm tra chống lặp theo toàn bộ state, cách truy vết và quy ước đếm. Thử replay đúng, đi xuyên tường và quay về sớm. Thử JSON sai. | Kết quả chạy BFS và DFS, bằng chứng ca lỗi bị từ chối, kiểm thử liên quan qua. Giải thích được vì sao BFS tối ưu bước. |
| **K3 · 06–07/12 · Sáu bản đồ và CLI** | Xác minh map01–06, gồm ba bản đồ trọng số map04–06. Ghi mục đích, kích thước, số target và kết quả dự kiến. Chạy map04 với BFS và UCS. Rà thông báo trạng thái và hướng dẫn chạy. | Sáu JSON đã rà, bảng mô tả test, lệnh tái lập, log map04 **BFS 6/22 và UCS 10/10** nếu giữ bản đồ hiện tại. |
| **K4 · 08–09/12 · Báo cáo và GUI** | Viết mô hình, BFS/DFS, replay và cách chạy. Kiểm tra GUI đổi bản đồ/thuật toán, Step/Play/Pause, Search và Route. Diễn tập giải thích mask và replay. | Phần báo cáo có bảng trace, checklist GUI đã chạy, ghi chú đóng góp và câu trả lời vấn đáp. |

Khang phụ trách `Source/engine.py`, `Source/uninformed.py`, `Source/gui.py`, `main.py`, README và map01–06.

## Thuần · UCS, A*, MST và benchmark

| Việc | Mô tả và yêu cầu | Kết quả bàn giao |
|---|---|---|
| **T1 · 04–05/12 · UCS và A* h=0** | Rà hàng đợi ưu tiên, best_g, bỏ bản ghi lỗi thời, kiểm tra goal khi lấy nút hợp lệ ra. Đối chiếu UCS với A* h=0 trên mẫu và ca trọng số. | PR cập nhật thuật toán nếu cần, log đối chiếu bằng số bước/cost/expanded và một trace giải thích thứ tự lấy nút. |
| **T2 · 06/12 · Heuristic MST** | Tính tay h cho một trạng thái. Rà Prim, trường hợp chưa ghé đủ điểm và trường hợp chỉ còn quay về depot. Kiểm tra cache theo mask và giải thích vì sao nó không đổi giá trị h. | Ví dụ tính h, bản nháp chứng minh cận dưới, kiểm thử cost khớp UCS và expanded khớp giữa bật/tắt cache. |
| **T3 · 06–07/12 · Sáu bản đồ và số liệu** | Xác minh map07–12, gồm hai vô nghiệm map07–08 và hai ca đường vòng map09–10. Chạy đủ 12 bản đồ trên cùng máy/cấu hình. Điều tra sai lệch chi phí trước khi chốt. | Sáu JSON đã rà, `benchmark.csv`, `solutions.json`, `environment.json` và bảng so sánh h=0 với MST, cache bật với tắt. |
| **T4 · 08–09/12 · Báo cáo và vấn đáp** | Viết giả mã UCS/A*, chứng minh heuristic, phương pháp đo và phân tích kết quả. Nêu rõ ca MST giảm nút nhưng chi phí tính heuristic có thể làm mất lợi thế thời gian. | Phần báo cáo và biểu đồ có nguồn số liệu, ghi chú đóng góp và câu trả lời vấn đáp. |

Thuần phụ trách `Source/weighted.py`, `Source/heuristic.py`, `bench.py`, `outputs/` và map07–12.

## Bàn giao chung · 09–10/12

- **Ngày 09/12:** clone hoặc giải nén bản sạch và chạy theo README. Demo map01, map04 và map12 trong 3–5 phút. Khang trình bày mô hình và replay, Thuần trình bày UCS/A* và số liệu. Tập cả bài 15 phút.
- **Ngày 10/12:** kiểm tra báo cáo, nguồn, phần mô tả hỗ trợ AI, tên/MSSV và đóng góp thực tế. Chốt demo và ZIP theo hai MSSV. Slide làm từ số liệu đã chốt, theo kế hoạch riêng.
- **Điều kiện nghiệm thu:** 12 bản đồ chính đạt quy cách, replay đúng, UCS và A* khớp chi phí trên ca cả hai hoàn thành, có ca BFS ít bước nhưng đắt hơn UCS, GUI phát lại được cả quá trình tìm kiếm và hành trình.

## File chung và cách ghép

| File | Cách dùng |
|---|---|
| [Source/config.py](Source/config.py) | Tên thuật toán, thứ tự di chuyển, giới hạn và số lần đo mặc định. CLI, GUI và benchmark dùng chung. |
| [Source/CONTRACT.md](Source/CONTRACT.md) | Hợp đồng trạng thái, bước đi, goal, replay và kết quả. Hai bạn cùng duyệt nếu cần đổi. |
| [Source/search.py](Source/search.py) và [Source/paths.py](Source/paths.py) | Điều phối thuật toán, đo chỉ số, dựng lại đường đi và xuất kết quả chung. |
| [tests/sample.json](tests/sample.json), [requirements.txt](requirements.txt) | Bản đồ để ghép và chạy thử cùng môi trường. |
| [.editorconfig](.editorconfig), [.gitignore](.gitignore) | Dùng chung UTF-8, thụt dòng Python 4 dấu cách và loại cache/môi trường ảo khỏi Git. |

Tạo nhánh theo task, ví dụ `khang/k2-replay` hoặc `thuan/t2-mst`. Mỗi PR ghi lệnh đã chạy, kết quả và tệp bàn giao. Người còn lại kiểm tra PR trước khi ghép. Chỉ lưu kết quả benchmark đã chốt vào nhánh chính. Không đưa danh sách lớp, điểm, thông tin đăng nhập hoặc tệp cá nhân vào repo.
