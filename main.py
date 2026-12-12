# Aidan Legault
# 101303642


# 9 x 9 grid (odd width for even start -> goal positions)


from env import *
from agents import *

import argparse
import random
import time
import itertools
from env import GridRaceEnv, WALL, TRAP, DASH, ITEMS

ITEM_NAMES = {WALL: "WALL", TRAP: "TRAP", DASH: "DASH"}

# prints current state of the board if render is true 
def show_step(env, message, render=True, delay=0.15, manual=False):
    if not render:
        return

    print("\033[H\033[J", end="", flush=True) # similar to os.system('cls')
    print(f"=== Turn {env.turn} ===")
    print(message) # action log for the current step, shows item placements / agent moves
    print()
    env.render() # draw the game board
    if manual:
        input("\nPress Enter for next step...")
    else:
        time.sleep(delay)

# load the two agents and start the game in the environment 
def play(p1, p2, render=True, delay=0.15, manual=False):
    env = GridRaceEnv() # initiate the environment 
    agents = {1: p1, 2: p2} # initiate agents 

    show_step(env, "Starting board", render, delay, manual)

    # go until someone wins 
    while env.winner is None:
        # random item draw / placement
        for player in (1, 2):
            item = random.choice(ITEMS) # get a random item from the global variable 
            item_name = ITEM_NAMES.get(item, str(item))
            
            pos = agents[player].choose_item(env, player, item) # position of where the agent wants to place their item 

            if pos is not None:
                env.place_item(item, pos) # if valid, place it
                msg = f"[Placement] P{player} ({agents[player].name}) drew {item_name} -> {pos}"
            else:
                msg = f"[Placement] P{player} ({agents[player].name}) drew {item_name} (no valid tile)" # unlucky 

            # render board after each action (place, move)
            show_step(env, msg, render, delay, manual)

        # movement 
        for player in (1, 2):
            if env.winner is not None:
                break

            # only used to print, the env knows if someone is frozen and enforces it there
            was_frozen = env.frozen[player] > 0 

            # choose valid move and move there
            move = agents[player].choose_move(env, player)
            env.move(player, move)

            if was_frozen:
                msg = f"[Move] P{player} ({agents[player].name}) is FROZEN and skips movement"
            elif env.frozen[player] > 0:
                msg = f"[Move] P{player} ({agents[player].name}) stepped to {move} and hit a TRAP!"
            else:
                msg = f"[Move] P{player} ({agents[player].name}) moved to {env.pos[player]}"

            show_step(env, msg, render, delay, manual)

        env.end_turn()

    if render:
        print(f"\nGame Over! Winner: Player {env.winner} ({agents[env.winner].name})")
    return env.winner, env.turn

# run a 20 game matchup between 2 different agents 
def run_matchup(agent_a_fn, agent_b_fn, games=20):
    wins_a = wins_b = draws = total_turns = 0
    start = time.perf_counter()

    for i in range(games):
        # initialize agents as p1 and p2
        a, b = agent_a_fn(), agent_b_fn()
        # swap p1 and p2 every time so theres no first turn bias
        p1, p2 = (a, b) if i % 2 == 0 else (b, a)

        winner, turns = play(p1, p2, render=False)
        total_turns += turns

        # update stat variables 
        if winner == 0:
            draws += 1
        elif (winner == 1 and i % 2 == 0) or (winner == 2 and i % 2 == 1):
            wins_a += 1
        else:
            wins_b += 1

    elapsed = time.perf_counter() - start
    return {
        "wins_a": wins_a,
        "wins_b": wins_b,
        "draws": draws,
        "avg_turns": total_turns / games,
        "avg_time": elapsed / games,
    }

