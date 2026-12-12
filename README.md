Aidan Legault
101303642
COMP 3106 Project Implementation

# I. Overview
The project runs like an abstraction of the game Ultimate Chicken Horse where players race across a map, placing objects to deter each other or help themselves win faster. It runs like Quoridor but with more depth than move and place (i.e., the stochastic element). The goal is for 2 agents to race across a 9x9 grid to reach the goal first, and each round is in 4 phases: 

1. P1 draws and places an item 
2. P2 draws and places an item 
3. P1 moves 
4. P2 moves
    
All items have 1/3 chance to be drawn
- WALL -> block movement without obstructions to each players BFS path
- TRAP -> freezes the player for 1 turn
- DASH -> grants an extra move to the player in the agents BFS path

The core question I'm asking is, in a stochastic path blocking grid based environment; is it better to calculate probabilities two steps ahead, simulate sampled futures, or make a greedy move based on the shortest path? And, would the results and rankings carry over to the real game with its full 2D physics engine, or would certain agents prove to work better in that environment compared to this one?

# II. How to Run
(requirements.txt needs no pip install packages) uses Python 3.10+ standard library only.
Extract the .zip file to your preferred destination, open a terminal and make your way into that and using command line arguments you can specify what you would like to see

```bash
python main.py # for the default case, runs a single game between expectiminimax agent (P1) and greedy agent (P2)

python main.py --p1 mcts50 --p2 greedy # runs a single game between 2 specified agents (p1 and p2)

python main.py --tournament --games 20 # run round robin tournament between all available agents (10 matchups with 5 agents) (takes around ~10 minutes)

python main.py --help # for extra help and documentation about the command line arguments (such as available agent args)
```

# III. Structure
main.py
- Run a single game between two agents in the environment
- Run a round robin tournament between all combinations of agents in the environment 

agents.py
- Implementations for RandomAgent, GreedyAgent, MCTSNode, MCTSAgent, and ExpectiminimaxAgent

env.py
- Environment board state
- BFS shortest path solver
- Item placement validation
- Fast cloning 

tournament_results.txt
- Raw log / leaderboard from a n-games benchmark   
(section V. lists results for n=20 [200 games] and n=50 [500 games])

# IV. Agents

RandomAgent
- Uniform random sample of valid placements and moves (baseline agent to compare the others against)

GreedyAgent
- Simply follows the BFS shortest path for all choices 
- Follows its BFS for moves and dash placements
- Follows the opponents BFS for trap placements
- Wall placements to maximize opponents detour (using BFS)

Expectiminimax
- Zero sum search, pairing placements with moves
- Scores leaves with a linear BFS distance and freeze heuristic

Monte-Carlo Tree Search
- 50 iterations vs 100 iterations
- UCB1 tree search (c = 1.41) 
- BFS pruned candidate tiles
- 4-stage turn state machine and 12-turn, 80/20 BFS guided rollouts

# V. Tournament Results

