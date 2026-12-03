"""Interactive map viewer with search and route playback."""
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .config import ALGORITHMS, DEFAULT_ALGORITHM
from .engine import Problem
from .search import solve

ROOT = Path(__file__).resolve().parents[1]


class Viewer:
    def __init__(self, root, path):
        self.root = root
        self.path = Path(path) if path else ROOT / "tests/maps/map01.json"
        self.result = None
        self.index = 0
        self.timer = None
        self.seen = set()
        self.algorithm = tk.StringVar(value=DEFAULT_ALGORITHM)
        self.mode = tk.StringVar(value="Search")
        self.map_name = tk.StringVar(value=self.path.stem)
        self.maps = {p.stem: p for p in sorted((ROOT / "tests/maps").glob("*.json"))}
        root.title("P03 · Warehouse Robot Route Planner")
        root.geometry("940x740")
        root.minsize(730, 570)
        header = ttk.Frame(root, padding=12)
        header.pack(fill="x")
        ttk.Label(header, text="Warehouse Robot Route Planner", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        controls = ttk.Frame(header)
        controls.pack(fill="x", pady=(10, 0))
        maps = ttk.Combobox(controls, textvariable=self.map_name, values=list(self.maps), state="readonly", width=14)
        maps.pack(side="left", padx=(0, 6))
        maps.bind("<<ComboboxSelected>>", lambda _: self.load(self.maps[self.map_name.get()]))
        ttk.Button(controls, text="Open JSON", command=self.open).pack(side="left", padx=(0, 10))
        ttk.Combobox(controls, textvariable=self.algorithm, values=ALGORITHMS, state="readonly", width=20).pack(side="left")
        ttk.Button(controls, text="Run", command=self.run).pack(side="left", padx=6)
        modes = ttk.Combobox(controls, textvariable=self.mode, values=("Search", "Route"), state="readonly", width=8)
        modes.pack(side="left", padx=(4, 6))
        modes.bind("<<ComboboxSelected>>", lambda _: self.reset())
        for label, handler in (("Step", self.step), ("Play", self.play), ("Pause", self.pause), ("Reset", self.reset)):
            ttk.Button(controls, text=label, command=handler, width=6).pack(side="left", padx=2)
        self.status = ttk.Label(header)
        self.status.pack(anchor="w", pady=(9, 0))
        self.canvas = tk.Canvas(root, bg="#111a29", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=12)
        self.canvas.bind("<Configure>", lambda _: self.draw())
        footer = ttk.Frame(root, padding=12)
        footer.pack(fill="x")
        self.detail = ttk.Label(footer)
        self.detail.pack(anchor="w")
        ttk.Label(footer, text="D depot    P target    numbers are entry costs    mint robot    blue explored or visited").pack(anchor="w")
        self.load(self.path)

    def open(self):
        path = filedialog.askopenfilename(filetypes=[("JSON map", "*.json")])
        if path:
            self.load(Path(path))

    def load(self, path):
        try:
            problem = Problem.load(path)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Invalid map", str(exc))
            return
        self.path, self.problem = path, problem
        self.map_name.set(path.stem)
        self.result = None
        self.status.configure(text=f"{path.name}  ·  {len(problem.targets)} targets")
        self.reset()

    def run(self):
        self.pause()
        self.result = solve(self.problem, self.algorithm.get(), record_trace=True)
        r = self.result
        self.status.configure(text=f"{r['algorithm']}  ·  {r['status']}  ·  Steps {r['path_length']}  ·  Cost {r['total_cost']}  ·  Expanded {r['expanded']}")
        self.reset()

    def frames(self):
        if not self.result:
            return []
        return self.result["trace"] if self.mode.get() == "Search" else self.result["route_states"]

    def pause(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None

    def reset(self):
        self.pause()
        self.index = 0
        self.seen.clear()
        self.draw()

    def step(self, amount=1):
        frames = self.frames()
        end = min(self.index + amount, len(frames))
        for item in frames[self.index:end]:
            state = item["state"] if self.mode.get() == "Search" else item
            self.seen.add(tuple(state[:2]))
        self.index = end
        self.draw()

    def play(self):
        self.pause()
        if self.index >= len(self.frames()):
            self.reset()
        self.tick()

    def tick(self):
        self.timer = None
        if self.index < len(self.frames()):
            speed = max(1, len(self.frames()) // 180) if self.mode.get() == "Search" else 1
            self.step(speed)
            self.timer = self.root.after(45 if self.mode.get() == "Search" else 140, self.tick)

    def draw(self):
        if not hasattr(self, "problem"):
            return
        canvas = self.canvas
        canvas.delete("all")
        rows, cols = len(self.problem.grid), len(self.problem.grid[0])
        tile = max(1, min((canvas.winfo_width()-30)/cols, (canvas.winfo_height()-24)/rows))
        left, top = (canvas.winfo_width()-cols*tile)/2, (canvas.winfo_height()-rows*tile)/2
        state = self.problem.start()
        label = f"{self.mode.get()}  {self.index}/{len(self.frames())}"
        if self.index:
            frame = self.frames()[self.index-1]
            if self.mode.get() == "Search":
                state = frame["state"]
                label += f"  ·  g={frame['g']}  ·  frontier={frame['frontier']}"
            else:
                state = frame
        label += f"  ·  position={state[:2]}  ·  mask={state[2]:0{len(self.problem.targets)}b}"
        self.detail.configure(text=label)
        for r, row in enumerate(self.problem.grid):
            for c, char in enumerate(row):
                x, y = left+c*tile, top+r*tile
                pos = (r, c)
                target = self.problem.bits.get(pos, 0)
                cost = self.problem.terrain[r][c]
                color = "#181b23" if char == "#" else "#e0a95e" if cost > 1 else "#dce6ed"
                caption = "" if char == "#" or cost == 1 else str(cost)
                if pos in self.seen:
                    color = "#78a8d2"
                if pos == self.problem.depot:
                    color, caption = "#e4c572", "D"
                if target:
                    color, caption = ("#8bc3b0" if state[2] & target else "#d6a1c7"), f"P{target.bit_length()}"
                if pos == tuple(state[:2]):
                    color = "#72e1b8"
                    caption = "R" + (" · " + caption if caption else "")
                canvas.create_rectangle(x, y, x+tile, y+tile, fill=color, outline="#253344")
                if caption and tile >= 13:
                    canvas.create_text(x+tile/2, y+tile/2, text=caption, fill="#112034",
                                       font=("Segoe UI", max(7, min(15, int(tile/4))), "bold"))


def launch(path=None):
    root = tk.Tk()
    Viewer(root, path)
    root.mainloop()
