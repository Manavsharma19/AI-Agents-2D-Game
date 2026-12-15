"""
Name: Manav Sharma

Crystal Cave Explorer Game 
"""

import sys
import os
import random
from collections import deque

# === Import from AIMA repository  ===
parent_dir = os.path.dirname(os.getcwd())
sys.path.append(parent_dir)

from agents import *
from search import *

# ============================================================
# ENVIRONMENT STRUCTURE 
# ============================================================

class Thing:
    def __init__(self):
        self.location = None

class Agent(Thing):
    def __init__(self, program=None):
        super().__init__()
        self.program = program
        self.performance = 0
        self.bump = False
        self.alive = True

class Environment:
    def __init__(self):
        self.things = []
        self.agents = []

    def add_thing(self, thing, location=(0, 0)):
        # This will place a Thing or Agent into the world
        thing.location = location
        self.things.append(thing)
        if isinstance(thing, Agent):
            self.agents.append(thing)

    def step(self):
        # one simulation step for each agent
        for agent in self.agents:
            if agent.alive:
                action = agent.program(self.percept(agent))
                self.execute_action(agent, action)


# ============================================================
# GAME OBJECTS
# ============================================================

class Dragon(Thing): pass
class Crystal(Thing): pass
class WeakFloor(Thing): pass
class MagicRope(Thing): pass


# ============================================================
# CRYSTAL CAVE ENVIRONMENT
# ============================================================

class CrystalCaveEnvironment(Environment):
    """
    NxN cave world. 
    Agent must collect crystal and return to entrance (0,0).
    Dragon/weak floors cause penalties but not death. 
    Game ends only on success or timeout.
    """

    def __init__(self, size=4, num_weak_floors=3):
        super().__init__()
        self.size = size
        self.num_weak_floors = num_weak_floors
        self.steps = 0
        self.game_over = False
        self.mission_success = False
        self.agent_has_crystal = False
        self.agent_has_rope = False
        self.rope_used = False
        self._generate_cave()

    def _generate_cave(self):
        # randomly place dragon, crystal, rope, and weak floors
        positions = [(i, j) for i in range(self.size) for j in range(self.size)]
        positions.remove((0, 0))


        self.dragon = Dragon();
        self.dragon.location = random.choice(positions); 
        positions.remove(self.dragon.location)  

        self.crystal = Crystal();
        self.crystal.location = random.choice(positions); 
        positions.remove(self.crystal.location)

        self.rope = MagicRope();  
        self.rope.location = random.choice(positions); 
        positions.remove(self.rope.location)
        
        self.weak_floors = []

        for _ in range(min(self.num_weak_floors, len(positions))):
            wf = WeakFloor()
            wf.location = positions.pop(random.randrange(len(positions)))
            self.weak_floors.append(wf)

    def percept(self, agent):
        # what the agent can percieve at current position
        loc = agent.location
        adj = self._get_adjacent(loc)   #Stores the agent's adjacent positions
        return {
            'rumble': self.dragon.location in adj,
            'crack': any(wf.location in adj for wf in self.weak_floors),
            'sparkle': self.crystal and self.crystal.location == loc and not self.agent_has_crystal,
            'rope_visible': self.rope and self.rope.location == loc and not self.agent_has_rope,
            'bump': agent.bump,
            'has_crystal': self.agent_has_crystal,
            'has_rope': self.agent_has_rope,
            'at_entrance': loc == (0, 0),
            'location': loc
        }

    def execute_action(self, agent, action):
        # apply action and update score
        if self.game_over:
            return

        self.steps += 1
        reward = -1  #  step cost
        loc = agent.location
        agent.bump = False

        if action in ['MOVE_NORTH', 'MOVE_SOUTH', 'MOVE_EAST', 'MOVE_WEST']:
            new_loc = self._get_new_location(loc, action)
            if new_loc is None:
                agent.bump = True
                reward -= 1  # bump penalty
            else:
                agent.location = new_loc
                # penalties on danger tiles 
                if agent.location == self.dragon.location:
                    reward -= 10
                elif any(wf.location == agent.location for wf in self.weak_floors):
                    if self.agent_has_rope and not self.rope_used:
                        self.rope_used = True  # survivs once using rope - No penalty
                    else:
                        reward -= 10

        elif action == 'GRAB_CRYSTAL' and self.crystal and agent.location == self.crystal.location:
            self.agent_has_crystal = True
            reward += 100

        elif action == 'GRAB_ROPE' and self.rope and agent.location == self.rope.location:
            self.agent_has_rope = True
            reward += 5

        elif action == 'EXIT' and agent.location == (0, 0):
            if self.agent_has_crystal:
                self.mission_success = True
                self.game_over = True
                reward += 100
                print(f" SUCCESS! Agent escaped with the crystal! Score: {agent.performance + reward}")
            else:
                reward -= 1
                print(" Cannot exit without the crystal!")

        agent.performance += reward

    def _get_adjacent(self, loc):
        # positions one move away
        x, y = loc
        adj = []
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.size and 0 <= ny < self.size:
                adj.append((nx, ny))
        return adj

    def _get_new_location(self, loc, action):
        # compute new position after moving (or None if off-grid)
        x, y = loc
        moves = {'MOVE_NORTH': (-1, 0), 'MOVE_SOUTH': (1, 0), 'MOVE_EAST': (0, 1), 'MOVE_WEST': (0, -1)}
        dx, dy = moves.get(action, (0, 0))
        nx, ny = x + dx, y + dy
        if 0 <= nx < self.size and 0 <= ny < self.size:
            return (nx, ny)
        return None

    def display(self):
        # print a grid showing current world state
        print("\n" + "=" * (self.size * 4 + 1))
        for i in range(self.size - 1, -1, -1):
            row = "|"
            for j in range(self.size):
                pos = (i, j)
                cell = "  "
                if any(agent.location == pos for agent in self.agents):
                    cell = " E"
                elif self.dragon.location == pos:
                    cell = " D"
                elif self.crystal and self.crystal.location == pos and not self.agent_has_crystal:
                    cell = " C"
                elif self.rope and self.rope.location == pos and not self.agent_has_rope:
                    cell = " R"
                elif any(wf.location == pos for wf in self.weak_floors):
                    cell = " W"
                elif pos == (0, 0):
                    cell = " X"             #Exit or Entrance
                row += f"{cell} |"
            print(row)
            print("=" * (self.size * 4 + 1))
        if self.agents:
            agent = self.agents[0]
            print(f"Position: {agent.location} | Score: {agent.performance} | Steps: {self.steps}\n")


