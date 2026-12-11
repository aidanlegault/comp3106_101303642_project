# Aidan Legault
# 101303642

from collections import deque

# global variables 

GRID_SIZE = 9
# symmetric starting corners for even games
P1_START = (0, 0)
P2_START = (8, 0)
GOAL = (4, 8) # centered goal
MAX_TURNS = 100

# tile types stored as integers so copying the board is super fast later
EMPTY = 0
WALL = 1
TRAP = 2
DASH = 3
# wall blocks the agent from moving through it
# trap keeps the agent frozen for 1 turn (can place items but cant move)
# dash moves the agent 1 step along the BFS from their state to the goal
#   - they can be chained indefinitely letting the agent boost themselves much faster
#   - since it moves them along their BFS it could force an agent into a trap even if it isnt that agents best move
ITEMS = (WALL, TRAP, DASH)

# defines the environment 
class GridRaceEnv:
    def __init__(self):
        # create a 9x9 grid filled with 0s 
        self.grid = [[EMPTY for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.pos = {1: P1_START, 2: P2_START}
        self.frozen = {1: 0, 2: 0}
        self.turn = 0
        self.winner = None # becomes 1 or 2

    # return all neighbours of a state (x, y)
    def neighbours(self, state):
        x, y = state
            #     up           down        left       right
        return [(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]

    # render the board on the terminal 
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

    # BFS pathing for shortest path
    def BFS(self, start):
        if (start == GOAL):
            return []

        queue = deque([start])
        visited = {start: None}

        while queue:
            x, y = queue.popleft()

            # exit once we reach the goal
            if (x, y) == GOAL:          
                curr = GOAL
                path = []
                while curr != start:
                    path.append(curr)
                    curr = visited[curr]
                # reverse the list after finding the goal so that path[0] is always the next step towards the goal
                path.reverse()

                return path

            # exploration
            for nx, ny in self.neighbours((x,y)):
                if (0 <= nx < GRID_SIZE) and (0 <= ny < GRID_SIZE):
                    if ((nx, ny) not in visited):
                        if (self.grid[ny][nx] != WALL): 
                            visited[(nx, ny)] = (x, y)
                            queue.append((nx, ny))

        return None

    # return all valid cells in the environment an agent can place an item on
    def placeable_cells(self, item):
        nil = {self.pos[1], self.pos[2], GOAL} # known invalid cells 
        valid = []

        for y in range(GRID_SIZE):
            for x in range (GRID_SIZE):
                # if there is any item, player or goal already on that cell => invalid cell
                if (x, y) in nil or self.grid[y][x] != EMPTY:
                    continue
                # if the item isnt a wall, then thats enough and any of the rest of the cells => valid cell
                elif (item != WALL):
                    valid.append((x,y))
                # if it is a wall we have to check that there would be a valid path to the goal from both players positions
                else:
                    # to do this we temporily set the cell to a wall in a candidate position  
                    self.grid[y][x] = WALL
                    # run a BFS to determine if a path exists for both players, if it does its a valid space
                    if (self.BFS(self.pos[1]) is not None) and (self.BFS(self.pos[2]) is not None):
                        valid.append((x, y))
                    # and reset the cell
                    self.grid[y][x] = EMPTY
        return valid


    def place_item(self, item, pos):
        x, y = pos

        # manually check if the position is valid since calling placeable_cells() potentially does 162 BFS searches in worst case (9 x 9 x 2)
        # and we can make do with just 2, since we already have the position we only have to check those (x, y)
        # essentially does same thing as placeable_cells()
        if not (0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE):
            return False
        if pos in {self.pos[1], self.pos[2], GOAL} or self.grid[y][x] != EMPTY:
            return False

        if item == WALL:
            self.grid[y][x] = WALL
            valid = (self.BFS(self.pos[1]) is not None) and (self.BFS(self.pos[2]) is not None)
            if not valid:
                self.grid[y][x] = EMPTY
            return valid

        # if everything passes, the item placement is valid and we place it 
        self.grid[y][x] = item
        return True

    # returns valid moves a player can take from their state
    def moves(self, player):
        moves = []

        # check all neighbours
        for nx, ny in self.neighbours(self.pos[player]):
            if (0 <= nx < GRID_SIZE) and (0 <= ny < GRID_SIZE):
                if (self.grid[ny][nx] != WALL):
                    # if it passes all the tests, append to the valid moves list
                    moves.append((nx, ny))
        return moves

    # move an agent from one state to another in the environment 
    def move(self, player, pos):
        if self.winner is not None:
            return

        # if the player is frozen from a trap
        if (self.frozen[player] > 0):
            self.frozen[player] -= 1 # reset their status
            return # return (ending their move instantly, not letting the agent move)

        if pos not in self.moves(player): 
            raise ValueError("invalid move")

        self.pos[player] = pos
        x, y = pos

        # if the player moves onto a dash...
        # while loop so the agent can chain dashes 
        # dash comes first to guarantee a dash into trap triggers
        while (self.grid[y][x] == DASH) and (x, y) != GOAL:
            self.grid[y][x] = EMPTY # reset cell since the trap was used
            path = self.BFS((x, y))
            
            # cant ever realistically happen since len(path) is guaranteed >= 1
            if not path:
                break

            # update player position based on the dash
            self.pos[player] = path[0]
            x, y = self.pos[player]

        # if the player moves onto a trap...
        # reset the cell and update their frozen status
        if (self.grid[y][x] == TRAP):
            self.grid[y][x] = EMPTY
            self.frozen[player] += 1

        # if the player moves onto the goal...
        # update the winner
        if (self.pos[player] == GOAL):
            self.winner = player

    # creates a clone of the environment 
    # used by lookahead agents to create simulations of the environment w/o altering the real board
    def clone(self):
        copy_env = GridRaceEnv.__new__(GridRaceEnv)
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

