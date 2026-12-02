# Aidan Legault
# 101303642

import random
from env import WALL, TRAP, DASH


class RandomAgent:
    def __init__(self):
        self.name = "Random"

    def choose_item(self, env, player, item):
        valid = env.placeable_cells(item)

        return random.choice(valid) if valid else None

    def choose_move(self, env, player):
        return random.choice(env.moves(player))

class GreedyAgent:
    def __init__(self):
        self.name = "Greedy"

    def choose_item(self, env, player, item):
        valid = env.placeable_cells(item)
        if not valid:
            return None

        opp = 3 - player

        if (item == DASH):
            path = env.BFS(env.pos[player])
            for cell in path: # place dash in the closest tile to us that directs us to our goal
                if (cell in valid):
                    return cell
        elif (item == TRAP):
            opp_path = env.BFS(env.pos[opp])
            for cell in opp_path: # place freeze trap in the closest tile to our opponent in the way of the goal
                if (cell in valid):
                    return cell
        elif (item == WALL):
            opp_path = env.BFS(env.pos[opp])
            best = None
            max_dist = -1

            for cell in opp_path:
                if cell not in valid:
                    continue
                sim = env.clone()

                sim.place_item(WALL, cell)
                dist = len(sim.BFS(sim.pos[opp]))
                if dist > max_dist:
                    max_dist = dist
                    best = cell
            if best is not None:
                return best
        
        return random.choice(valid)

    def choose_move(self, env, player):
        path = env.BFS(env.pos[player])

        if path:
            return path[0]
        else:
            return random.choice(env.moves(player)) # fallback