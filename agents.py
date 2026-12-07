# Aidan Legault
# 101303642

import random
from env import *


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
            opp_path = env.BFS(env.pos[opp]) # BFS returns a list of cells from state -> goal
            for cell in opp_path: # place freeze trap in the closest tile to our opponent in the way of the goal
                if (cell in valid):
                    return cell # placing the trap on the opponents first valid cell (next move) 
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

class MCTSAgent:
    def __init__(self):
        self.name = "Monte Carlo Tree Search"

class ExpectiminimaxAgent:
    def __init__(self, depth=2):
        self.name = "Expectiminimax / Stochastic Minimax"
        self.depth = depth

    # heuristic evaluator

    def evaluate(self, env, root_player):
        opp = 3 - root_player

        if env.winner == root_player:
            return 1000.0 - env.turn   # prefer faster wins
        if env.winner == opp:
            return -1000.0 + env.turn  # delay losses as long as possible
        if env.winner == 0:
            return 0.0

        dist = len(env.BFS(env.pos[root_player]))
        opp_dist = len(env.BFS(env.pos[opp]))

        # custom linear weighted heuristic 
        #     [ measure how many steps                 
        #       from the opp we are   ]  [ measure freeze trap status (for a turn adv)   ]
        return 2.0 * (opp_dist - dist) + 2.5 * (env.frozen[opp] - env.frozen[root_player])


    def get_candidates(self, env, player, item):
        valid = env.placeable_cells(item)
        if not valid:
            return []

        if (item == DASH):
            target = player
        else:
            target = 3 - player

        path = env.BFS(env.pos[target])

        candidates = [cell for cell in path if cell in valid]

        if not candidates:
            return valid[:5]
        
        return candidates[:5]

    # expectiminimax tree

    def chance_node(self, env, depth, player, root_player):
        if depth == 0 or env.winner is not None:
            return self.evaluate(env, root_player)

        score = 0
        
        for item in ITEMS:
            score += self.action_node(env, depth, player, item, root_player)

        return score / len(ITEMS)

    def action_node(self, env, depth, player, item, root_player):
        if depth == 0 or env.winner is not None:
            return self.evaluate(env, root_player)

        candidates = self.get_candidates(env, player, item) or [None]
        base_moves = env.moves(player)
        is_max = (player == root_player)
        best_score = float("-inf") if is_max else float("inf")

        for cell in candidates:
            valid_moves = [m for m in base_moves if not (item == WALL and m == cell)]
            if not valid_moves:
                continue
            moves = [valid_moves[0]] if env.frozen[player] > 0 else valid_moves

            for move in moves:
                sim = env.clone()
                if cell is not None:
                    sim.place_item(item, cell)
                sim.move(player, move)
                if player == 2:
                    sim.end_turn()

                score = self.chance_node(sim, depth - 1, 3 - player, root_player)
                if is_max:
                    best_score = max(best_score, score)
                else:
                    best_score = min(best_score, score)

        if best_score in (float("-inf"), float("inf")):
            return self.evaluate(env, root_player)
        return best_score

    def choose_item(self, env, player, item):
        candidates = self.get_candidates(env, player, item)
        if not candidates:
            return None

        base_moves = env.moves(player)
        best_score = float("-inf")
        best_cell = candidates[0]

        for cell in candidates:
            valid_moves = [m for m in base_moves if not (item == WALL and m == cell)]
            if not valid_moves:
                continue
            moves = [valid_moves[0]] if env.frozen[player] > 0 else valid_moves

            for move in moves:
                sim = env.clone()
                sim.place_item(item, cell)
                sim.move(player, move)

                if player == 2:
                    sim.end_turn()

                score = self.chance_node(sim, self.depth - 1, 3 - player, player)
                if score > best_score:
                    best_score = score
                    best_cell = cell

        return best_cell


    def choose_move(self, env, player):
        if env.frozen[player] > 0:
            return env.moves(player)[0]

        moves = env.moves(player)
        best_score = float("-inf")
        best_move = moves[0]

        for move in moves:
            sim = env.clone()
            sim.move(player, move)
            if player == 2:
                sim.end_turn()
            score = self.chance_node(sim, self.depth - 1, 3 - player, player)

            if (score > best_score):
                best_score = score
                best_move = move
        return best_move

    # connection

import math

class MCTSNode:
    def __init__(self, env, player, parent=None, action=None, untried_actions=None):
        self.env = env
        self.player = player
        self.parent = parent
        self.action = action
        
        self.wins = 0.0
        self.visits = 0
        self.children = []
        self.untried_actions = untried_actions if untried_actions is not None else []

    def is_fully_expanded(self):
        return len(self.untried_actions) == 0

    def best_child(self, c=1.41):
        return max(self.children, key=lambda child: (child.wins / child.visits) + c * (math.sqrt(math.log(self.visits) / child.visits))) 

