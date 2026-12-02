# Aidan Legault
# 101303642


# 9 x 9 grid (odd width for even start -> goal positions)


from env import *
from agents import *

def play(agent1, agent2, render=True):
    env = GridRaceEnv()
    agents = {1: agent1, 2: agent2}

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

greedyAgent = GreedyAgent()
randomAgent = RandomAgent()

play(greedyAgent, randomAgent)