import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from .engine import load_map
from .runner import ALGORITHMS, run_search

GREEN = "#1b654d"
DARK = "#1d3029"
PAPER = "#f2f6f2"
CARD = "#ffffff"


# Giữ bản đồ, kết quả và vị trí phát lại đang hiện trên cửa sổ.
class RobotWindow:
    def __init__(self, root, map_file, algorithm, timeout, memory_mib):
        self.root = root
        self.timeout = timeout
        self.memory_mib = memory_mib
        self.map_name = tk.StringVar()
        self.algorithm = tk.StringVar(value=algorithm.upper())
        self.mode = tk.StringVar(value="search")
        self.status = tk.StringVar()
        self.summary = tk.StringVar()
        self.frame_info = tk.StringVar()
        self.detail_title = tk.StringVar()
        self.detail_columns = tk.StringVar()
        self.frame = -1
        self.timer = None
        self.trace = []
        self.result = None
        self.warehouse = None
        self.maps = {}

        root.title("P03 · Robot kho")
        height = min(720, max(590, root.winfo_screenheight() - 80))
        root.geometry(f"1010x{height}")
        root.minsize(780, 590)
        root.configure(bg=PAPER)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(3, weight=1)
        self.build_layout()

        maps_dir = Path(__file__).resolve().parents[1] / "tests"
        sample = maps_dir / "sample.json"
        self.maps[sample.name] = sample
        for path in sorted((maps_dir / "maps").glob("*.json")):
            self.maps[path.name] = path
        self.set_map(Path(map_file))

    # Tạo thanh chọn, bảng vẽ, khung kết quả và nút phát lại.
    def build_layout(self):
        title = tk.Label(self.root, text="P03 · Robot kho", anchor="w", bg=GREEN,
                         fg=CARD, padx=20, pady=12, font=("Segoe UI", 19, "bold"))
        title.grid(row=0, column=0, sticky="ew")
        toolbar = ttk.Frame(self.root)
        toolbar.grid(row=1, column=0, sticky="ew", padx=16, pady=10)
        ttk.Label(toolbar, text="Bản đồ").pack(side="left")
        self.map_picker = ttk.Combobox(toolbar, textvariable=self.map_name, state="readonly", width=27)
        self.map_picker.pack(side="left", padx=(6, 8))
        self.map_picker.bind("<<ComboboxSelected>>", self.select_map)
        ttk.Button(toolbar, text="Mở JSON…", command=self.open_map).pack(side="left", padx=(0, 12))
        ttk.Label(toolbar, text="Thuật toán").pack(side="left")
        names = [name.upper() for name in ALGORITHMS]
        algorithms = ttk.Combobox(toolbar, textvariable=self.algorithm, values=names,
                                  state="readonly", width=9)
        algorithms.pack(side="left", padx=6)
        algorithms.bind("<<ComboboxSelected>>", self.clear_result)
        ttk.Button(toolbar, text="Chạy", command=self.run).pack(side="left", padx=(4, 0))

        controls = ttk.Frame(self.root)
        controls.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 10))
        ttk.Radiobutton(controls, text="Tìm kiếm", variable=self.mode, value="search",
                        command=self.reset).pack(side="left")
        ttk.Radiobutton(controls, text="Đường đi", variable=self.mode, value="route",
                        command=self.reset).pack(side="left", padx=(4, 10))
        self.buttons = {}
        for label, command in (("Về đầu", self.reset), ("Từng bước", self.next_step),
                               ("Phát", self.play), ("Tạm dừng", self.pause)):
            button = ttk.Button(controls, text=label, command=command)
            button.pack(side="left", padx=(0, 5))
            self.buttons[label] = button

        content = ttk.Frame(self.root)
        content.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 8))
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(content, bg=CARD, highlightthickness=1, highlightbackground="#dce7df")
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.canvas.bind("<Configure>", self.draw)

        side = ttk.Frame(content, width=255)
        side.grid(row=0, column=1, sticky="ns")
        side.grid_propagate(False)
        ttk.Label(side, text="Kết quả", font=("Segoe UI", 15, "bold")).grid(row=0, column=0, sticky="w")
        self.status_label = tk.Label(side, textvariable=self.status, fg=GREEN,
                                     font=("Segoe UI", 14, "bold"), anchor="w", wraplength=245)
        self.status_label.grid(row=1, column=0, sticky="w", pady=(4, 2))
        ttk.Label(side, textvariable=self.summary, wraplength=245, justify="left").grid(
            row=2, column=0, sticky="w", pady=(0, 12))
        ttk.Label(side, textvariable=self.detail_title, font=("Segoe UI", 13, "bold")).grid(
            row=3, column=0, sticky="w")
        ttk.Label(side, textvariable=self.detail_columns, font=("Consolas", 10)).grid(
            row=4, column=0, sticky="w", pady=(4, 0))
        self.trace_box = tk.Listbox(side, height=7, width=27, selectmode="browse",
                                    bg=CARD, fg=DARK, font=("Consolas", 10))
        self.trace_box.grid(row=5, column=0, sticky="w", pady=(5, 9))
        ttk.Label(side, textvariable=self.frame_info, wraplength=245, justify="left").grid(
            row=6, column=0, sticky="w")

        legend = ttk.Label(self.root, text="D · Trạm    A, B… · Mục tiêu    ■ · Tường    Số · Giá ô    Xanh đậm · Ô đang xem")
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
            self.status.set("INVALID")
            self.status_label.configure(fg="#a42c2c")
            self.summary.set(str(error))
            return
        self.clear_result()

    # Bỏ kết quả cũ khi đổi bản đồ hoặc thuật toán.
    def clear_result(self, event=None):
        if event is not None and self.warehouse is None:
            return
        self.result = None
        self.trace = []
        self.status.set("Sẵn sàng")
        self.status_label.configure(fg=DARK)
        self.summary.set("Chọn thuật toán rồi bấm Chạy.")
        self.reset()

    # Chạy thuật toán được chọn và giữ lại các trạng thái đã mở rộng.
    def run(self):
        if self.warehouse is None:
            return
        self.pause()
        self.trace = []
        result = run_search(self.warehouse, self.algorithm.get().lower(),
                            self.timeout, self.memory_mib, self.trace)
        self.result = result
        self.status.set(result["status"])
        self.status_label.configure(fg=GREEN if result["status"] == "SOLVED" else "#a42c2c")
        lines = []
        if result["status"] == "SOLVED":
            lines.append(f"{len(result['actions'])} bước · Chi phí {result['total_cost']}")
        elif result["status"] == "REPLAY_ERROR":
            lines.append(result["message"])
        elif result["status"] == "UNSOLVABLE":
            lines.append("Không có đường hoàn thành.")
        elif result["status"] == "TIMEOUT":
            lines.append("Đã hết thời gian tìm đường.")
        elif result["status"] == "OUT_OF_MEMORY":
            lines.append("Đã chạm giới hạn bộ nhớ.")
        lines.append(f"Mở rộng {result['expanded']} · Sinh ra {result['generated']}")
        lines.append(f"Thời gian tìm đường: {result['elapsed_ms']:.3f} ms")
        lines.append(f"Bộ nhớ đỉnh: {result['peak_mib']:.6f} MiB")
        self.summary.set("\n".join(lines))
        self.mode.set("search")
        self.reset()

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

    # Chỉ bật những nút có thể dùng ở bước hiện tại.
    def update_buttons(self):
        frames = self.frames()
        playing = self.timer is not None
        has_next = self.frame + 1 < len(frames)
        can_reset = self.frame > (-1 if self.mode.get() == "search" else 0)
        enabled = {
            "Về đầu": bool(frames) and (can_reset or playing),
            "Từng bước": has_next and not playing,
            "Phát": has_next and not playing,
            "Tạm dừng": playing,
        }
        for label, button in self.buttons.items():
            button.configure(state="normal" if enabled[label] else "disabled")

    # Cho biết đang ở nút nào hoặc đi được bao nhiêu bước.
    def show_frame(self):
        self.trace_box.delete(0, tk.END)
        frames = self.frames()
        search = self.mode.get() == "search"
        self.detail_title.set("Vết tìm kiếm" if search else "Hành trình robot")
        self.detail_columns.set(" Nút   (hàng, cột)  Mask" if search else "Bước   (hàng, cột)  Giá ô")
        if search and self.frame >= 0 and frames:
            width = len(self.warehouse["targets"])
            for index in range(max(0, self.frame - 5), self.frame + 1):
                row, col, mask = frames[index]
                self.trace_box.insert(tk.END, f"{index + 1:>4}  ({row}, {col})  {mask:0{width}b}")
            self.trace_box.selection_set(tk.END)
            row, col, mask = frames[self.frame]
            self.frame_info.set(f"Nút {self.frame + 1}/{len(frames)} · Đang xét ({row}, {col})\n"
                                f"Mask: {mask:0{width}b}")
        elif not search and frames:
            cost = 0
            for row, col in frames[1:self.frame + 1]:
                cost += int(self.warehouse["terrain"][row][col])
            for index in range(max(0, self.frame - 5), self.frame + 1):
                row, col = frames[index]
                fee = 0 if index == 0 else int(self.warehouse["terrain"][row][col])
                self.trace_box.insert(tk.END, f"{index:>4}  ({row}, {col})  {fee}")
            self.trace_box.selection_set(tk.END)
            row, col = frames[self.frame]
            self.frame_info.set(f"Bước {self.frame}/{len(frames) - 1} · Robot ở ({row}, {col})\n"
                                f"Chi phí đã đi: {cost}")
        else:
            self.frame_info.set("Chưa phát trạng thái nào." if search
                                else "Chưa có đường đi đã kiểm chứng.")
        self.update_buttons()
        self.draw()

    # Vẽ tường, chi phí ô và vị trí đang được phát lại.
    def draw(self, event=None):
        canvas = self.canvas
        canvas.delete("all")
        if self.warehouse is None:
            return
        grid = self.warehouse["grid"]
        rows, cols = len(grid), len(grid[0])
        width, height = canvas.winfo_width(), canvas.winfo_height()
        size = max(1, min((width - 52) // cols, (height - 52) // rows, 70))
        left, top = (width - cols * size) // 2, (height - rows * size) // 2
        frames = self.frames()
        viewed = frames[:self.frame + 1]
        highlighted = {tuple(item[:2]) for item in viewed}
        current = tuple(viewed[-1][:2]) if viewed else None
        targets = [tuple(target) for target in self.warehouse["targets"]]
        depot = tuple(self.warehouse["depot"])
        labels = []
        route_mode = self.mode.get() == "route"
        for col in range(cols):
            canvas.create_text(left + col * size + size / 2, top - 12, text=col, fill=DARK)
        for row in range(rows):
            canvas.create_text(left - 12, top + row * size + size / 2, text=row, fill=DARK)
            for col in range(cols):
                position = (row, col)
                x, y = left + col * size, top + row * size
                value = self.warehouse["terrain"][row][col]
                fill = "#40534c" if grid[row][col] == "#" else "#f8faf7"
                label = ""
                if grid[row][col] != "#" and value != "1":
                    fill, label = "#f5dfb0", value
                if position in highlighted and value == "1":
                    fill = "#bde6d4"
                if position == depot:
                    fill, label = "#a5d5bd", "D"
                elif position in targets:
                    fill, label = "#f9d786", chr(ord("A") + targets.index(position))
                if position == current:
                    fill = GREEN
                    if not label:
                        label = "●"
                ink = CARD if position == current else DARK
                canvas.create_rectangle(x, y, x + size, y + size, fill=fill, outline="#dce7df")
                if label:
                    labels.append((x + size / 2, y + size / 2, label, ink, min(15, max(7, size // 3))))
                if label.isalpha() and value != "1" and size >= 30:
                    labels.append((x + size - 7, y + 8, value, ink, 8))
        if route_mode and len(viewed) > 1:
            line = []
            for row, col in viewed:
                line.extend((left + col * size + size / 2, top + row * size + size / 2))
            canvas.create_line(*line, fill="#5bb994", width=max(2, size // 11), joinstyle="round")
        for x, y, label, ink, font_size in labels:
            canvas.create_text(x, y, text=label, fill=ink,
                               font=("Segoe UI", font_size, "bold"))


# Mở cửa sổ ứng dụng từ lệnh python main.py --gui.
def launch(map_file, algorithm, timeout, memory_mib):
    root = tk.Tk()
    RobotWindow(root, map_file, algorithm, timeout, memory_mib)
    root.mainloop()