class MCTSAgent:


    def __init__(self, iterations=50):
        self.iterations = iterations
        self.name = "MCTS"

    def _is_legal_wall(self, env, cell):
        x, y = cell
        old_val = env.grid[y][x]
        env.grid[y][x] = WALL
        ok = bool(env.BFS(env.pos[1]) and env.BFS(env.pos[2]))
        env.grid[y][x] = old_val
        return ok

    def _get_candidates(self, env, player, item):
        if item != WALL:
            valid = env.placeable_cells(item)
            if not valid:
                return []
            target = player if item == DASH else (3 - player)
            path = env.BFS(env.pos[target])
            candidates = [cell for cell in path if cell in valid]
            return candidates[:6] if candidates else valid[:6]

        # Only test tiles along the opponent's route instead of all 81 cells
        open_cells = set(env.placeable_cells(TRAP))
        if not open_cells:
            return []
        path = env.BFS(env.pos[3 - player])
        candidates = []
        for cell in path:
            if cell in open_cells and self._is_legal_wall(env, cell):
                candidates.append(cell)
                if len(candidates) == 6:
                    break
        if candidates:
            return candidates

        for cell in random.sample(list(open_cells), min(6, len(open_cells))):
            if self._is_legal_wall(env, cell):
                candidates.append(cell)
        return candidates
    
    
    def _rollout_move(self, sim, player):
        valid_moves = sim.moves(player)
        if sim.frozen[player] > 0:
            sim.move(player, valid_moves[0])
            return

        if random.random() < 0.8:
            path = sim.BFS(sim.pos[player])
            if path and path[0] in valid_moves:
                sim.move(player, path[0])
                return

        sim.move(player, random.choice(valid_moves))


    def _rollout_place(self, sim, player):
        item = random.choice(ITEMS)
        open_cells = sim.placeable_cells(TRAP)
        if not open_cells:
            return
        if item != WALL:
            sim.place_item(item, random.choice(open_cells))
            return

        # Rejection-sample up to 5 open tiles instead of scanning the full grid
        for cell in random.sample(open_cells, min(5, len(open_cells))):
            if self._is_legal_wall(sim, cell):
                sim.place_item(WALL, cell)
                return

    def rollout(self, env, next_player, phase):
        sim = env.clone()

        if sim.winner is None:
            if phase == "place":
                for p in range(next_player, 3):
                    self._rollout_place(sim, p)
                for p in (1, 2):
                    if sim.winner is not None:
                        break
                    self._rollout_move(sim, p)
                sim.end_turn()

            elif phase == "move":
                for p in range(next_player, 3):
                    if sim.winner is not None:
                        break
                    self._rollout_move(sim, p)
                sim.end_turn()

        turns = 0
        while sim.winner is None and turns < 12:
            for p in (1, 2):
                self._rollout_place(sim, p)
            for p in (1, 2):
                if sim.winner is not None:
                    break
                self._rollout_move(sim, p)
            sim.end_turn()
            turns += 1

        if sim.winner is not None:
            return sim.winner

        d1 = len(sim.BFS(sim.pos[1]))
        d2 = len(sim.BFS(sim.pos[2]))
        if d1 < d2:
            return 1
        elif d2 < d1:
            return 2
        return 0

    def _get_actions(self, env, actor, phase, item=None):
        if env.winner is not None:
            return []
        if phase == "place":
            return self._get_candidates(env, actor, item) or [None]
        valid = env.moves(actor)
        if not valid:
            return []
        return [valid[0]] if env.frozen[actor] > 0 else valid

    def _advance_state(self, env, actor, phase, action, item=None):
        sim = env.clone()
        if phase == "place":
            if action is not None:
                sim.place_item(item, action)
            if actor == 1:
                return sim, 2, "place"
            return sim, 1, "move"
        else:
            sim.move(actor, action)
            if actor == 1:
                return sim, 2, "move"
            sim.end_turn()
            return sim, 1, "place"

    def _search(self, env, root_player, start_phase, root_actions, root_item=None):
        root = MCTSNode(env.clone(), player=None, untried_actions=list(root_actions))
        root.next_actor = root_player
        root.next_phase = start_phase
        root.next_item = root_item

        for _ in range(self.iterations):
            # 1. Selection
            node = root
            while node.is_fully_expanded() and node.children and node.env.winner is None:
                node = node.best_child()

            # 2. Expansion
            if node.untried_actions and node.env.winner is None:
                action = node.untried_actions.pop(random.randrange(len(node.untried_actions)))
                actor = node.next_actor
                phase = node.next_phase
                item = node.next_item

                next_env, next_actor, next_phase = self._advance_state(
                    node.env, actor, phase, action, item
                )
                next_item = random.choice(ITEMS) if next_phase == "place" else None
                next_actions = self._get_actions(next_env, next_actor, next_phase, next_item)

                child = MCTSNode(
                    next_env,
                    player=actor,
                    parent=node,
                    action=action,
                    untried_actions=next_actions,
                )
                child.next_actor = next_actor
                child.next_phase = next_phase
                child.next_item = next_item

                node.children.append(child)
                node = child

            # 3. Simulation
            winner = self.rollout(node.env, node.next_actor, node.next_phase)

            # 4. Backpropagation
            while node is not None:
                node.visits += 1
                if node.player is not None:
                    if winner == node.player:
                        node.wins += 1.0
                    elif winner == 0:
                        node.wins += 0.5
                node = node.parent

        if not root.children:
            return root_actions[0]
        return max(root.children, key=lambda c: c.visits).action

    def choose_item(self, env, player, item):
        actions = self._get_candidates(env, player, item)
        if not actions:
            return None
        if len(actions) == 1:
            return actions[0]
        return self._search(env, player, "place", actions, root_item=item)

    def choose_move(self, env, player):
        valid_moves = env.moves(player)
        if env.frozen[player] > 0 or len(valid_moves) == 1:
            return valid_moves[0]
        return self._search(env, player, "move", valid_moves)