# Aidan Legault
# 101303642

import random
from env import *
import math

# -----------------------------------------------------------------------------------------------------------------------------------

# Random

# -----------------------------------------------------------------------------------------------------------------------------------

# random agent
class RandomAgent:
    def __init__(self):
        self.name = "Random"


    def choose_item(self, env, player, item):
        # find valid cells 
        valid = env.placeable_cells(item)

        # returns a random choice from those valid cells if there are any
        return random.choice(valid) if valid else None

    def choose_move(self, env, player):
        # find valid moves
        valid = env.moves(player)

        # random choice from those valid moves. if frozen just a random dummy cell (agent wont move anyways)
        return valid[0] if env.frozen[player] > 0 else random.choice(valid)

# -----------------------------------------------------------------------------------------------------------------------------------

# Greedy

# -----------------------------------------------------------------------------------------------------------------------------------

# greedy agent, runs strictly on BFS calculations (no lookahead)
class GreedyAgent:
    def __init__(self):
        self.name = "Greedy"

    # choose where to place item
    def choose_item(self, env, player, item):
        valid = env.placeable_cells(item)
        if not valid:
            return None

        # define the opponent agent 
        opp = 3 - player
        
        if (item == DASH):
            # checks our own shortest path to the goal
            path = env.BFS(env.pos[player])
            for cell in path: 
                if (cell in valid):
                    # place on the first valid cell
                    return cell
        elif (item == TRAP):
            # check the opponents shortest path to the goal
            opp_path = env.BFS(env.pos[opp]) 
            for cell in opp_path: 
                if (cell in valid):
                    # place trap on first valid cell on their shortest path
                    return cell 
        elif (item == WALL):
            # calculate opponents shortest path
            opp_path = env.BFS(env.pos[opp])
            best = None
            max_dist = -1

            # for each cell in their shortest path
            for cell in opp_path:
                if cell not in valid:
                    continue
                # simulate placing the wall 
                sim = env.clone()
                sim.place_item(WALL, cell)

                # calculate distance from opponent position to the goal after the wall is placed
                dist = len(sim.BFS(sim.pos[opp]))
                # and chooses the one with the most distance  
                if dist > max_dist:
                    max_dist = dist
                    best = cell
            if best is not None:
                return best

        # if nothing else works, just give a random choice as fallback
        return random.choice(valid)

    # choose where to move 
    def choose_move(self, env, player):
        # just follow the BFS shortest path
        path = env.BFS(env.pos[player])

        if path:
            return path[0]
        else:
            return random.choice(env.moves(player)) # fallback


# -----------------------------------------------------------------------------------------------------------------------------------

# Expectiminimax

# -----------------------------------------------------------------------------------------------------------------------------------

