# Crystal Cave Explorer: Agents and Search in a 2D Grid World

**COMP9016 Knowledge Representation, Assignment 1** (MTU, Department of Computer Science)
Manav Sharma

In this project I built a 2D task environment called the *Crystal Cave*. I put three agent types in it and compared how they perform as the world grows. I then framed the cave as a formal search problem and benchmarked six search algorithms on it: three uninformed and three informed.

## Repository contents

| File | Description |
| --- | --- |
| `game.py` | All code for Q1.1 and Q1.2 in a single file. |
| `Project Description.pdf` | The report, with the PEAS descriptions, results tables and discussion. |

## Assignment brief

The assignment assesses three learning outcomes:

- **LO1:** Appraise domain-specific formalisms used in knowledge representation schemes.
- **LO2:** Compare and contrast current knowledge representation approaches in AI systems.
- **LO3:** Select, apply and evaluate a knowledge representation scheme for a specified domain.

It has two parts:

1. **Q1.1 Building your world.** Create a 2D world that hosts a game. Define the task environment and when the game is complete. Implement three different agent types and give a PEAS description for each. Critique each agent's advantages and disadvantages, show where it performs well or badly, and evaluate how it copes with worlds of different sizes.
2. **Q1.2 Searching your world.** Formulate a problem statement with an initial state, actions, a transition model, a goal test and a path cost. Implement three uninformed and three informed search techniques, then discuss how appropriate each one is and what results it gave.

Submission requirements: one `.py` file in which the two questions are wrapped in two functions called at the end of the file, and a report of at most 1,500 words and 7 pages in PDF. Code may use the [AIMA Python](https://github.com/aimacode/aima-python) libraries, imported from the parent directory.

## Q1.1: The Crystal Cave world

The world is an N×N grid, loosely inspired by the Wumpus World. The agent starts at the entrance `(0, 0)`. Its goal is to find the **crystal**, pick it up and return to the entrance to **exit**.

| Object | Effect |
| --- | --- |
| Crystal | +100 when grabbed. Exiting with it gives another +100 and wins the game. |
| Magic Rope | +5 when grabbed. It cancels the penalty of one weak floor. |
| Dragon | −10 for stepping on its tile. Adjacent cells give a `rumble` percept. |
| Weak Floor | −10 for stepping on one (unless the rope absorbs it). Adjacent cells give a `crack` percept. |

- Every action costs −1, and walking into a wall costs an extra −1 (the agent gets a `bump` percept).
- The agent never dies, so its score can go negative.
- A game ends when the agent exits with the crystal or when it reaches the step limit: 80 steps on a 3×3 grid, 100 on 4×4 and 150 on 5×5.
- The positions of the dragon, crystal, rope and weak floors are random in every trial. The seed is fixed so that all three agents face the same layouts.

### Agents

All three agents share the same PEAS base:

- **Performance:** the total score, where finishing sooner scores higher.
- **Environment:** the bounded grid with its reward and penalty tiles.
- **Actuators:** move north, south, east or west; grab the crystal; grab the rope; exit.
- **Sensors:** `rumble`, `crack`, `sparkle`, `rope_visible`, `bump`, the agent's location and inventory, and whether it is at the entrance.

| Agent | Behaviour |
| --- | --- |
| **Simple Reflex** | Uses condition–action rules on the current percept only: grab whatever is here, exit if possible, otherwise move at random. It has no memory. |
| **Model-Based** | Keeps internal state (its position and what it carries). Once it holds the crystal, it moves greedily back toward the entrance. |
| **Goal-Based** | Once it knows where the crystal is, it uses **breadth-first search** (AIMA's `breadth_first_graph_search`) to plan the shortest path. After grabbing the crystal, it plans the shortest path back to the entrance. |

### Results (3 trials per size)

| World | Agent | Wins | Avg Score | Avg Steps |
| --- | --- | --- | --- | --- |
| 3×3 | Simple Reflex | 3/3 | −108.00 | 73.00 |
| 3×3 | Model-Based | 3/3 | 151.33 | 19.67 |
| 3×3 | Goal-Based | 3/3 | 122.67 | 19.33 |
| 4×4 | Simple Reflex | 1/3 | −102.33 | 93.67 |
| 4×4 | Model-Based | 3/3 | 114.00 | 32.33 |
| 4×4 | Goal-Based | 3/3 | 101.33 | 37.00 |
| 5×5 | Simple Reflex | 2/3 | −34.33 | 90.00 |
| 5×5 | Model-Based | 2/3 | −55.00 | 64.00 |
| 5×5 | Goal-Based | 3/3 | 84.67 | 50.67 |

The reflex agent wanders and scales worst. The model-based agent does well on small grids but starts to fail at 5×5. The goal-based agent was the only one to win every trial, and planning helps it most on the largest grid.

## Q1.2: Searching the world

### Problem formulation

- **Initial state:** the entrance `(0, 0)`.
- **Actions:** `MOVE_NORTH`, `MOVE_SOUTH`, `MOVE_EAST` and `MOVE_WEST`.
- **Transition model:** a move goes to the adjacent cell if that cell is inside the grid. Otherwise the agent stays where it is.
- **Goal test:** the agent is on the crystal's cell.
- **Path cost:** 1 per move. The heuristic is Manhattan distance, which is admissible for movement in four directions.

The benchmark uses a 5×5 world with seed 42, which places the crystal at `(0, 4)`.

### Algorithms and results

| Type | Algorithm | Path Length (states) | Cost |
| --- | --- | --- | --- |
| Uninformed | Breadth-First (graph) | 5 | 4 |
| Uninformed | Depth-First (graph) | 5 | 4 |
| Uninformed | Uniform Cost | 5 | 4 |
| Informed | Greedy Best-First | 5 | 4 |
| Informed | A* | 5 | 4 |
| Informed | Hill Climbing | 1 (final state only) | N/A |

The route to the goal is a straight, unobstructed corridor, so every complete method found the same optimal path. Depth-first search matched it only by chance. AIMA's `hill_climbing` returns only the final state, so it reports no path. The report explains why these methods would diverge on grids with obstacles or weighted tiles. In particular, uniform-cost search and A* would avoid penalty tiles if those tiles were given a higher cost. The report concludes that BFS is the reliable baseline and A* is the best general informed choice.

## Running the code

The script expects the [AIMA Python](https://github.com/aimacode/aima-python) repository to be in the **parent directory**, because it imports `agents` and `search` from there. Place it in a subfolder of the AIMA repository and run:

```bash
cd aima-python/<this-folder>
python game.py
```

This runs `question_1_1()`, which plays the agent trials, and then `question_1_2()`, which runs the search benchmark.

## Acknowledgements

The search algorithms (`breadth_first_graph_search`, `depth_first_graph_search`, `uniform_cost_search`, `greedy_best_first_graph_search`, `astar_search`, `hill_climbing`) and the `Problem` base class come from [aima-python](https://github.com/aimacode/aima-python), the code accompanying Russell & Norvig, *Artificial Intelligence: A Modern Approach*. The environment, game objects, agents, problem formulations and experiment harness were written for this assignment.
