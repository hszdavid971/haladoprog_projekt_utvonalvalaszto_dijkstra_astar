import heapq
import tkinter as tk
from tkinter import messagebox


GRID_SIZE = 19
CELL_SIZE = 28

COLOR_EMPTY = "#ffffff"
COLOR_OBSTACLE = "#333333"
COLOR_START = "#2ecc71"
COLOR_END = "#e74c3c"
COLOR_EXPLORED = "#9b59b6"
COLOR_PATH = "#f1c40f"
COLOR_GRID = "#dcdcdc"


class Node:
    def __init__(self, position, parent=None, g=0, h=0):
        self.position = position
        self.parent = parent
        self.children = []
        self.g = g
        self.h = h
        self.f = g + h

    def add_child(self, child_node):
        child_node.parent = self
        self.children.append(child_node)

    def __lt__(self, other):
        return self.f < other.f


class PathfindingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Projektfeladat: 24, A* algoritmus")
        self.root.resizable(False, False)

        self.mode = tk.StringVar(value="obstacle")
        self.grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.start_pos = (3, 3)
        self.end_pos = (15, 15)
        self.grid[3][3] = 2
        self.grid[15][15] = 3

        self.is_dragging = False
        self.last_dragged = None
        self.anim_job = None

        self._build_menu()
        self._build_toolbar()
        self._build_canvas()
        self.redraw_grid()

    def _build_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="A* futtatása", command=self.start_astar)
        file_menu.add_command(label="Útvonal törlése", command=self.clear_search_marks)
        file_menu.add_command(label="Pálya törlése", command=self.clear_grid)
        file_menu.add_separator()
        file_menu.add_command(label="Kilépés", command=self.root.quit)
        menubar.add_cascade(label="Fájl", menu=file_menu)

        draw_menu = tk.Menu(menubar, tearoff=0)
        draw_menu.add_radiobutton(label="Akadály rajzolása", variable=self.mode, value="obstacle")
        draw_menu.add_radiobutton(label="A pont (Start) lerakása", variable=self.mode, value="start")
        draw_menu.add_radiobutton(label="B pont (Cél) lerakása", variable=self.mode, value="end")
        draw_menu.add_radiobutton(label="Radír", variable=self.mode, value="erase")
        menubar.add_cascade(label="Rajzolás", menu=draw_menu)

        self.root.config(menu=menubar)

    def _build_toolbar(self):
        header = tk.Frame(self.root, padx=10, pady=8)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="Projektfeladat: 24, A* algoritmus",
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor=tk.W)
        tk.Label(
            header,
            text="Készítők: Börönte István (YA6TJF) & Hevér Szabó Dávid (LJBNP8)",
            font=("Segoe UI", 9),
            fg="#555555",
        ).pack(anchor=tk.W)

        mode_bar = tk.Frame(self.root, padx=10, pady=4)
        mode_bar.pack(fill=tk.X)

        modes = [
            ("Akadály", "obstacle"),
            ("A pont (Start)", "start"),
            ("B pont (Cél)", "end"),
            ("Radír", "erase"),
        ]
        for text, val in modes:
            tk.Radiobutton(
                mode_bar,
                text=text,
                variable=self.mode,
                value=val,
                indicatoron=0,
                padx=10,
                pady=4,
            ).pack(side=tk.LEFT, padx=(0, 6))

        action_bar = tk.Frame(self.root, padx=10, pady=4)
        action_bar.pack(fill=tk.X)

        tk.Button(action_bar, text="A* futtatása", command=self.start_astar, padx=10, pady=4).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        tk.Button(
            action_bar, text="Útvonal törlése", command=self.clear_search_marks, padx=10, pady=4
        ).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(action_bar, text="Pálya törlése", command=self.clear_grid, padx=10, pady=4).pack(
            side=tk.LEFT
        )

        self.status_var = tk.StringVar(
            value="Kész. Rajzolj A/B pontot és akadályokat, majd indítsd az A* keresést."
        )
        tk.Label(self.root, textvariable=self.status_var, padx=10, pady=4, fg="#333333").pack(
            anchor=tk.W
        )

    def _build_canvas(self):
        size_px = GRID_SIZE * CELL_SIZE
        self.canvas = tk.Canvas(
            self.root,
            width=size_px,
            height=size_px,
            bg=COLOR_EMPTY,
            highlightthickness=2,
            highlightbackground="#444444",
        )
        self.canvas.pack(padx=10, pady=(0, 10))

        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

    def _stop_animation(self):
        if self.anim_job is not None:
            self.root.after_cancel(self.anim_job)
            self.anim_job = None

    def clear_search_marks(self):
        self._stop_animation()
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self.grid[r][c] in (4, 5):
                    self.grid[r][c] = 0
        self.redraw_grid()
        self.status_var.set("Keresési jelölések törölve.")

    def clear_grid(self):
        self._stop_animation()
        self.grid = [[0 for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.start_pos = None
        self.end_pos = None
        self.redraw_grid()
        self.status_var.set("Pálya törölve. Helyezd el az A és B pontot.")

    def _coords_from_event(self, event):
        c = event.x // CELL_SIZE
        r = event.y // CELL_SIZE
        if 0 <= r < GRID_SIZE and 0 <= c < GRID_SIZE:
            return r, c
        return None

    def on_mouse_down(self, event):
        pos = self._coords_from_event(event)
        if pos is None:
            return
        self._stop_animation()
        self.is_dragging = True
        self.last_dragged = pos
        self._apply_edit(pos[0], pos[1])

    def on_mouse_move(self, event):
        if not self.is_dragging:
            return
        pos = self._coords_from_event(event)
        if pos is None or pos == self.last_dragged:
            return
        self.last_dragged = pos
        self._apply_edit(pos[0], pos[1])

    def on_mouse_up(self, _event):
        self.is_dragging = False
        self.last_dragged = None

    def _apply_edit(self, r, c):
        self.clear_search_marks()
        current_mode = self.mode.get()
        current_val = self.grid[r][c]

        if current_mode == "start":
            if current_val == 3:
                self.end_pos = None
            if self.start_pos is not None:
                sr, sc = self.start_pos
                if self.grid[sr][sc] == 2:
                    self.grid[sr][sc] = 0
            self.grid[r][c] = 2
            self.start_pos = (r, c)
            self.status_var.set(f"A pont (Start) elhelyezve: ({r}, {c})")

        elif current_mode == "end":
            if current_val == 2:
                self.start_pos = None
            if self.end_pos is not None:
                er, ec = self.end_pos
                if self.grid[er][ec] == 3:
                    self.grid[er][ec] = 0
            self.grid[r][c] = 3
            self.end_pos = (r, c)
            self.status_var.set(f"B pont (Cél) elhelyezve: ({r}, {c})")

        elif current_mode == "obstacle":
            if current_val == 2:
                self.start_pos = None
            elif current_val == 3:
                self.end_pos = None
            self.grid[r][c] = 1

        elif current_mode == "erase":
            if current_val == 2:
                self.start_pos = None
            elif current_val == 3:
                self.end_pos = None
            self.grid[r][c] = 0

        self.redraw_grid()

    def redraw_grid(self):
        self.canvas.delete("all")
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x1 = c * CELL_SIZE
                y1 = r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                val = self.grid[r][c]
                if val == 1:
                    fill = COLOR_OBSTACLE
                elif val == 2:
                    fill = COLOR_START
                elif val == 3:
                    fill = COLOR_END
                elif val == 4:
                    fill = COLOR_PATH
                elif val == 5:
                    fill = COLOR_EXPLORED
                else:
                    fill = COLOR_EMPTY

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=COLOR_GRID)

                if val == 2:
                    self.canvas.create_text(
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        text="A",
                        fill="#ffffff",
                        font=("Segoe UI", 11, "bold"),
                    )
                elif val == 3:
                    self.canvas.create_text(
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        text="B",
                        fill="#ffffff",
                        font=("Segoe UI", 11, "bold"),
                    )

    @staticmethod
    def get_manhattan_distance(p1, p2):
        return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

    def generate_children(self, parent_node, end_pos):
        moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for dr, dc in moves:
            nr = parent_node.position[0] + dr
            nc = parent_node.position[1] + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if self.grid[nr][nc] != 1:
                    g_cost = parent_node.g + 1
                    h_cost = self.get_manhattan_distance((nr, nc), end_pos)
                    child = Node((nr, nc), parent=parent_node, g=g_cost, h=h_cost)
                    parent_node.add_child(child)
        return parent_node.children

    def start_astar(self):
        self.clear_search_marks()
        if self.start_pos is None or self.end_pos is None:
            messagebox.showwarning("Hiányzó pont", "Helyezd el az A és B pontot is a keresés előtt.")
            return

        start_pos = self.start_pos
        end_pos = self.end_pos

        open_list = []
        root_node = Node(
            start_pos,
            parent=None,
            g=0,
            h=self.get_manhattan_distance(start_pos, end_pos),
        )
        heapq.heappush(open_list, root_node)

        best_g = {start_pos: 0}
        closed_set = set()
        explored_steps = []
        found_node = None

        while open_list:
            parent_node = heapq.heappop(open_list)
            curr_pos = parent_node.position

            if curr_pos in closed_set:
                continue
            closed_set.add(curr_pos)

            if curr_pos != start_pos and curr_pos != end_pos:
                explored_steps.append(curr_pos)

            if curr_pos == end_pos:
                found_node = parent_node
                break

            child_nodes = self.generate_children(parent_node, end_pos)
            for child in child_nodes:
                c_pos = child.position
                if c_pos in closed_set:
                    continue
                if c_pos not in best_g or child.g < best_g[c_pos]:
                    best_g[c_pos] = child.g
                    heapq.heappush(open_list, child)

        path_steps = []
        if found_node is not None:
            trace = found_node
            while trace is not None:
                path_steps.append(trace.position)
                trace = trace.parent
            path_steps.reverse()

        self._animate_result(explored_steps, path_steps, start_pos, end_pos)

    def _animate_result(self, explored_steps, path_steps, start_pos, end_pos):
        self.status_var.set("Keresés folyamatban...")

        def step_explored(idx):
            if idx < len(explored_steps):
                r, c = explored_steps[idx]
                if self.grid[r][c] not in (1, 2, 3):
                    self.grid[r][c] = 5
                    self.redraw_grid()
                self.anim_job = self.root.after(10, lambda: step_explored(idx + 1))
            else:
                step_path(0)

        def step_path(idx):
            if path_steps and idx < len(path_steps):
                r, c = path_steps[idx]
                if (r, c) != start_pos and (r, c) != end_pos:
                    self.grid[r][c] = 4
                    self.redraw_grid()
                self.anim_job = self.root.after(20, lambda: step_path(idx + 1))
            else:
                self.anim_job = None
                if path_steps:
                    self.status_var.set(f"Útvonal megtalálva. Lépések száma: {len(path_steps) - 1}")
                else:
                    self.status_var.set("Nem található elérhető útvonal A és B között.")

        step_explored(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = PathfindingApp(root)
    root.mainloop()