```text
=== HEAD-TO-HEAD MATCHUPS ===
Random          vs Greedy          | Random:  0 (  0%) | Greedy: 20 (100%) | Draws:  0 | Avg Turns:  9.4 | 0.07s/game
Random          vs Expectiminimax / Stochastic Minimax | Random:  0 (  0%) | Expectiminimax / Stochastic Minimax: 20 (100%) | Draws:  0 | Avg Turns:  9.1 | 1.88s/game
Random          vs MCTS (50 iterations) | Random:  0 (  0%) | MCTS (50 iterations): 20 (100%) | Draws:  0 | Avg Turns: 22.1 | 2.73s/game
Random          vs MCTS (100 iterations) | Random:  0 (  0%) | MCTS (100 iterations): 20 (100%) | Draws:  0 | Avg Turns: 18.4 | 4.27s/game
Greedy          vs Expectiminimax / Stochastic Minimax | Greedy:  7 ( 35%) | Expectiminimax / Stochastic Minimax: 13 ( 65%) | Draws:  0 | Avg Turns: 13.7 | 2.32s/game
Greedy          vs MCTS (50 iterations) | Greedy: 16 ( 80%) | MCTS (50 iterations):  4 ( 20%) | Draws:  0 | Avg Turns: 13.9 | 1.83s/game
Greedy          vs MCTS (100 iterations) | Greedy: 14 ( 70%) | MCTS (100 iterations):  6 ( 30%) | Draws:  0 | Avg Turns: 15.2 | 3.86s/game
Expectiminimax / Stochastic Minimax vs MCTS (50 iterations) | Expectiminimax / Stochastic Minimax: 18 ( 90%) | MCTS (50 iterations):  2 ( 10%) | Draws:  0 | Avg Turns: 10.3 | 3.51s/game
Expectiminimax / Stochastic Minimax vs MCTS (100 iterations) | Expectiminimax / Stochastic Minimax: 18 ( 90%) | MCTS (100 iterations):  2 ( 10%) | Draws:  0 | Avg Turns: 11.2 | 5.14s/game
MCTS (50 iterations) vs MCTS (100 iterations) | MCTS (50 iterations):  3 ( 15%) | MCTS (100 iterations): 17 ( 85%) | Draws:  0 | Avg Turns: 22.2 | 8.52s/game

=== OVERALL LEADERBOARD ===
#1 Expectiminimax / Stochastic Minimax | W-L-D: 69-11-0 | Win Rate: 86.2% | Avg Game Time: 3.21s
#2 Greedy          | W-L-D: 57-23-0 | Win Rate: 71.2% | Avg Game Time: 2.02s
#3 MCTS (100 iterations) | W-L-D: 45-35-0 | Win Rate: 56.2% | Avg Game Time: 5.45s
#4 MCTS (50 iterations) | W-L-D: 29-51-0 | Win Rate: 36.2% | Avg Game Time: 4.15s
#5 Random          | W-L-D: 0-80-0 | Win Rate:  0.0% | Avg Game Time: 2.24s

Total Tournament Runtime: 682.54s (11.4 min) across 200 games


=== HEAD-TO-HEAD MATCHUPS ===
Random          vs Greedy          | Random:  0 (  0%) | Greedy: 50 (100%) | Draws:  0 | Avg Turns:  9.3 | 0.06s/game
Random          vs MCTS (50 iterations) | Random:  0 (  0%) | MCTS (50 iterations): 50 (100%) | Draws:  0 | Avg Turns: 21.4 | 3.30s/game
Random          vs MCTS (100 iterations) | Random:  0 (  0%) | MCTS (100 iterations): 50 (100%) | Draws:  0 | Avg Turns: 17.4 | 5.16s/game
Random          vs Expectiminimax  | Random:  0 (  0%) | Expectiminimax: 50 (100%) | Draws:  0 | Avg Turns:  9.0 | 2.17s/game
Greedy          vs MCTS (50 iterations) | Greedy: 39 ( 78%) | MCTS (50 iterations): 11 ( 22%) | Draws:  0 | Avg Turns: 15.4 | 2.48s/game
Greedy          vs MCTS (100 iterations) | Greedy: 28 ( 56%) | MCTS (100 iterations): 22 ( 44%) | Draws:  0 | Avg Turns: 16.7 | 5.21s/game
Greedy          vs Expectiminimax  | Greedy: 13 ( 26%) | Expectiminimax: 37 ( 74%) | Draws:  0 | Avg Turns: 15.6 | 3.14s/game
MCTS (50 iterations) vs MCTS (100 iterations) | MCTS (50 iterations): 21 ( 42%) | MCTS (100 iterations): 29 ( 58%) | Draws:  0 | Avg Turns: 17.4 | 7.47s/game
MCTS (50 iterations) vs Expectiminimax  | MCTS (50 iterations):  3 (  6%) | Expectiminimax: 47 ( 94%) | Draws:  0 | Avg Turns: 12.2 | 4.96s/game
MCTS (100 iterations) vs Expectiminimax  | MCTS (100 iterations):  3 (  6%) | Expectiminimax: 47 ( 94%) | Draws:  0 | Avg Turns: 12.3 | 6.95s/game

=== OVERALL LEADERBOARD ===
#1 Expectiminimax  | W-L-D: 181-19-0 | Win Rate: 90.5% | Avg Game Time: 4.31s
#2 Greedy          | W-L-D: 130-70-0 | Win Rate: 65.0% | Avg Game Time: 2.72s
#3 MCTS (100 iterations) | W-L-D: 104-96-0 | Win Rate: 52.0% | Avg Game Time: 6.20s
#4 MCTS (50 iterations) | W-L-D: 85-115-0 | Win Rate: 42.5% | Avg Game Time: 4.55s
#5 Random          | W-L-D: 0-200-0 | Win Rate:  0.0% | Avg Game Time: 2.67s

Total Tournament Runtime: 2045.93s (34.1 min) across 500 games


```
