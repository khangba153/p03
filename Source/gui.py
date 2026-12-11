import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
from tkinter import font as tkfont

from .engine import load_map
from .runner import ALGORITHMS, run_search

GREEN = "#1b654d"
DARK = "#1d3029"
PAPER = "#f2f6f2"
CARD = "#ffffff"

ALGORITHM_LABELS = {
    "bfs": "BFS",
    "dfs": "DFS",
    "ucs": "UCS",
    "astar-zero": "A* (h = 0)",
    "astar-mst": "A* (Manhattan + MST)",
    "astar-mst-no-cache": "A* (MST, không cache)",
}
ALGORITHM_KEYS = {
    label: key for key, label in ALGORITHM_LABELS.items()
}

METRIC_LABELS = {
    "depth": "d",
    "g": "g",
    "h": "h",
    "f": "f",
}
METRIC_DESCRIPTIONS = {
    "depth": "d(s) – số bước từ depot đến trạng thái.",
    "g": "g(s) – chi phí đã đi từ depot đến trạng thái.",
    "h": "h(s) – ước lượng chi phí còn lại.",
    "f": "f(s) – giá trị ưu tiên, bằng g(s) + h(s).",
}

# Mỗi cột của khung trace là (độ rộng, căn lề); tiêu đề và dữ liệu dùng chung.
COORD_COLUMN = (10, "<")
METRIC_COLUMN = (6, ">")
ROUTE_COLUMNS = [(4, ">"), COORD_COLUMN, (4, ">"), (6, ">")]
ROUTE_HEADER = ["Bước", "(hàng,cột)", "Phí", "g"]


# Đổi số thực thành chuỗi gọn để không tràn độ rộng cột.
def format_value(value):
    if isinstance(value, float):
        return f"{value:g}"
    return str(value)


# Ghép các ô thành một dòng có độ rộng cố định theo khai báo cột.
def format_row(values, columns):
    return " ".join(
        f"{format_value(value):{align}{width}}"
        for value, (width, align) in zip(values, columns)
    )


