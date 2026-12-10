# Aidan Legault
# 101303642


# 9 x 9 grid (odd width for even start -> goal positions)


from env import *
from agents import *



import random
import time
import itertools
from env import GridRaceEnv, WALL, TRAP, DASH, ITEMS

ITEM_NAMES = {WALL: "WALL", TRAP: "TRAP", DASH: "DASH"}


def show_step(env, message, render=True, delay=0.15, manual=False):
    if not render:
        return
    # Moves cursor to top-left and clears screen without wiping scrollback or flashing
    print("\033[H\033[J", end="", flush=True)
    print(f"=== Turn {env.turn} ===")
    print(message)
    print()
    env.render()
    if manual:
        input("\nPress Enter for next step...")
    else:
        time.sleep(delay)


def play(p1, p2, render=True, delay=0.15, manual=False):
    env = GridRaceEnv()
    agents = {1: p1, 2: p2}

    show_step(env, "Starting board", render, delay, manual)

    try:
        while env.winner is None:
            # Phase 1: Item placement
            for player in (1, 2):
                item = random.choice(ITEMS)
                item_name = ITEM_NAMES.get(item, str(item))
                pos = agents[player].choose_item(env, player, item)

                if pos is not None:
                    env.place_item(item, pos)
                    msg = f"[Placement] P{player} ({agents[player].name}) drew {item_name} -> {pos}"
                else:
                    msg = f"[Placement] P{player} ({agents[player].name}) drew {item_name} (no valid tile)"

                show_step(env, msg, render, delay, manual)

            # Phase 2: Movement
            for player in (1, 2):
                if env.winner is not None:
                    break

                was_frozen = env.frozen[player] > 0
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

    except ValueError as e:
        print(f"\n--- CRASHED ON TURN {env.turn}: {e} ---")
        print(f"P1 pos={env.pos[1]} frozen={env.frozen[1]} | P2 pos={env.pos[2]} frozen={env.frozen[2]}")
        env.render()
        raise

    if render:
        print(f"\nGame Over! Winner: Player {env.winner}")
    return env.winner, env.turn

def run_matchup(agent_a_fn, agent_b_fn, games=20):
    wins_a = wins_b = draws = total_turns = 0
    start = time.perf_counter()

    for i in range(games):
        a, b = agent_a_fn(), agent_b_fn()
        p1, p2 = (a, b) if i % 2 == 0 else (b, a)

        winner, turns = play(p1, p2, render=False)
        total_turns += turns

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


def run_tournament(roster, games_per_matchup=20, save_path="tournament_results.txt"):
    total_start = time.perf_counter()
    names = [fn().name for fn in roster]
    stats = {
        name: {"wins": 0, "losses": 0, "draws": 0, "games": 0, "time_sum": 0.0}
        for name in names
    }
    lines = ["=== HEAD-TO-HEAD MATCHUPS ==="]

    for fn_a, fn_b in itertools.combinations(roster, 2):
        na, nb = fn_a().name, fn_b().name
        res = run_matchup(fn_a, fn_b, games=games_per_matchup)

        row = (
            f"{na:15s} vs {nb:15s} | "
            f"{na}: {res['wins_a']:2d} ({res['wins_a']/games_per_matchup:4.0%}) | "
            f"{nb}: {res['wins_b']:2d} ({res['wins_b']/games_per_matchup:4.0%}) | "
            f"Draws: {res['draws']:2d} | Avg Turns: {res['avg_turns']:4.1f} | "
            f"{res['avg_time']:.2f}s/game"
        )
        print(row, flush=True)
        lines.append(row)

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
    ranked = sorted(
        stats.items(),
        key=lambda kv: (kv[1]["wins"] + 0.5 * kv[1]["draws"]) / kv[1]["games"],
        reverse=True,
    )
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

    print("\n".join(lines[leaderboard_start:]))
    with open(save_path, "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    MODE = "tournament"  # Switch to "tournament" to generate full benchmark stats

    if MODE == "demo":
        play(GreedyAgent(), ExpectiminimaxAgent(depth=2), manual=False, delay=0.12)
    else:
        roster = [
            lambda: RandomAgent(),
            lambda: GreedyAgent(),
            lambda: ExpectiminimaxAgent(depth=2),
            lambda: MCTSAgent(iterations=50),
        ]
        run_tournament(roster, games_per_matchup=20)