# ============================================================
# AGENTS (PART 1)
# ============================================================

class SimpleReflexCaveAgent:
    def __init__(self, world_size=4):
        self.last_action = None

    def __call__(self, p):
        # simple current percepts
        if p['at_entrance'] and p['has_crystal']:
            return 'EXIT'
        if p['sparkle']:
            return 'GRAB_CRYSTAL'
        if p['rope_visible']:
            return 'GRAB_ROPE'
        if p['rumble'] or p['crack'] or p['bump']:
            return random.choice(['MOVE_NORTH','MOVE_SOUTH','MOVE_EAST','MOVE_WEST'])
        return random.choice(['MOVE_NORTH','MOVE_SOUTH','MOVE_EAST','MOVE_WEST'])


class ModelBasedCaveAgent:
    def __init__(self, world_size=4):
        self.world_size = world_size
        self.position = (0, 0)
        self.has_crystal = False
        self.has_rope = False

    def __call__(self, p):
        #  Simple model that keeps a minimal internal state and moves toward goals 
        self.position = p['location']
        self.has_crystal = p['has_crystal']
        self.has_rope = p['has_rope']

        if p['at_entrance'] and self.has_crystal:
            return 'EXIT'
        if p['sparkle']:
            return 'GRAB_CRYSTAL'
        if p['rope_visible']:
            return 'GRAB_ROPE'

        # if we have the crystal, try to go closer to entrance
        if self.has_crystal:
            return self._move_toward((0, 0)) 

        # otherwise move randomly
        return random.choice(['MOVE_NORTH','MOVE_SOUTH','MOVE_EAST','MOVE_WEST'])

    def _move_toward(self, target):
        # one-step greedy move toward target
        x, y = self.position
        tx, ty = target
        if tx < x: return 'MOVE_NORTH'
        if tx > x: return 'MOVE_SOUTH'
        if ty < y: return 'MOVE_WEST'
        if ty > y: return 'MOVE_EAST'
        return random.choice(['MOVE_NORTH','MOVE_SOUTH','MOVE_EAST','MOVE_WEST'])


# --------------------
# Goal-Based Agent (uses BFS planning from AIMA search.py)
# --------------------

