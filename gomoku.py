# -*- coding: utf-8 -*-
# @Author  : WXY
# @Time    : 2026/09/08
# @File    : gomoku.py

import tkinter as tk
from tkinter import ttk, messagebox
import random

BOARD_SIZE = 15
CELL_SIZE = 40
MARGIN = 30
BOARD_PIXEL = MARGIN * 2 + CELL_SIZE * (BOARD_SIZE - 1)
PIECE_RADIUS = 16

DIRS = [(0, 1), (1, 0), (1, 1), (1, -1)]


class Gomoku:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("五子棋")
        self.window.resizable(False, False)

        self.mode = tk.StringVar(value="人机对战")
        self.difficulty = tk.StringVar(value="中等")
        self.player_color = tk.StringVar(value="黑棋")
        self.ai_thinking = False

        self._build_ui()
        self.reset()
        self.canvas.bind("<Button-1>", self.on_click)
        self.window.mainloop()

    def _build_ui(self):
        ctrl = tk.Frame(self.window)
        ctrl.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(ctrl, text="模式:").pack(side=tk.LEFT)
        mode_box = ttk.Combobox(
            ctrl, textvariable=self.mode, values=["人机对战", "双人对战"],
            state="readonly", width=8
        )
        mode_box.pack(side=tk.LEFT, padx=(2, 10))
        mode_box.bind("<<ComboboxSelected>>", lambda e: self.reset())

        tk.Label(ctrl, text="难度:").pack(side=tk.LEFT)
        self.diff_box = ttk.Combobox(
            ctrl, textvariable=self.difficulty, values=["简单", "中等", "困难"],
            state="readonly", width=6
        )
        self.diff_box.pack(side=tk.LEFT, padx=(2, 10))
        self.diff_box.bind("<<ComboboxSelected>>", lambda e: self.reset())

        tk.Label(ctrl, text="玩家:").pack(side=tk.LEFT)
        self.color_box = ttk.Combobox(
            ctrl, textvariable=self.player_color, values=["黑棋", "白棋"],
            state="readonly", width=6
        )
        self.color_box.pack(side=tk.LEFT, padx=(2, 10))
        self.color_box.bind("<<ComboboxSelected>>", lambda e: self.reset())

        self.canvas = tk.Canvas(
            self.window, width=BOARD_PIXEL, height=BOARD_PIXEL,
            bg="#DCB35C", highlightthickness=0,
        )
        self.canvas.pack()

        bottom = tk.Frame(self.window)
        bottom.pack(fill=tk.X, padx=10, pady=5)

        self.status_label = tk.Label(bottom, text="黑棋回合", font=("微软雅黑", 12))
        self.status_label.pack(side=tk.LEFT)

        undo_btn = tk.Button(bottom, text="悔棋", command=self.undo)
        undo_btn.pack(side=tk.RIGHT, padx=(5, 0))

        restart_btn = tk.Button(bottom, text="重新开始", command=self.reset)
        restart_btn.pack(side=tk.RIGHT)

    def _update_ctrl_state(self):
        is_ai = self.mode.get() == "人机对战"
        self.diff_box.config(state="readonly" if is_ai else "disabled")
        self.color_box.config(state="readonly" if is_ai else "disabled")

    def reset(self):
        self._update_ctrl_state()
        self.board = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.current_player = 1
        self.game_over = False
        self.last_move = None
        self.history = []
        self.ai_thinking = False
        self.draw_all()

        if self.mode.get() == "人机对战" and self.player_color.get() == "白棋":
            self.window.after(300, self.ai_move)

    def draw_all(self):
        self.canvas.delete("all")
        for i in range(BOARD_SIZE):
            y = MARGIN + i * CELL_SIZE
            self.canvas.create_line(MARGIN, y, MARGIN + (BOARD_SIZE - 1) * CELL_SIZE, y)
            x = MARGIN + i * CELL_SIZE
            self.canvas.create_line(x, MARGIN, x, MARGIN + (BOARD_SIZE - 1) * CELL_SIZE)

        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] != 0:
                    self.draw_piece(r, c, self.board[r][c])

        if self.last_move and not self.game_over:
            r, c = self.last_move
            x = MARGIN + c * CELL_SIZE
            y = MARGIN + r * CELL_SIZE
            self.canvas.create_rectangle(x - 4, y - 4, x + 4, y + 4, outline="red", width=2)

        if self.game_over:
            winner = "黑棋" if self.current_player == 1 else "白棋"
            self.status_label.config(text=f"{winner} 获胜！")
        elif self.ai_thinking:
            self.status_label.config(text="AI 思考中...")
        else:
            name = "黑棋" if self.current_player == 1 else "白棋"
            self.status_label.config(text=f"{name} 回合")

    def draw_piece(self, row, col, player):
        x = MARGIN + col * CELL_SIZE
        y = MARGIN + row * CELL_SIZE
        rad = PIECE_RADIUS
        if player == 1:
            self.canvas.create_oval(x - rad, y - rad, x + rad, y + rad, fill="#222", outline="#000")
            self.canvas.create_oval(x - rad // 2 - 3, y - rad // 2 - 3, x - 3, y - 3, fill="#555", outline="")
        else:
            self.canvas.create_oval(x - rad, y - rad, x + rad, y + rad, fill="#F0F0F0", outline="#999")
            self.canvas.create_oval(x - rad // 2 - 3, y - rad // 2 - 3, x - 3, y - 3, fill="#FFF", outline="")

    def on_click(self, event):
        if self.game_over or self.ai_thinking:
            return
        if self.mode.get() == "人机对战":
            if self.player_color.get() == "黑棋" and self.current_player != 1:
                return
            if self.player_color.get() == "白棋" and self.current_player != 2:
                return

        col = round((event.x - MARGIN) / CELL_SIZE)
        row = round((event.y - MARGIN) / CELL_SIZE)
        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            return
        if self.board[row][col] != 0:
            return

        self.make_move(row, col)

        if not self.game_over and self.mode.get() == "人机对战":
            self.ai_thinking = True
            self.draw_all()
            self.window.after(300, self.ai_move)

    def make_move(self, row, col):
        self.board[row][col] = self.current_player
        self.last_move = (row, col)
        self.history.append((row, col, self.current_player))

        if self.check_win(row, col):
            self.game_over = True
            self.draw_all()
            winner = "黑棋" if self.current_player == 1 else "白棋"
            if messagebox.askyesno("游戏结束", f"{winner}获胜！\n再来一局？"):
                self.reset()
            return

        self.current_player = 2 if self.current_player == 1 else 1
        self.draw_all()

    def undo(self):
        if self.game_over or self.ai_thinking or not self.history:
            return
        if self.mode.get() == "人机对战" and len(self.history) >= 2:
            for _ in range(2):
                r, c, _p = self.history.pop()
                self.board[r][c] = 0
            self.current_player = 1 if self.player_color.get() == "黑棋" else 2
        elif self.history:
            r, c, _p = self.history.pop()
            self.board[r][c] = 0
            self.current_player = 2 if self.current_player == 1 else 1

        self.last_move = (self.history[-1][0], self.history[-1][1]) if self.history else None
        self.draw_all()

    def check_win(self, row, col):
        player = self.board[row][col]
        for dr, dc in DIRS:
            count = 1
            for sign in (1, -1):
                r, c = row + dr * sign, col + dc * sign
                while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == player:
                    count += 1
                    r += dr * sign
                    c += dc * sign
            if count >= 5:
                return True
        return False

    # ---- AI ----

    def ai_move(self):
        if self.game_over:
            self.ai_thinking = False
            return

        ai_player = self.current_player
        opp_player = 2 if ai_player == 1 else 1
        candidates = self._get_candidates()
        if not candidates:
            r, c = BOARD_SIZE // 2, BOARD_SIZE // 2
            self._do_ai_move(r, c)
            return

        for r, c in candidates:
            self.board[r][c] = ai_player
            if self.check_win(r, c):
                self.board[r][c] = 0
                self._do_ai_move(r, c)
                return
            self.board[r][c] = 0

        for r, c in candidates:
            self.board[r][c] = opp_player
            if self.check_win(r, c):
                self.board[r][c] = 0
                self._do_ai_move(r, c)
                return
            self.board[r][c] = 0

        scored = []
        for cr, cc in candidates:
            atk = self._eval_move(cr, cc, ai_player)
            dfn = self._eval_move(cr, cc, opp_player)
            scored.append((atk + dfn * 0.8, cr, cc))
        scored.sort(reverse=True)

        diff = self.difficulty.get()
        if diff == "简单":
            top = scored[:5]
            _, r, c = random.choice(top)
        elif diff == "中等":
            _, r, c = scored[0]
        else:
            _best, r, c = self._minimax(scored[:10], ai_player, opp_player)

        self._do_ai_move(r, c)

    def _do_ai_move(self, row, col):
        self.ai_thinking = False
        self.make_move(row, col)

    def _get_candidates(self):
        seen = set()
        result = []
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] != 0:
                    for dr in range(-2, 3):
                        for dc in range(-2, 3):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
                                if self.board[nr][nc] == 0 and (nr, nc) not in seen:
                                    seen.add((nr, nc))
                                    result.append((nr, nc))
        return result

    def _eval_move(self, row, col, player):
        score = 0
        for dr, dc in DIRS:
            score += self._score_line(row, col, dr, dc, player)
        return score

    def _score_line(self, row, col, dr, dc, player):
        count = 1
        open_ends = 0

        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == player:
            count += 1
            r += dr
            c += dc
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == 0:
            open_ends += 1

        r, c = row - dr, col - dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == player:
            count += 1
            r -= dr
            c -= dc
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == 0:
            open_ends += 1

        if count >= 5:
            return 100000
        if count == 4:
            return {2: 10000, 1: 1000}.get(open_ends, 0)
        if count == 3:
            return {2: 1000, 1: 100}.get(open_ends, 0)
        if count == 2:
            return {2: 100, 1: 10}.get(open_ends, 0)
        if count == 1:
            return {2: 10, 1: 1}.get(open_ends, 0)
        return 0

    def _minimax(self, scored, ai_player, opp_player):
        best_score = -float("inf")
        best_move = (scored[0][1], scored[0][2])
        for _score, mr, mc in scored:
            self.board[mr][mc] = ai_player
            opp_candidates = self._get_candidates()
            opp_best = 0
            for or_, oc in opp_candidates[:8]:
                s = self._eval_move(or_, oc, opp_player)
                if s > opp_best:
                    opp_best = s
            atk = self._eval_move(mr, mc, ai_player)
            combined = atk - opp_best * 0.9
            self.board[mr][mc] = 0
            if combined > best_score:
                best_score = combined
                best_move = (mr, mc)
        return best_score, best_move[0], best_move[1]


if __name__ == "__main__":
    Gomoku()