# expectiminimax / stochastic minimax agent, models the grid as 2 player zero sum stochastic game 
class ExpectiminimaxAgent:
    def __init__(self, depth=2):
        self.name = "Expectiminimax / Stochastic Minimax"
        self.depth = depth
        # ply 1: agent chooses its own action given its item
        # ply 2: chance nodes average over opponents 3 possible draws and MIN picks opponents stronger reply

    # heuristic evaluator
    # scores any terminal or depth-cutoff state from root_players perspective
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

        # [ 2.0 * (opp_dist - dist) ] rewards being closer to the goal than the opponent
        # [ 2.5 * (env.frozen[opp] - env.frozen[root_player] ] try to ensure the agent avoids stepping on traps to save a single step

        #     [ measure how many steps                 
        #       from the opp we are   ]  [ measure freeze trap status (for a turn adv)   ]
        return 2.0 * (opp_dist - dist) + 2.5 * (env.frozen[opp] - env.frozen[root_player])

    # action space pruning
    # returns 5 most valid candidates for where the item should be placed
    def get_candidates(self, env, player, item):
        valid = env.placeable_cells(item)
        if not valid:
            return []

        # if we have a dash, we want it to benefit us
        if (item == DASH):
            target = player
        else: # otherwise every other item hinders the opponent 
            target = 3 - player

        path = env.BFS(env.pos[target])

        # get every cell in [path] if that cell is ALSO in [valid]
        candidates = [cell for cell in path if cell in valid]

        if not candidates:
            return valid[:5]
        
        return candidates[:5]


    # model the uncertainty of the opponents next item draw
    def chance_node(self, env, depth, player, root_player):
        # base case
        if depth == 0 or env.winner is not None:
            return self.evaluate(env, root_player)

        # calculate expected value of each item draw
        score = 0
        for item in ITEMS:
            score += self.action_node(env, depth, player, item, root_player)

        # normalize scores 
        return score / len(ITEMS)


    # simulates a players turn once their item is known and searches through their moves
    # handles MAX nodes (when player is expectiminimax) and MIN nodes (when player is the opponent)
    # root player stays fixed while player alternates (1->2->1->..)
    def action_node(self, env, depth, player, item, root_player):
        # base case
        if depth == 0 or env.winner is not None:
            return self.evaluate(env, root_player)

        # possible item moves
        candidates = self.get_candidates(env, player, item) or [None]
        # possible player moves
        base_moves = env.moves(player)
        # if we are the player in this recursion, handle MAX
        is_max = (player == root_player)
        best_score = float("-inf") if is_max else float("inf")

        for cell in candidates:
            # for each move in valid moves 
            # if the player has a wall and the current cell is adjacent to the player we filter it out
            valid_moves = [m for m in base_moves if not (item == WALL and m == cell)]
            if not valid_moves:
                continue

            # ensure if the player is frozen we dont do any extra checks (only checks 1 move instead of potentially 4)
            moves = [valid_moves[0]] if env.frozen[player] > 0 else valid_moves

            for move in moves:
                # create an isolated simulation for each (cell, move) pair so one branch never affects another
                sim = env.clone()
                
                # and start playing on that simulation
                if cell is not None:
                    sim.place_item(item, cell)
                sim.move(player, move)
                
                # turns are (p1draw+place, p2draw+place, p1move, p2move) so after player 2 goes the turn has to end 
                # since the sim will end when turns go over 100 
                if player == 2:
                    sim.end_turn()

                # recurse and hand the board to the opponent (3 - player) and reduce depth 
                score = self.chance_node(sim, depth - 1, 3 - player, root_player)
                # minimax backup
                if is_max:
                    best_score = max(best_score, score)
                else:
                    best_score = min(best_score, score)

        # prevent inf and -inf from leaking up the tree
        if best_score in (float("-inf"), float("inf")):
            return self.evaluate(env, root_player)
        return best_score

    # return the best cell to place the item 
    def choose_item(self, env, player, item):
        candidates = self.get_candidates(env, player, item)
        if not candidates:
            return None

        base_moves = env.moves(player)
        best_score = float("-inf")
        best_cell = candidates[0]

        # evaluate every (cell, move) pair for the best score 
        for cell in candidates:
            # ensure no invalid moves
            valid_moves = [m for m in base_moves if not (item == WALL and m == cell)]
            if not valid_moves:
                continue
            moves = [valid_moves[0]] if env.frozen[player] > 0 else valid_moves

            for move in moves:
                # create simulation
                sim = env.clone()
                sim.place_item(item, cell)
                sim.move(player, move)

                if player == 2:
                    sim.end_turn()

                # get avg score of board state before the next item is drawn
                score = self.chance_node(sim, self.depth - 1, 3 - player, player)
                
                if score > best_score:
                    # update scores and cell if they are better than the previous ones
                    best_score = score
                    best_cell = cell

        return best_cell

    # returns best move for the agent 
    def choose_move(self, env, player):
        if env.frozen[player] > 0:
            return env.moves(player)[0]

        # similar to choose_item, finds best score based on opponents item draw expected value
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


# -----------------------------------------------------------------------------------------------------------------------------------

# Monte Carlo Tree Search

# -----------------------------------------------------------------------------------------------------------------------------------

# each node represents a board state after one specific action
class MCTSNode:
    def __init__(self, env, player, parent=None, action=None, untried_actions=None):
        self.env = env
        self.player = player # player who took action to create this node
        self.parent = parent 
        self.action = action
        
        self.wins = 0.0
        self.visits = 0
        self.children = []
        self.untried_actions = untried_actions if untried_actions is not None else []

    def is_fully_expanded(self):
        return len(self.untried_actions) == 0

    def best_child(self, c=1.41):
        # UCB1 formula (exploitation + exploration)
        return max(self.children, key=lambda child: (child.wins / child.visits) + c * (math.sqrt(math.log(self.visits) / child.visits))) 

