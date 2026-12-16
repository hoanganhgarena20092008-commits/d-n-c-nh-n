import tkinter as tk
from tkinter import messagebox
from game_logic import OnetNumberLogic

TILE_COLORS = {
    1: ("#FFEBEE", "#C62828"),
    2: ("#E3F2FD", "#1565C0"),
    3: ("#E8F5E9", "#2E7D32"),
    4: ("#FFF3E0", "#EF6C00"),
    5: ("#F3E5F5", "#6A1B9A"),
    6: ("#E0F7FA", "#00838F"),
    7: ("#FCE4EC", "#AD1457"),
    8: ("#FFFDE7", "#F9A825"),
    9: ("#ECEFF1", "#37474F")
}

class OnetNumberGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Trò Chơi Nối Số (1 - 9) - Python Tkinter")
        self.root.configure(bg="#263238")
        self.root.resizable(False, False)

        self.levels = {
            "Dễ (6x8)": (6, 8),
            "Trung bình (8x10)": (8, 10),
            "Khó (10x12)": (10, 12)
        }
        self.current_diff = "Trung bình (8x10)"
        self.cell_size = 54
        self.selected = None
        self.hint_pair = None
        self.score = 0
        self.time_left = 180
        self.max_time = 180
        self.game_active = True

        self._build_ui()
        self.start_new_game()
        self._tick_timer()

    def _build_ui(self):
        top_bar = tk.Frame(self.root, bg="#1C262B", pady=10, padx=15)
        top_bar.pack(fill="x")

        tk.Label(top_bar, text="Chế độ:", font=("Segoe UI", 10, "bold"), fg="white", bg="#1C262B").pack(side="left")
        self.diff_var = tk.StringVar(value=self.current_diff)
        diff_menu = tk.OptionMenu(top_bar, self.diff_var, *self.levels.keys(), command=self.on_diff_change)
        diff_menu.config(font=("Segoe UI", 9, "bold"), bg="#37474F", fg="white", bd=0, highlightthickness=0)
        diff_menu.pack(side="left", padx=8)

        self.score_label = tk.Label(top_bar, text="Điểm: 0", font=("Segoe UI", 11, "bold"), fg="#4DD0E1", bg="#1C262B")
        self.score_label.pack(side="left", padx=20)

        self.timer_label = tk.Label(top_bar, text="Thời gian: 180s", font=("Segoe UI", 11, "bold"), fg="#FF8A65", bg="#1C262B")
        self.timer_label.pack(side="right")

        self.canvas_frame = tk.Frame(self.root, bg="#263238", padx=15, pady=10)
        self.canvas_frame.pack()

        self.canvas = tk.Canvas(self.canvas_frame, bg="#37474F", highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        bottom_bar = tk.Frame(self.root, bg="#263238", pady=12)
        bottom_bar.pack()

        btn_cfg = {"font": ("Segoe UI", 10, "bold"), "width": 13, "pady": 6, "bd": 0, "cursor": "hand2"}
        tk.Button(bottom_bar, text="Gợi ý (Hint)", bg="#FFA726", fg="white", command=self.on_hint, **btn_cfg).grid(row=0, column=0, padx=8)
        tk.Button(bottom_bar, text="Đảo vị trí", bg="#29B6F6", fg="white", command=self.on_shuffle, **btn_cfg).grid(row=0, column=1, padx=8)
        tk.Button(bottom_bar, text="Chơi mới", bg="#66BB6A", fg="white", command=self.start_new_game, **btn_cfg).grid(row=0, column=2, padx=8)

    def start_new_game(self):
        rows, cols = self.levels[self.current_diff]
        self.logic = OnetNumberLogic(rows, cols)
        self.selected = None
        self.hint_pair = None
        self.score = 0
        self.time_left = self.max_time
        self.game_active = True

        w = (cols + 2) * self.cell_size
        h = (rows + 2) * self.cell_size
        self.canvas.config(width=w, height=h)
        self.update_labels()
        self.draw_board()

    def update_labels(self):
        self.score_label.config(text=f"Điểm: {self.score}")
        self.timer_label.config(text=f"Thời gian: {self.time_left}s")

    def draw_board(self):
        self.canvas.delete("all")
        cs = self.cell_size

        for r in range(1, self.logic.rows + 1):
            for c in range(1, self.logic.cols + 1):
                val = self.logic.board[r][c]
                if val > 0:
                    x1, y1 = c * cs + 3, r * cs + 3
                    x2, y2 = (c + 1) * cs - 3, (r + 1) * cs - 3
                    bg_col, fg_col = TILE_COLORS.get(val, ("#FFFFFF", "#000000"))

                    outline_col = "#B0BEC5"
                    outline_w = 2
                    if self.selected == (r, c):
                        outline_col = "#FF1744"
                        outline_w = 4
                    elif self.hint_pair and ((r, c) == self.hint_pair[:2] or (r, c) == self.hint_pair[2:]):
                        outline_col = "#00E676"
                        outline_w = 4

                    self.canvas.create_rectangle(
                        x1, y1, x2, y2, fill=bg_col, outline=outline_col, width=outline_w
                    )
                    self.canvas.create_text(
                        (x1 + x2) // 2, (y1 + y2) // 2,
                        text=str(val), fill=fg_col, font=("Segoe UI", 18, "bold")
                    )

    def draw_connection_line(self, path):
        cs = self.cell_size
        coords = []
        for (r, c) in path:
            coords.extend([c * cs + cs // 2, r * cs + cs // 2])
        self.canvas.create_line(
            coords, fill="#00E676", width=5, capstyle=tk.ROUND, joinstyle=tk.ROUND, tags="conn_line"
        )

    def on_canvas_click(self, event):
        if not self.game_active:
            return

        c = event.x // self.cell_size
        r = event.y // self.cell_size

        if not (1 <= r <= self.logic.rows and 1 <= c <= self.logic.cols):
            return
        if self.logic.board[r][c] == 0:
            return

        if self.selected is None:
            self.selected = (r, c)
            self.draw_board()
        elif self.selected == (r, c):
            self.selected = None
            self.draw_board()
        else:
            r1, c1 = self.selected
            path = self.logic.remove_pair(r1, c1, r, c)
            if path:
                self.selected = None
                self.hint_pair = None
                self.score += 10
                self.update_labels()
                self.draw_board()
                self.draw_connection_line(path)
                self.root.after(220, self._after_match)
            else:
                self.selected = (r, c)
                self.draw_board()

    def _after_match(self):
        self.draw_board()
        if self.logic.is_win():
            self.game_active = False
            bonus = self.time_left * 2
            self.score += bonus
            self.update_labels()
            messagebox.showinfo("Chiến thắng!", f"Bạn đã xóa sạch bảng số!\nĐiểm thưởng thời gian: +{bonus}\nTổng điểm: {self.score}")
            return

        if not self.logic.find_hint():
            messagebox.showinfo("Hết nước đi", "Không còn cặp số nào nối được. Hệ thống tự động đảo vị trí!")
            self.logic.shuffle_board()
            self.draw_board()

    def on_hint(self):
        if not self.game_active:
            return
        hint = self.logic.find_hint()
        if hint:
            self.hint_pair = hint
            self.score = max(0, self.score - 5)
            self.update_labels()
            self.draw_board()

    def on_shuffle(self):
        if not self.game_active:
            return
        self.selected = None
        self.hint_pair = None
        self.score = max(0, self.score - 10)
        self.update_labels()
        self.logic.shuffle_board()
        self.draw_board()

    def on_diff_change(self, val):
        self.current_diff = val
        self.start_new_game()

    def _tick_timer(self):
        if self.game_active and self.time_left > 0:
            self.time_left -= 1
            self.update_labels()
            if self.time_left == 0:
                self.game_active = False
                messagebox.showwarning("Hết giờ!", f"Đã hết thời gian! Tổng điểm của bạn: {self.score}")
        self.root.after(1000, self._tick_timer)