# Giữ bản đồ, kết quả và vị trí phát lại đang hiện trên cửa sổ.
class RobotWindow:
    def __init__(self, root, map_file, algorithm, timeout, memory_mib):
        self.root = root
        self.timeout = timeout
        self.memory_mib = memory_mib
        self.map_name = tk.StringVar()
        self.algorithm = tk.StringVar(
            value=ALGORITHM_LABELS.get(algorithm, algorithm.upper())
        )
        self.active_algorithm = algorithm
        self.mode = tk.StringVar(value="search")
        self.status = tk.StringVar()
        self.summary = tk.StringVar()
        self.frame_info = tk.StringVar()
        self.detail_title = tk.StringVar()
        self.frame = -1
        self.timer = None
        self.trace = []
        self.trace_metrics = []
        self.result = None
        self.warehouse = None
        self.maps = {}
        self.result_queue = queue.Queue()
        self.is_searching = False
        self.poll_id = None
        self.search_thread = None

        # Font đơn cách của hệ thống, có trên mọi nền tảng, để các cột thẳng hàng.
        self.mono = tkfont.nametofont("TkFixedFont").copy()
        self.mono.configure(size=9)

        root.title("P03 · Robot kho")
        height = min(720, max(590, root.winfo_screenheight() - 80))
        root.geometry(f"1010x{height}")
        root.minsize(780, 590)
        root.configure(bg=PAPER)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(3, weight=1)
        self.build_layout()

        maps_dir = Path(__file__).resolve().parents[1] / "tests"
        sample = maps_dir / "sample.json"
        self.maps[sample.name] = sample
        for path in sorted((maps_dir / "maps").glob("*.json")):
            self.maps[path.name] = path
        self.set_map(Path(map_file))

    # Tạo thanh chọn, vùng bản đồ, kết quả và điều khiển phát lại.
    def build_layout(self):
        title = tk.Label(
            self.root, text="P03 · Robot kho", anchor="w",
            bg=GREEN, fg=CARD, padx=20, pady=12,
            font=("Segoe UI", 19, "bold")
        )
        title.grid(row=0, column=0, sticky="ew")

        toolbar = ttk.Frame(self.root)
        toolbar.grid(row=1, column=0, sticky="ew", padx=16, pady=10)

        ttk.Label(toolbar, text="Bản đồ").pack(side="left")
        self.map_picker = ttk.Combobox(
            toolbar, textvariable=self.map_name, state="readonly", width=27
        )
        self.map_picker.pack(side="left", padx=(6, 8))
        self.map_picker.bind("<<ComboboxSelected>>", self.select_map)

        self.open_button = ttk.Button(
            toolbar, text="Mở JSON…", command=self.open_map
        )
        self.open_button.pack(side="left", padx=(0, 12))

        ttk.Label(toolbar, text="Thuật toán").pack(side="left")
        names = [ALGORITHM_LABELS.get(name, name.upper()) for name in ALGORITHMS]
        self.algorithm_picker = ttk.Combobox(
            toolbar, textvariable=self.algorithm, values=names,
            state="readonly", width=25
        )
        self.algorithm_picker.pack(side="left", padx=6)
        self.algorithm_picker.bind("<<ComboboxSelected>>", self.clear_result)

        self.run_button = ttk.Button(toolbar, text="Chạy", command=self.run)
        self.run_button.pack(side="left", padx=(4, 0))

        controls = ttk.Frame(self.root)
        controls.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 10))

        self.search_mode_button = ttk.Radiobutton(
            controls, text="Thứ tự mở rộng", variable=self.mode,
            value="search", command=self.reset
        )
        self.search_mode_button.pack(side="left")

        self.route_mode_button = ttk.Radiobutton(
            controls, text="Hành trình tìm được", variable=self.mode,
            value="route", command=self.reset
        )
        self.route_mode_button.pack(side="left", padx=(4, 10))

        self.buttons = {}
        for label, command in (
            ("Về đầu", self.reset),
            ("Từng bước", self.next_step),
            ("Phát", self.play),
            ("Tạm dừng phát", self.pause),
        ):
            button = ttk.Button(controls, text=label, command=command)
            button.pack(side="left", padx=(0, 5))
            self.buttons[label] = button

        content = ttk.Frame(self.root)
        content.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 8))
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            content, bg=CARD, highlightthickness=1,
            highlightbackground="#dce7df"
        )
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.canvas.bind("<Configure>", self.draw)

        side = ttk.Frame(content, width=330)
        side.grid(row=0, column=1, sticky="ns")
        side.grid_propagate(False)

        ttk.Label(
            side, text="Kết quả", font=("Segoe UI", 15, "bold")
        ).grid(row=0, column=0, sticky="w")

        self.status_label = tk.Label(
            side, textvariable=self.status, fg=GREEN,
            font=("Segoe UI", 13, "bold"), anchor="w", wraplength=320,
            justify="left"
        )
        self.status_label.grid(row=1, column=0, sticky="w", pady=(4, 3))

        ttk.Label(
            side, textvariable=self.summary, wraplength=260,
            justify="left"
        ).grid(row=2, column=0, sticky="w", pady=(0, 12))

        ttk.Label(
            side, textvariable=self.detail_title,
            font=("Segoe UI", 12, "bold"), wraplength=260
        ).grid(row=3, column=0, sticky="w")

        # Dòng 0 của Listbox là tiêu đề cột, 6 dòng sau là trạng thái gần nhất.
        self.trace_box = tk.Listbox(
            side, height=7, width=46, selectmode="browse",
            bg=CARD, fg=DARK, font=self.mono
        )
        self.trace_box.grid(row=4, column=0, sticky="w", pady=(5, 9))

        ttk.Label(
            side, textvariable=self.frame_info, wraplength=260,
            justify="left"
        ).grid(row=5, column=0, sticky="w")

        legend = ttk.Label(
            self.root,
            text=(
                "D · Trạm    A–H · Mục tiêu    Ô tối · Tường    "
                "Số 1–9 · Chi phí đi vào ô    "
                "Xanh nhạt · Đã xuất hiện trong phần phát    "
                "Chấm trắng · Vị trí robot"
            ),
            wraplength=980, justify="left"
        )
        legend.grid(row=4, column=0, sticky="w", padx=20, pady=(0, 10))

    # Đổi sang bản đồ đã chọn trong danh sách.
    def select_map(self, event=None):
        self.set_map(self.maps[self.map_name.get()])

    # Cho phép chọn thêm bản đồ JSON ngoài bộ có sẵn.
    def open_map(self):
        filename = filedialog.askopenfilename(filetypes=[("Bản đồ JSON", "*.json")])
        if filename:
            self.set_map(Path(filename))

    # Đọc và hiển thị bản đồ mới, hoặc in lỗi dữ liệu.
    def set_map(self, path):
        self.maps[path.name] = path
        self.map_picker.configure(values=list(self.maps))
        self.map_name.set(path.name)
        self.warehouse = None
        try:
            self.warehouse = load_map(path)
        except (ValueError, OSError) as error:
            self.clear_result()
            self.status.set("Bản đồ không hợp lệ (INVALID)")
            self.status_label.configure(fg="#a42c2c")
            self.summary.set(str(error))
            return
        self.clear_result()

    # Bỏ kết quả cũ khi đổi bản đồ hoặc thuật toán.
    def clear_result(self, event=None):
        if self.is_searching:
            return
        if event is not None and self.warehouse is None:
            return

        self.pause()
        self.result = None
        self.trace = []
        self.trace_metrics = []
        self.active_algorithm = ALGORITHM_KEYS.get(
            self.algorithm.get(), self.algorithm.get().lower()
        )
        self.mode.set("search")
        self.status.set("Sẵn sàng")
        self.status_label.configure(fg=DARK)
        self.summary.set("Chọn thuật toán rồi bấm Chạy.")
        self.frame = -1
        self.show_frame()

    # Chạy tìm kiếm ở luồng nền để cửa sổ vẫn tiếp tục phản hồi.
    def run(self):
        if self.warehouse is None or self.is_searching:
            return

        self.pause()
        self.result = None
        self.trace = []
        self.trace_metrics = []
        self.mode.set("search")
        self.frame = -1
        self.is_searching = True

        algorithm = ALGORITHM_KEYS.get(
            self.algorithm.get(), self.algorithm.get().lower()
        )
        self.active_algorithm = algorithm
        warehouse = self.warehouse
        # Thuật toán ghi vào hai list này cùng lúc, mỗi lần lấy một state ra mở rộng.
        trace = self.trace
        trace_metrics = self.trace_metrics

        self.status.set("Đang tìm kiếm…")
        self.status_label.configure(fg="#8a641d")
        self.summary.set(
            f"Thuật toán {ALGORITHM_LABELS.get(algorithm, algorithm)} "
            "đang chạy ở luồng nền. "
            "Cửa sổ vẫn có thể phản hồi; lựa chọn bản đồ và thuật toán "
            "được khóa cho đến khi tìm kiếm kết thúc."
        )
        self.show_frame()
        self._set_search_controls(True)

        def search_worker():
            try:
                result = run_search(
                    warehouse, algorithm, self.timeout,
                    self.memory_mib, trace, trace_metrics
                )
            except Exception as error:
                result = {
                    "status": "ERROR",
                    "message": f"{type(error).__name__}: {error}",
                    "expanded": 0,
                    "generated": 0,
                    "elapsed_ms": 0.0,
                    "peak_mib": 0.0,
                    "actions": None,
                    "coordinates": [],
                    "total_cost": None,
                }
            self.result_queue.put(result)

        self.search_thread = threading.Thread(
            target=search_worker,
            name="p03-search",
            daemon=True
        )
        self.search_thread.start()
        self.poll_id = self.root.after(80, self._poll_search_result)

    # Chỉ luồng Tkinter cập nhật widget sau khi worker trả kết quả.
    def _poll_search_result(self):
        self.poll_id = None
        if not self.is_searching:
            return

        try:
            result = self.result_queue.get_nowait()
        except queue.Empty:
            self.poll_id = self.root.after(80, self._poll_search_result)
            return

        self.is_searching = False
        self.search_thread = None
        self._set_search_controls(False)
        self.finish_search(result)

    # Khóa các thao tác có thể làm thay đổi dữ liệu trong lúc tìm kiếm.
    def _set_search_controls(self, searching):
        state = "disabled" if searching else "normal"
        self.map_picker.configure(state="disabled" if searching else "readonly")
        self.open_button.configure(state=state)
        self.algorithm_picker.configure(state="disabled" if searching else "readonly")
        self.run_button.configure(state=state)
        self.update_buttons()

    # Hiển thị kết quả, ưu tiên hành trình đã được replay xác nhận.
    def finish_search(self, result):
        self.result = result
        # Nếu runner trả metric trong result thay vì ghi vào list, vẫn nhận.
        if not self.trace_metrics:
            self.trace_metrics = result.get("trace_metrics", [])
        self.active_algorithm = result.get("algorithm", self.active_algorithm)
        status = result.get("status", "ERROR")
        status_text = {
            "SOLVED": "Đã tìm thấy lời giải (SOLVED)",
            "UNSOLVABLE": "Không tìm thấy lời giải (UNSOLVABLE)",
            "TIMEOUT": "Hết thời gian tìm kiếm (TIMEOUT)",
            "OUT_OF_MEMORY": "Đã chạm giới hạn bộ nhớ (OUT_OF_MEMORY)",
            "REPLAY_ERROR": "Lời giải không vượt qua kiểm chứng (REPLAY_ERROR)",
            "ERROR": "Có lỗi khi chạy thuật toán (ERROR)",
        }
        self.status.set(status_text.get(status, status))
        self.status_label.configure(
            fg=GREEN if status == "SOLVED"
            else "#8a641d" if status in ("TIMEOUT", "OUT_OF_MEMORY")
            else "#a42c2c"
        )

        lines = []
        if status == "SOLVED":
            lines.append(
                f"Hành trình: {len(result['actions'])} bước"
                f" · Tổng chi phí: {result['total_cost']}"
            )
        elif status in ("UNSOLVABLE", "REPLAY_ERROR", "ERROR"):
            lines.append(result.get("message", "Không có mô tả lỗi."))

        lines.extend([
            f"Mở rộng: {result.get('expanded', 0)} trạng thái "
            "(đã lấy ra để xét các bước tiếp theo).",
            f"Sinh ra: {result.get('generated', 0)} bước hợp lệ "
            "(có thể dẫn đến trạng thái đã gặp).",
            f"Thời gian tìm kiếm: {result.get('elapsed_ms', 0.0):.3f} ms.",
            f"Bộ nhớ đỉnh: {result.get('peak_mib', 0.0):.6f} MiB.",
        ])
        if self.active_algorithm.startswith("astar"):
            lines.append(
                f"Thời gian tính heuristic: "
                f"{result.get('heuristic_ms', 0.0):.3f} ms."
            )
        if self.active_algorithm == "astar-mst":
            lines.append(
                f"MST cache: {result.get('mst_cache_hits', 0)} hits · "
                f"{result.get('mst_cache_misses', 0)} misses."
            )
        elif self.active_algorithm == "astar-mst-no-cache":
            lines.append("MST cache: đã tắt (baseline không cache).")

        self.summary.set("\n".join(lines))

        if status == "SOLVED":
            self.mode.set("route")
            self.frame = 0
        else:
            self.mode.set("search")
            self.frame = -1

        self.show_frame()

    # Dọn lịch phát và đóng cửa sổ; worker là daemon nên không chặn thoát.
    def close(self):
        self.pause()
        if self.poll_id is not None:
            self.root.after_cancel(self.poll_id)
            self.poll_id = None
        self.root.destroy()

    # Lấy danh sách trạng thái tìm kiếm hoặc tọa độ của đường đã kiểm chứng.
    def frames(self):
        if self.mode.get() == "search":
            return self.trace
        if self.result is not None and self.result["status"] == "SOLVED":
            return self.result["coordinates"]
        return []

    # Quay về đầu phần phát đang chọn.
    def reset(self):
        self.pause()
        self.frame = -1 if self.mode.get() == "search" else 0
        self.show_frame()

    # Hiện thêm một nút mở rộng hoặc một bước robot đi.
    def next_step(self):
        if self.frame + 1 < len(self.frames()):
            self.frame += 1
            self.show_frame()

    # Phát tự động, mỗi lần hẹn chỉ tiến một bước.
    def play(self):
        if self.timer is not None or self.frame + 1 >= len(self.frames()):
            self.update_buttons()
            return
        self.timer = self.root.after(160, self.tick)
        self.update_buttons()

    # Tiến một bước rồi hẹn bước kế tiếp nếu còn.
    def tick(self):
        self.timer = None
        self.next_step()
        self.play()

    # Hủy bước đã hẹn để tạm dừng.
    def pause(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
            self.update_buttons()

    # Chỉ bật các nút phù hợp với chế độ và trạng thái hiện tại.
    def update_buttons(self):
        if self.is_searching:
            for button in self.buttons.values():
                button.configure(state="disabled")
            self.search_mode_button.configure(state="disabled")
            self.route_mode_button.configure(state="disabled")
            return

        frames = self.frames()
        playing = self.timer is not None
        has_next = self.frame + 1 < len(frames)
        can_reset = self.frame > (-1 if self.mode.get() == "search" else 0)

        enabled = {
            "Về đầu": bool(frames) and (can_reset or playing),
            "Từng bước": has_next and not playing,
            "Phát": has_next and not playing,
            "Tạm dừng phát": playing,
        }
        for label, button in self.buttons.items():
            button.configure(
                state="normal" if enabled[label] else "disabled"
            )

        self.search_mode_button.configure(state="normal")
        has_route = (
            self.result is not None
            and self.result.get("status") == "SOLVED"
        )
        self.route_mode_button.configure(
            state="normal" if has_route else "disabled"
        )

    # Lấy tên các metric từ dòng metric đầu tiên không rỗng.
    def metric_fields(self):
        for metrics in self.trace_metrics:
            if metrics:
                return tuple(metrics.keys())
        return ()

    # Hiển thị trace theo metric mà thuật toán đã ghi nhận.
    def show_frame(self):
        self.trace_box.delete(0, tk.END)
        frames = self.frames()
        search = self.mode.get() == "search"
        mask_width = (
            len(self.warehouse["targets"]) if self.warehouse is not None else 0
        )

        # Khai báo cột một lần, dùng cho cả tiêu đề lẫn dữ liệu.
        if search:
            self.detail_title.set("Thứ tự mở rộng · Không phải hành trình")
            fields = self.metric_fields()
            columns = (
                [(4, ">"), COORD_COLUMN, (max(4, mask_width), "<")]
                + [METRIC_COLUMN] * len(fields)
            )
            header = (
                ["STT", "(hàng,cột)", "Mask"]
                + [METRIC_LABELS.get(name, name) for name in fields]
            )
        else:
            self.detail_title.set("Hành trình tìm được · Đã kiểm chứng")
            fields = ()
            columns = ROUTE_COLUMNS
            header = ROUTE_HEADER

        self.trace_box.insert(tk.END, format_row(header, columns))
        self.trace_box.itemconfig(0, fg=GREEN)

        if search and self.frame >= 0 and frames:
            first_visible = max(0, self.frame - 5)
            for index in range(first_visible, self.frame + 1):
                row, col, mask = frames[index]
                metrics = (
                    self.trace_metrics[index]
                    if index < len(self.trace_metrics) else {}
                )
                values = (
                    [index + 1, f"({row},{col})", f"{mask:0{mask_width}b}"]
                    + [metrics.get(name, "-") for name in fields]
                )
                self.trace_box.insert(tk.END, format_row(values, columns))
            self.trace_box.selection_set(tk.END)

            row, col, mask = frames[self.frame]
            bit_mapping = ", ".join(
                f"{chr(ord('A') + index)}=bit {index}"
                for index in range(mask_width)
            )
            details = (
                f"Mask: {mask:0{mask_width}b}. {bit_mapping}; "
                "bit có giá trị 1 nghĩa là đã ghé mục tiêu."
            )
            metrics = (
                self.trace_metrics[self.frame]
                if self.frame < len(self.trace_metrics) else {}
            )
            for name, value in metrics.items():
                description = METRIC_DESCRIPTIONS.get(name)
                if description is not None:
                    details += (
                        f"\n{description} Giá trị: {format_value(value)}."
                    )
            self.frame_info.set(
                f"Trạng thái {self.frame + 1}/{len(frames)}. "
                "Danh sách chỉ hiển thị tối đa 6 trạng thái gần nhất.\n"
                + details
            )
        elif not search and frames:
            route_fees = [0]
            route_costs = [0]
            for row, col in frames[1:]:
                fee = int(self.warehouse["terrain"][row][col])
                route_fees.append(fee)
                route_costs.append(route_costs[-1] + fee)

            for index in range(max(0, self.frame - 5), self.frame + 1):
                row, col = frames[index]
                values = [
                    index, f"({row},{col})",
                    route_fees[index], route_costs[index]
                ]
                self.trace_box.insert(tk.END, format_row(values, columns))
            self.trace_box.selection_set(tk.END)

            row, col = frames[self.frame]
            self.frame_info.set(
                f"Bước {self.frame}/{len(frames) - 1}. "
                f"Robot ở ({row}, {col}).\n"
                f"Phí bước này: {route_fees[self.frame]}.\n"
                f"Chi phí tích lũy g: {route_costs[self.frame]}."
            )
        elif search:
            self.frame_info.set(
                "Chưa có trạng thái được phát. "
                "Bấm Từng bước hoặc Phát để xem thứ tự mở rộng."
            )
        else:
            self.frame_info.set(
                "Chỉ có hành trình khi thuật toán tìm được lời giải "
                "và replay xác nhận đường đi hợp lệ."
            )

        self.update_buttons()
        self.draw()

    def draw(self, event=None):
        canvas = self.canvas
        canvas.delete("all")
        if self.warehouse is None:
            return

        grid = self.warehouse["grid"]
        rows, cols = len(grid), len(grid[0])
        width, height = canvas.winfo_width(), canvas.winfo_height()
        size = max(
            1, min((width - 52) // cols, (height - 52) // rows, 70)
        )
        left = (width - cols * size) // 2
        top = (height - rows * size) // 2

        frames = self.frames()
        viewed = frames[:self.frame + 1]
        highlighted = {tuple(item[:2]) for item in viewed}
        current = tuple(viewed[-1][:2]) if viewed else None
        targets = [tuple(target) for target in self.warehouse["targets"]]
        depot = tuple(self.warehouse["depot"])
        route_mode = self.mode.get() == "route"
        labels = []
        markers = []

        for col in range(cols):
            canvas.create_text(
                left + col * size + size / 2, top - 12,
                text=col, fill=DARK
            )

        for row in range(rows):
            canvas.create_text(
                left - 12, top + row * size + size / 2,
                text=row, fill=DARK
            )

            for col in range(cols):
                position = (row, col)
                x = left + col * size
                y = top + row * size
                cell = grid[row][col]
                value = self.warehouse["terrain"][row][col]
                is_current = position == current

                if cell == "#":
                    fill = "#40534c"
                else:
                    fill = "#f5dfb0" if value != "1" else "#f8faf7"
                    if position in highlighted:
                        fill = "#bde6d4"
                    if position == depot:
                        fill = "#a5d5bd"
                    elif position in targets:
                        fill = "#f9d786"
                    if is_current:
                        fill = GREEN

                canvas.create_rectangle(
                    x, y, x + size, y + size,
                    fill=fill,
                    outline="#dce7df",
                    width=3 if is_current else 1
                )

                if cell == "#":
                    continue

                symbol = None
                if position == depot:
                    symbol = "D"
                elif position in targets:
                    symbol = chr(ord("A") + targets.index(position))
                ink = CARD if is_current else DARK

                if symbol is None:
                    labels.append((
                        x + size / 2, y + size / 2, value, ink, None,
                        ("Segoe UI", max(8, min(15, size // 3)), "bold")
                    ))
                else:
                    labels.append((
                        x + size / 2, y + size / 2, symbol, ink, None,
                        ("Segoe UI", max(9, min(16, size // 3)), "bold")
                    ))
                    labels.append((
                        x + size - 5, y + 4, value, ink, "ne",
                        ("Segoe UI", max(7, min(10, size // 5)))
                    ))

                if is_current:
                    dot_size = max(4, min(7, size // 5))
                    markers.append((
                        x + size - dot_size - 3,
                        y + size - dot_size - 3,
                        x + size - 3,
                        y + size - 3
                    ))

        if route_mode and len(viewed) > 1:
            line = []
            for row, col in viewed:
                line.extend((
                    left + col * size + size / 2,
                    top + row * size + size / 2
                ))
            canvas.create_line(
                *line, fill="#5bb994",
                width=max(2, size // 11), joinstyle="round"
            )

        # Vẽ nhãn sau đường nối để đường hành trình không che chi phí ô.
        for x, y, label, ink, anchor, font in labels:
            canvas.create_text(
                x, y, text=label, fill=ink, font=font, anchor=anchor
            )

        for x1, y1, x2, y2 in markers:
            canvas.create_oval(
                x1, y1, x2, y2, fill=CARD, outline=CARD
            )


# Mở cửa sổ ứng dụng từ lệnh python main.py --gui.
def launch(map_file, algorithm, timeout, memory_mib):
    root = tk.Tk()
    RobotWindow(root, map_file, algorithm, timeout, memory_mib)
    root.mainloop()