class CaveProblem(Problem):
    """Search problem for moving on the cave grid between two coordinates."""
    def __init__(self, initial, goal, size):
        super().__init__(initial, goal)
        self.size = size

    def actions(self, state):
        # four-direction movement
        return ['MOVE_NORTH','MOVE_SOUTH','MOVE_EAST','MOVE_WEST']

    def result(self, state, action):
        # apply a move and stay within bounds
        x, y = state
        if action == 'MOVE_NORTH': new = (x - 1, y)
        elif action == 'MOVE_SOUTH': new = (x + 1, y)
        elif action == 'MOVE_EAST':  new = (x, y + 1)
        elif action == 'MOVE_WEST':  new = (x, y - 1)
        else: new = state
        if 0 <= new[0] < self.size and 0 <= new[1] < self.size:
            return new
        return state

    def goal_test(self, state):
        # target coordinate reached
        return state == self.goal

    # Provide value() for hill_climbing
    def value(self, state):
        gx, gy = self.goal
        return -(abs(state[0]-gx) + abs(state[1]-gy))  # larger is better when closer


class GoalBasedCaveAgent(ModelBasedCaveAgent):
    def __init__(self, world_size=4):
        super().__init__(world_size)
        self.plan = []
        self.crystal_location = None

    def __call__(self, p):
        # two sequential goals: reach crystal, then return to entrance
        self.position = p['location']
        self.has_crystal = p['has_crystal']

        if p['sparkle']:
            self.crystal_location = self.position
            return 'GRAB_CRYSTAL'

        if p['rope_visible']:
            return 'GRAB_ROPE'

        # plan to crystal 
        if not self.has_crystal and self.crystal_location and not self.plan:
            self.plan = self._bfs_plan(self.position, self.crystal_location)

        # after collecting, plan home
        if self.has_crystal and not self.plan:
            self.plan = self._bfs_plan(self.position, (0, 0))

        # exit if at entrance with crystal
        if p['at_entrance'] and self.has_crystal:
            return 'EXIT'

        # follow planned path 
        if self.plan:
            return self.plan.pop(0)

        # fallback random move
        return random.choice(['MOVE_NORTH','MOVE_SOUTH','MOVE_EAST','MOVE_WEST'])

    def _bfs_plan(self, start, goal):
        # Using Breadth-First Search from AIMA search.py 
        problem = CaveProblem(start, goal, self.world_size)
        node = breadth_first_graph_search(problem)
        if node:
            return node.solution()   # list of actions like ['MOVE_EAST', 'MOVE_SOUTH', ...etc]
        return []


# ====================================================================================================================
# PART 1 — AGENT TRIALS
# ====================================================================================================================

def run_agent_trials():

    random.seed(42)     # To keep a fixed randomness for each agent amd run fair trials
    print("="*70)
    print("PART 1 - AGENT TRIALS")
    print("\n Welcome to the Game - Crystal Cave Explorer ")
    print("="*70)

    agent_types = [
        ("Simple Reflex Agent", SimpleReflexCaveAgent),
        ("Model-Based Agent",   ModelBasedCaveAgent),
        ("Goal-Based Agent",    GoalBasedCaveAgent)
    ]

    world_sizes = [3, 4, 5]

    for size in world_sizes:
        max_steps = 80 if size == 3 else 100 if size == 4 else 150
        
        print(f"\n### World Size: {size}x{size} ###")
        
        for name, AgentClass in agent_types:
            print(f"\nTesting {name}")
            wins = total_score = total_steps = 0
            for trial in range(3):
                print(f"--- Trial {trial + 1}/3 ---")
                env = CrystalCaveEnvironment(size=size)
                agent_prog = AgentClass(world_size=size)
                agent = Agent(agent_prog)
                env.add_thing(agent)
                env.display()
                while not env.game_over and env.steps < max_steps:
                    env.step()
                result = "SUCCESS" if env.mission_success else "FAILED"
                print(f" Result: {result}")
                print(f" Final Score: {agent.performance}")
                print(f" Steps Taken: {env.steps}")
                print("-" * 50)
                if env.mission_success: wins += 1
                total_score += agent.performance
                total_steps += env.steps
            print(f"SUMMARY: {name} | Wins: {wins}/3 | Avg Score: {total_score/3:.2f} | Avg Steps: {total_steps/3:.2f}")
        print("="*70)


# ===================================================================================================================
# PART 2 — SEARCHING THE WORLD
# ===================================================================================================================

class CaveSearchProblem(Problem):
    """Formulation of the search problem for reaching the crystal on the grid."""
    def __init__(self, initial, goal, size):
        # initial: starting coordinate
        # goal: crystal coordinate (x,y)
        # size: grid size
        super().__init__(initial, goal)
        self.size = size

    def actions(self, state):
        # available moves
        return ['MOVE_NORTH','MOVE_SOUTH','MOVE_EAST','MOVE_WEST']

    def result(self, state, action):
        # deterministic transition model
        x, y = state
        if action == 'MOVE_NORTH': new = (x - 1, y)
        elif action == 'MOVE_SOUTH': new = (x + 1, y)
        elif action == 'MOVE_EAST':  new = (x, y + 1)
        elif action == 'MOVE_WEST':  new = (x, y - 1)
        else: new = state
        if 0 <= new[0] < self.size and 0 <= new[1] < self.size:
            return new
        return state

    def goal_test(self, state):
        # goal is reaching the crystal location
        return state == self.goal

    def path_cost(self, c, state1, action, state2):
        # unit step cost so shortest path == lowest cost
        return c + 1

    # Value for hill climbing  
    def value(self, state):
        gx, gy = self.goal
        return -(abs(state[0]-gx) + abs(state[1]-gy))


