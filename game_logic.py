import random
from collections import deque

class OnetNumberLogic:
    def __init__(self, rows=8, cols=10):
        self.rows = rows
        self.cols = cols
        self.board = []
        self.generate_board()

    def generate_board(self):
        total_cells = self.rows * self.cols
        num_pairs = total_cells // 2
        tiles = []
        for i in range(num_pairs):
            val = (i % 9) + 1
            tiles.extend([val, val])
        random.shuffle(tiles)

        self.board = [[0] * (self.cols + 2) for _ in range(self.rows + 2)]
        idx = 0
        for r in range(1, self.rows + 1):
            for c in range(1, self.cols + 1):
                self.board[r][c] = tiles[idx]
                idx += 1

        if not self.find_hint():
            self.shuffle_board()

    def find_path(self, r1, c1, r2, c2):
        if (r1, c1) == (r2, c2):
            return None
        if self.board[r1][c1] == 0 or self.board[r1][c1] != self.board[r2][c2]:
            return None

        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        queue = deque()
        visited = {}

        for d_idx, (dr, dc) in enumerate(directions):
            nr, nc = r1 + dr, c1 + dc
            if 0 <= nr < self.rows + 2 and 0 <= nc < self.cols + 2:
                if (nr, nc) == (r2, c2) or self.board[nr][nc] == 0:
                    state = (nr, nc, d_idx)
                    visited[state] = 0
                    queue.append((nr, nc, d_idx, 0, [(r1, c1), (nr, nc)]))

        while queue:
            r, c, d_idx, turns, path = queue.popleft()
            if (r, c) == (r2, c2):
                return path

            for nd_idx, (dr, dc) in enumerate(directions):
                nturns = turns if nd_idx == d_idx else turns + 1
                if nturns > 2:
                    continue

                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows + 2 and 0 <= nc < self.cols + 2:
                    if (nr, nc) == (r2, c2) or self.board[nr][nc] == 0:
                        state = (nr, nc, nd_idx)
                        if state not in visited or visited[state] > nturns:
                            visited[state] = nturns
                            queue.append((nr, nc, nd_idx, nturns, path + [(nr, nc)]))
        return None

    def remove_pair(self, r1, c1, r2, c2):
        path = self.find_path(r1, c1, r2, c2)
        if path:
            self.board[r1][c1] = 0
            self.board[r2][c2] = 0
            return path
        return None

    def find_hint(self):
        positions = {}
        for r in range(1, self.rows + 1):
            for c in range(1, self.cols + 1):
                val = self.board[r][c]
                if val > 0:
                    positions.setdefault(val, []).append((r, c))

        for val, coords in positions.items():
            n = len(coords)
            for i in range(n):
                for j in range(i + 1, n):
                    r1, c1 = coords[i]
                    r2, c2 = coords[j]
                    if self.find_path(r1, c1, r2, c2):
                        return (r1, c1, r2, c2)
        return None

    def shuffle_board(self):
        remaining = []
        for r in range(1, self.rows + 1):
            for c in range(1, self.cols + 1):
                if self.board[r][c] > 0:
                    remaining.append(self.board[r][c])

        if not remaining:
            return

        while True:
            random.shuffle(remaining)
            idx = 0
            for r in range(1, self.rows + 1):
                for c in range(1, self.cols + 1):
                    if self.board[r][c] > 0:
                        self.board[r][c] = remaining[idx]
                        idx += 1
            if self.find_hint():
                break

    def is_win(self):
        for r in range(1, self.rows + 1):
            for c in range(1, self.cols + 1):
                if self.board[r][c] > 0:
                    return False
        return True