# run tournament style matchup between a roster of agents 
def run_tournament(roster, games_per_matchup=20, save_path="tournament_results.txt"):
    total_start = time.perf_counter()
    names = [fn().name for fn in roster]
    stats = {
        name: {"wins": 0, "losses": 0, "draws": 0, "games": 0, "time_sum": 0.0}
        for name in names
    }
    lines = ["=== HEAD-TO-HEAD MATCHUPS ==="]

    # round robin tournament that tests every unique pair of agents 
    for fn_a, fn_b in itertools.combinations(roster, 2):
        na, nb = fn_a().name, fn_b().name # name agent a, name agent b
        
        res = run_matchup(fn_a, fn_b, games=games_per_matchup) # get stats from the matchups 

        # store those stats
        # p1 vs p2
        # p1 wins / win rate | p2 wins / wr
        # draws | avg turns | avg time
        row = (
            f"{na:15s} vs {nb:15s} | "
            f"{na}: {res['wins_a']:2d} ({res['wins_a']/games_per_matchup:4.0%}) | "
            f"{nb}: {res['wins_b']:2d} ({res['wins_b']/games_per_matchup:4.0%}) | "
            f"Draws: {res['draws']:2d} | Avg Turns: {res['avg_turns']:4.1f} | "
            f"{res['avg_time']:.2f}s/game"
        )
        print(row, flush=True)
        lines.append(row)

        # store the stats in a nested dictionary for easy sorting
        stats[na]["wins"] += res["wins_a"]
        stats[na]["losses"] += res["wins_b"]
        stats[na]["draws"] += res["draws"]
        stats[na]["games"] += games_per_matchup
        stats[na]["time_sum"] += res["avg_time"] * games_per_matchup

        stats[nb]["wins"] += res["wins_b"]
        stats[nb]["losses"] += res["wins_a"]
        stats[nb]["draws"] += res["draws"]
        stats[nb]["games"] += games_per_matchup
        stats[nb]["time_sum"] += res["avg_time"] * games_per_matchup

    leaderboard_start = len(lines)
    lines.append("\n=== OVERALL LEADERBOARD ===")
    # sort the agents from highest to lower based on win rate (# wins + 0.5 * # draws) / # games 
    ranked = sorted(
        stats.items(),
        key=lambda kv: (kv[1]["wins"] + 0.5 * kv[1]["draws"]) / kv[1]["games"],
        reverse=True,
    )

    # go through the agents highest to lowest and calculate stats 
    for rank, (name, s) in enumerate(ranked, 1):
        win_rate = s["wins"] / s["games"]
        avg_t = s["time_sum"] / s["games"]
        summary = (
            f"#{rank} {name:15s} | W-L-D: {s['wins']}-{s['losses']}-{s['draws']} | "
            f"Win Rate: {win_rate:5.1%} | Avg Game Time: {avg_t:.2f}s"
        )
        lines.append(summary)

    total_elapsed = time.perf_counter() - total_start
    total_games = len(list(itertools.combinations(roster, 2))) * games_per_matchup 
    lines.append(
        f"\nTotal Tournament Runtime: {total_elapsed:.2f}s ({total_elapsed / 60:.1f} min) across {total_games} games"
    )

    # then finally print output and write tournament statistics
    print("\n".join(lines[leaderboard_start:]))
    with open(save_path, "w") as f:
        f.write("\n".join(lines) + "\n")


AGENT_MAP = {
    "random": lambda: RandomAgent(),
    "greedy": lambda: GreedyAgent(),
    "mcts50": lambda: MCTSAgent(iterations=50),
    "mcts100": lambda: MCTSAgent(iterations=100),
    "expectiminimax": lambda: ExpectiminimaxAgent(depth=2),
}

# command line args so different options can be run in the terminal 
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--tournament",
        action="store_true",
        help="run full tournament (10 matchups)",
    )
    parser.add_argument(
        "--p1",
        choices=AGENT_MAP.keys(),
        default="expectiminimax",
        help="assign player 1 for demo (default: expectiminimax)",
    )
    parser.add_argument(
        "--p2",
        choices=AGENT_MAP.keys(),
        default="greedy",
        help="assign player 2 for demo (default: greedy)",
    )
    parser.add_argument(
        "--games",
        type=int,
        default=20,
        help="games per matchup in tournament mode (default: 20)",
    )
    parser.add_argument(
        "--manual",
        action="store_true",
        help="manually click to see the next step",
    )
    args = parser.parse_args()

    if args.tournament:
        run_tournament(list(AGENT_MAP.values()), args.games)
    else:
        play(AGENT_MAP[args.p1](), AGENT_MAP[args.p2](), render=True, manual=args.manual)  