def manhattan(p, q):
    # Manhattan distance between two grid points
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def run_single_search(problem, algo_name, algo_fn, heuristic=None, mode=None):
    """Run one algorithm and return a result dict (compatible with multiple AIMA versions)."""
    if heuristic is None:
        node = algo_fn(problem)
    else:
        if mode in ("greedy", "astar"):
            node = algo_fn(problem, lambda n: heuristic(n.state, problem.goal))
        else:
            node = algo_fn(problem)  

    if node is None:
        return {'algorithm': algo_name, 'path': None, 'path_len': None, 'cost': None}

    try:
        actions = node.solution()                 # list of actions
        path_nodes = [n.state for n in node.path()]
        cost = getattr(node, 'path_cost', len(actions))
    except AttributeError:
        # Fallback 
        actions = []
        path_nodes = getattr(node, 'state', node)
        cost = None

    if isinstance(path_nodes, tuple):
        path_nodes = [path_nodes]

    return {'algorithm': algo_name, 'path': path_nodes, 'path_len': len(path_nodes) if path_nodes else 0, 'cost': cost}

def run_search_benchmark():
    print("\n\n" + "="*70)
    print("\n\nPART 2 - SEARCH BENCHMARK\n")
    print("\n\n" + "="*70)

    print("\nSearching Your World — Uninformed vs Informed")
    print("="*70)

    # fixed seed so all algorithms evaluate the same world
    random.seed(42)

    size = 5  # benchmark size for Part 2
    env = CrystalCaveEnvironment(size=size, num_weak_floors=4)

    start = (0, 0)
    goal = env.crystal.location  # search target is the crystal location
    print(f" Grid Size: {size}x{size} | Start: {start} | Crystal: {goal}")

    problem = CaveSearchProblem(initial=start, goal=goal, size=size)

    # ---- Running Uninformed Search Algorithms ----
    print("\n-- Uninformed Search --")
    bfs_res = run_single_search(problem, "Breadth-First Search", breadth_first_graph_search)      
    dfs_res = run_single_search(problem, "Depth-First Search",  depth_first_graph_search)         
    ucs_res = run_single_search(problem, "Uniform Cost Search", uniform_cost_search)              

    # Print per-algorithm summaries
    for res in [bfs_res, dfs_res, ucs_res]:
        print(f"\nAlgorithm: {res['algorithm']}")
        print(f"Path found: {res['path']}")
        print(f"Path length: {res['path_len']}")
        print(f"Path cost: {res['cost']}")
        print("-"*38)

    # ---- Runnig Informed Search Algorithms ----
    print("\n-- Informed Search --")
    # ---- Informed Search ----
    heuristic = lambda s, g: manhattan(s, g)

    greedy_res = run_single_search(problem, "Greedy Best-First",
                                   greedy_best_first_graph_search, heuristic, mode="greedy")

    astar_res = run_single_search(problem, "A* Search",
                                  astar_search, heuristic, mode="astar")

    hill_res = run_single_search(problem, "Hill Climbing",
                                 hill_climbing)  # hill climbing uses problem.value()

    for res in [greedy_res, astar_res, hill_res]:
        print(f"\nAlgorithm: {res['algorithm']}")
        print(f"Path found: {res['path']}")
        print(f"Path length: {res['path_len']}")
        print(f"Path cost: {res['cost']}")
        print("-"*38)

    # ---- Final Comparison Table ----
    print("\nSUMMARY TABLE")
    print("="*70)
    header = f"{'Algorithm':<24} | {'Path Length':<12} | {'Cost':<6}"
    print(header)
    print("-"*70)

    all_results = [bfs_res, dfs_res, ucs_res, greedy_res, astar_res, hill_res]
    for res in all_results:
        alg = res['algorithm']
        plen = res['path_len'] if res['path_len'] is not None else 'N/A'
        cost = res['cost'] if res['cost'] is not None else 'N/A'
        print(f"{alg:<24} | {str(plen):<12} | {str(cost):<6}")

    print("="*70)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == '__main__':

    run_agent_trials()

    run_search_benchmark()