class MCTSAgent:
    def __init__(self, iterations=50): 
        # default 50 iterations to keep runtime decent
        self.iterations = iterations
        self.name = f"MCTS ({iterations} iterations)"

    def _is_legal_wall(self, env, cell):
        x, y = cell

        # store whatever was in that cell previously 
        old_val = env.grid[y][x]

        # uses the same technique the environment does to see if the wall is legal
        env.grid[y][x] = WALL
        ok = bool(env.BFS(env.pos[1]) and env.BFS(env.pos[2]))
        env.grid[y][x] = old_val

        # if there is a legal path for both players, the wall placement is ok
        return ok

    # get candidate placements for current item
    def _get_candidates(self, env, player, item):
        # dash or trap
        if item != WALL:
            valid = env.placeable_cells(item)
            if not valid:
                return []
            
            # target the agent if the item is a dash, otherwise the opponent 
            target = player if item == DASH else (3 - player)
            path = env.BFS(env.pos[target])
            
            # get all cells in path that are also in valid
            candidates = [cell for cell in path if cell in valid]

            # first 6 candidates
            return candidates[:6] if candidates else valid[:6]

        # IF WE ARE LOOKING TO PLACE A WALL
        # only test tiles along the opponents route instead of all 81 cells
        open_cells = set(env.placeable_cells(TRAP))
        if not open_cells:
            return []

        # opponents path from their pos to the goal
        path = env.BFS(env.pos[3 - player])
        candidates = []
        
        for cell in path:
            # if the cell is along the opponents route and its legal
            if cell in open_cells and self._is_legal_wall(env, cell):
                candidates.append(cell)
                # first 6
                if len(candidates) == 6:
                    break
        if candidates:
            return candidates

        # fallback if we cant find any candidates
        for cell in random.sample(list(open_cells), min(6, len(open_cells))):
            if self._is_legal_wall(env, cell):
                candidates.append(cell)
        return candidates
    
    
    def _rollout_move(self, sim, player):
        # grab valid moves and make sure the player isnt in a frozen state
        valid_moves = sim.moves(player)
        if sim.frozen[player] > 0:
            sim.move(player, valid_moves[0])
            return

        # 80 / 20 branch
        # follows shortest path BFS 80% of the time
        # follows random valid move 20% of the time to prevent endless loops
        if random.random() < 0.8:
            path = sim.BFS(sim.pos[player])
            if path and path[0] in valid_moves:
                sim.move(player, path[0])
                return

        sim.move(player, random.choice(valid_moves))


    def _rollout_place(self, sim, player):
        # grab a random item
        item = random.choice(ITEMS)

        # shortcut to find every open non goal cell without calling BFS 
        open_cells = sim.placeable_cells(TRAP)
        if not open_cells:
            return
        if item != WALL:
            # place on a random valid cell
            sim.place_item(item, random.choice(open_cells))
            return

        # if we do have a wall
        # pick up to 5 distinct cells and test them, picking the first valid one
        for cell in random.sample(open_cells, min(5, len(open_cells))):
            if self._is_legal_wall(sim, cell):
                sim.place_item(WALL, cell)
                return


    # fast forward simulated game 
    # giving _search a w/l result (1,2,0) to backprop up the tree
    def rollout(self, env, next_player, phase):
        sim = env.clone()

        if sim.winner is None:
            if phase == "place":
                # run rollout place for the players who havent gone yet
                for p in range(next_player, 3):
                    self._rollout_place(sim, p)
                # then moves for both / all players 
                for p in (1, 2):
                    if sim.winner is not None:
                        break
                    self._rollout_move(sim, p)
                # and ends turn
                sim.end_turn()

            elif phase == "move":
                # move for the players who havent gone yet
                for p in range(next_player, 3):
                    if sim.winner is not None:
                        break
                    self._rollout_move(sim, p)
                # and end turn
                sim.end_turn()

        turns = 0
        # simulates up to 12 rounds
        while sim.winner is None and turns < 12:
            # both players place an item
            for p in (1, 2):
                self._rollout_place(sim, p)
            # both players take an 80/20 step
            for p in (1, 2):
                if sim.winner is not None:
                    break
                self._rollout_move(sim, p)
            sim.end_turn()
            turns += 1

        # if someone actually reached goal in the 12 move simulation
        if sim.winner is not None:
            return sim.winner

        # if no one reached goal, return the winner based on the players BFS shortest path to the goal
        d1 = len(sim.BFS(sim.pos[1]))
        d2 = len(sim.BFS(sim.pos[2]))
        if d1 < d2:
            return 1
        elif d2 < d1:
            return 2
        return 0

    def _get_actions(self, env, actor, phase, item=None):
        if env.winner is not None:
            # theres a winner, no actions to be taken
            return []
        
        if phase == "place":
            # grab candidates for where the item can go 
            return self._get_candidates(env, actor, item) or [None]

        # otherwise phase == 'move' and we want the valid move actions
        valid = env.moves(actor)
        if not valid:
            return []
        return [valid[0]] if env.frozen[actor] > 0 else valid

    # clone the environment and move the actors through the environment
    # where 'actor' is the player (1,2) and 'action' is a position (x, y)
    def _advance_state(self, env, actor, phase, action, item=None):
        sim = env.clone()

        if phase == "place": 
            # place the item in the sim if available
            if action is not None:
                sim.place_item(item, action)
            if actor == 1: # if player1, give the board to player2 to see what they do
                return sim, 2, "place"
            return sim, 1, "move" # otherwise it was player2 and we give the board back to p1
        else: # phase == move
            sim.move(actor, action)
            if actor == 1: # similarily, pass the turn on
                return sim, 2, "move"
            sim.end_turn()
            return sim, 1, "place"

    # run the whole mcts lifecycle using node as a pointer 
    # goes down the tree during selection -> steps to a newly created child -> walks back up the root (backprop)
    def _search(self, env, root_player, start_phase, root_actions, root_item=None):
        # node with clone so any tree mutations will never modify the live environment
        root = MCTSNode(env.clone(), player=None, untried_actions=list(root_actions))

        root.next_actor = root_player
        root.next_phase = start_phase
        root.next_item = root_item

        for _ in range(self.iterations):
            # SELECTION
            node = root
            # 3 stopping conditions
            #   - node still has untried actions
            #   - node is a dead end
            #   - node is in a terminal state (winner)
            while node.is_fully_expanded() and node.children and node.env.winner is None:
                node = node.best_child() # picks best child based on UCB1 (upper confidence bound)

            # EXPANSION
            if node.untried_actions and node.env.winner is None:
                # randomly choose an untried action and remove it from untried_actions
                action = node.untried_actions.pop(random.randrange(len(node.untried_actions)))
                actor = node.next_actor
                phase = node.next_phase
                item = node.next_item

                # advances the board and get next players and actions
                next_env, next_actor, next_phase = self._advance_state(
                    node.env, actor, phase, action, item
                )

                # update item if the next phase is a 'place'
                next_item = random.choice(ITEMS) if next_phase == "place" else None
                next_actions = self._get_actions(next_env, next_actor, next_phase, next_item)

                # initialize child and link to the tree to be used for simulation and backpropAgation
                child = MCTSNode(
                    next_env,
                    player=actor, # records who just made the action
                    parent=node,
                    action=action,
                    untried_actions=next_actions,
                )
                child.next_actor = next_actor 
                child.next_phase = next_phase
                child.next_item = next_item

                node.children.append(child)
                node = child

            # SIMULATION
            # pass into the simulation to see what happens (in < 12 rounds)
            winner = self.rollout(node.env, node.next_actor, node.next_phase)

            # BACKPROP
            while node is not None:
                node.visits += 1
                if node.player is not None:
                    if winner == node.player:
                        node.wins += 1.0
                    elif winner == 0:
                        node.wins += 0.5
                node = node.parent # walk back up the tree from the expanded leaf
        
        if not root.children:
            return root_actions[0]

        # select the root child explored the most times and return the action (x, y)
        return max(root.children, key=lambda c: c.visits).action
    

    def choose_item(self, env, player, item):
        # grab candidate actions/positions
        actions = self._get_candidates(env, player, item)
        
        if not actions:
            return None

        # if theres only 1 option take it and dont bother searching to save time
        if len(actions) == 1:
            return actions[0]
        # otherwise do a full search/sim to find the best place
        return self._search(env, player, "place", actions, root_item=item)

    def choose_move(self, env, player):
        # similarly to above
        valid_moves = env.moves(player)

        # if theres no reason to search (only 1 valid move, frozen/cant move) take the simplest option
        if env.frozen[player] > 0 or len(valid_moves) == 1:
            return valid_moves[0]

        # search / sim to find the best move
        return self._search(env, player, "move", valid_moves) 