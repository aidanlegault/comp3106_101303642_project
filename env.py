# Aidan Legault
# 101303642

from collections import deque


GRID_SIZE = 9
P1_START = (0, 0)
P2_START = (8, 0)
GOAL = (4, 8)
MAX_TURNS = 100

# Tile types stored as integers so copying the board is super fast later
EMPTY = 0
WALL = 1
TRAP = 2
DASH = 3


class GridRaceEnv:
    def __init__(self):
        # Create a 9x9 grid filled with 0s (EMPTY)
        self.grid = [[EMPTY for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.pos = {1: P1_START, 2: P2_START}
        self.frozen = {1: 0, 2: 0}
        self.turn = 0
        self.winner = None # becomes 1 or 2


    def neighbours(self, state):
        x, y = state
            #     up           down        left       right
        return [(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]

    def render(self):
        symbols = {EMPTY: ".", WALL: "#", TRAP: "T", DASH: ">"}
        for y in range(GRID_SIZE):
            row = []
            for x in range(GRID_SIZE):
                if (x, y) == self.pos[1]:
                    row.append("1")
                elif (x, y) == self.pos[2]:
                    row.append("2")
                elif (x, y) == GOAL:
                    row.append("G")
                else:
                    row.append(symbols[self.grid[y][x]])
            print(" ".join(row))
        print()

    def BFS(self, start):
        if (start == GOAL):
            return []

        queue = deque([start])
        visited = {start: None}

        while queue:
            x, y = queue.popleft()

            if (x, y) == GOAL:          
                curr = GOAL
                path = []
                while curr != start:
                    path.append(curr)
                    curr = visited[curr]
                path.reverse()

                return path
              
                                    #  up           down         left        right
            for nx, ny in self.neighbours((x,y)):
                if (0 <= nx < GRID_SIZE) and (0 <= ny < GRID_SIZE):
                    if ((nx, ny) not in visited):
                        if (self.grid[ny][nx] != WALL): 
                            visited[(nx, ny)] = (x, y)
                            queue.append((nx, ny))

        return None

    def placeable_cells(self, item):
        nil = {self.pos[1], self.pos[2], GOAL}
        valid = []

        for y in range(GRID_SIZE):
            for x in range (GRID_SIZE):
                if (x, y) in nil or self.grid[y][x] != EMPTY:
                    continue
                elif (item != WALL):
                    valid.append((x,y))
                else:
                    # check if the wall would be valid this position
                    self.grid[y][x] = WALL
                    if (self.BFS(self.pos[1]) is not None) and (self.BFS(self.pos[2]) is not None):
                        valid.append((x, y))
                    self.grid[y][x] = EMPTY
        return valid


    def place_item(self, item, pos):
        if pos not in self.placeable_cells(item):
            return False

        x, y = pos
        self.grid[y][x] = item
        return True

    def moves(self, player):
        moves = []

        for nx, ny in self.neighbours(self.pos[player]):
            if (0 <= nx < GRID_SIZE) and (0 <= ny < GRID_SIZE):
                if (self.grid[ny][nx] != WALL):
                    moves.append((nx, ny))
        return moves

    def move(self, player, pos):
        if self.winner is not None:
            return

        if (self.frozen[player] > 0):
            self.frozen[player] -= 1
            return

        if pos not in self.moves(player): 
            raise ValueError("invalid move")

        self.pos[player] = pos
        x, y = pos

        while (self.grid[y][x] == DASH) and (x, y) != GOAL:
            self.grid[y][x] = EMPTY
            path = self.BFS((x, y))
            if not path:
                break
            self.pos[player] = path[0]
            x, y = self.pos[player]

        if (self.grid[y][x] == TRAP):
            self.grid[y][x] = EMPTY
            self.frozen[player] += 1

        if (self.pos[player] == GOAL):
            self.winner = player

    def clone(self):
            copy_env = GridRaceEnv.__new__(GridRaceEnv)
            copy_env.map_name = self.map_name
            copy_env.grid = [row[:] for row in self.grid]
            copy_env.pos = self.pos.copy()
            copy_env.frozen = self.frozen.copy()
            copy_env.turn = self.turn
            copy_env.winner = self.winner
            return copy_env

    def end_turn(self):
        self.turn += 1
        if (self.winner is None and self.turn >= MAX_TURNS):
            self.winner = 0 # draw / stalemate

if __name__ == "__main__":
    env = GridRaceEnv()

    env.render()
    env.place_item(DASH, (0, 1))
    env.place_item(DASH, (0, 2))  # Chained second dash!
    env.place_item(TRAP, (8, 1))
    env.render()

    # P1 steps on (0, 1) -> boosts through (0, 2) -> lands at (0, 3)
    env.move(1, (0, 1))
    env.render()
    print("P1 after double dash (should be (0, 3)):", env.pos[1])

    # P2 hits trap at (8, 1), then tries to move again -> skipped
    env.move(2, (8, 1))
    env.render()
    env.move(2, (8, 2))
    env.render()
    print("P2 after trap + skipped turn (should be (8, 1)):", env.pos[2])
    env.render()