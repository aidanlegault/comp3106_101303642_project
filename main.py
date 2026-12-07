# Aidan Legault
# 101303642


# 9 x 9 grid (odd width for even start -> goal positions)


from env import *
from agents import *


import os
import random
import time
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
    return env.winner

'''
def play(agent1, agent2, render=True):
    env = GridRaceEnv()
    agents = {1: agent1, 2: agent2}

    if (render == True):
        env.render()
        input("press for next round")

    while env.winner is None:
        for player in (1, 2):
            item = random.choice([WALL, TRAP, DASH])

            pos = agents[player].choose_item(env, player, item)
            if pos is not None:
                env.place_item(item, pos)

        for player in (1, 2):
            move = agents[player].choose_move(env, player)
            env.move(player, move)
            if env.winner is not None:
                break

        env.end_turn()
        if (render == True):
            env.render()
            input("press for next round")
            
    
    return env.winner
'''
greedyAgent = GreedyAgent()
randomAgent = RandomAgent()
expectiminimaxAgent = ExpectiminimaxAgent() 
mctsAgent = MCTSAgent()

play(mctsAgent, expectiminimaxAgent, manual=False, delay=0.12)
