
import tkinter as tk
from tkinter import ttk
 
# cell role -> (background, text colour)
COLORS = {
    "given": ("#e8e8e8", "black"),
    "player": ("white", "blue"),
    "solved": ("white", "green"),
    "conflict": ("#ffcccc", "red"),
}
 
 
class SudokuGUI:
    def __init__(self, title, difficulties):
        self.root = tk.Tk()
        self.root.title(title)
        self.handlers = {}
        self.job = None            # pending animation callback
        self.vars = [[tk.StringVar() for _ in range(9)] for _ in range(9)]
        self.cells = [[None] * 9 for _ in range(9)]
        self._build_board()
        self._build_controls(difficulties)
 
    def run(self):
        self.root.mainloop()
 
    # ---------- layout ----------
    def _build_board(self):
        board = tk.Frame(self.root, bg="black", padx=3, pady=3)
        board.grid(row=0, column=0, padx=10, pady=10)
        for r in range(9):
            for c in range(9):
                cell = tk.Entry(board, textvariable=self.vars[r][c], width=2,
                                font=("Arial", 22), justify="center", relief="flat")
                cell.grid(row=r, column=c, ipady=4,
                          padx=(3 if c % 3 == 0 and c else 1, 0),
                          pady=(3 if r % 3 == 0 and r else 1, 0))
                cell.bind("<KeyRelease>", lambda e, r=r, c=c: self._on_key(r, c))
                self.cells[r][c] = cell
 
    def _build_controls(self, difficulties):
        panel = tk.Frame(self.root)
        panel.grid(row=0, column=1, sticky="ns", padx=10, pady=10)
        self.difficulty = tk.StringVar(value=difficulties[len(difficulties) // 2])
        ttk.Combobox(panel, textvariable=self.difficulty, values=list(difficulties),
                     state="readonly", width=10).pack(fill="x")
        for label, name in (("Mode 1: new random puzzle", "new_random"),
                            ("Mode 2: enter my own puzzle", "blank"),
                            ("AI solve", "solve")):
            tk.Button(panel, text=label,command=lambda n=name: self._call(n)).pack(fill="x", pady=2)
        tk.Label(panel, text="Animation delay (ms)").pack()
        self.delay = tk.Scale(panel, from_=1, to=200, orient="horizontal")
        self.delay.set(20)
        self.delay.pack(fill="x")
        self.status = tk.Label(panel, text="", wraplength=300, justify="left")
        self.status.pack(fill="x", pady=4)
        frame = tk.Frame(panel)
        frame.pack(fill="both", expand=True)
        self.log_box = tk.Text(frame, width=80, height=30, state="disabled")
        bar = tk.Scrollbar(frame, command=self.log_box.yview)
        self.log_box.config(yscrollcommand=bar.set)
        self.log_box.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")
 
   
    def set_handlers(self, new_random, blank, solve, edit):
 
        self.handlers = {"new_random": new_random, "blank": blank, "solve": solve, "edit": edit}
 
    def _call(self, name, *args):
        if name in self.handlers:
            self.handlers[name](*args)
 
    def _on_key(self, r, c):
        if str(self.cells[r][c]["state"]) == "normal":
            self._call("edit", r, c, self.vars[r][c].get())
 
   
    def get_difficulty(self):
        return self.difficulty.get()
 
   
    def render(self, grid, roles, editable):
      
        self.stop()
        self._draw(grid, roles)
        self._set_editable(editable)
 
    def play(self, frames, roles, editable):
        """Animate frames, a list of (message, grid): ~200 screen updates,
        every message goes to the log."""
        self.stop()
        self._set_editable(editable)
        if frames:
            self._play_from(frames, 0, roles)
 
    def stop(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None
 
    def set_status(self, text, color="black"):
        self.status.config(text=text, fg=color)
 
    def log(self, text):
        self.log_box.config(state="normal")
        self.log_box.insert("end", text + "\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")
 
    def clear_log(self):
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")
 
    # ---------- internals ----------
    def _play_from(self, frames, i, roles):
        stride = max(1, len(frames) // 200)
        batch = frames[i:i + stride]
        for message, _ in batch:
            self.log(message)
        self._draw(batch[-1][1], roles)
        if i + stride < len(frames):
            self.job = self.root.after(self.delay.get(), self._play_from,
                                       frames, i + stride, roles)
        else:
            self.job = None
 
    def _draw(self, grid, roles):
        for r in range(9):
            for c in range(9):
                value = grid[r][c]
                self.vars[r][c].set(str(value) if value else "")
                bg, fg = COLORS[roles[r][c]]
                self.cells[r][c].config(bg=bg, readonlybackground=bg, fg=fg)
 
    def _set_editable(self, mask):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].config(state="normal" if mask[r][c] else "readonly")
 