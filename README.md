*This project has been created as part of the 42 curriculum by eralaima.*

<div align="center">

# Fly-in

</div>

<p align="center">
  <img src="planet_blue.png" width="10%" />
  <img src="planet_orange.png" width="20%" />
  <img src="planet_red.png" width="20%" />
  <img src="planet_yellow.png" width="20%" />
  <img src="hub.png" width="20%" />
</p>

## Description

Fly-in is a project in the 42 cursus that involves routing N drones from a start hub to an end hub in a minimum number of turns,
while taking into account the following constraints: maximum zone capacity, maximum link capacity, restricted zones,
and blocked zones. At the end, it displays the moves per turn, line by line.

### Algorithm choices: Dijkstra

**Dijkstra**'s algorithm solves a more general problem: the graph can be directed, and given a single source vertex, it can compute the shortest paths to all other nodes in the graph.

The principle is simple: the algorithm takes as input **a directed graph** weighted by positive real numbers and a source vertex. It progressively builds a **subgraph** where vertices are ordered by ascending minimum distance from the starting vertex. Distance is defined as the sum of the weights of the traversed edges.

Initially, the distance from each vertex to the source is considered **infinite**, except for the source vertex itself, which has a distance of **zero**. The initial subgraph is the empty set.

During each iteration, a vertex with **the minimum distance** outside the subgraph is selected and added to it. Next, the distances of the newly added vertex's neighbors are updated. The update rule is as follows: **the new distance of a neighbor is the minimum between its current distance** and the **sum of the added vertex's distance plus the weight of the connecting edge**.

This process continues until all vertices are exhausted (or until the target vertex is selected).

However, a single path is insufficient when handling multiple drones, as it causes long queues and increases the number of turns, which contradicts the optimization goal of pathfinding. This is where a **Planner** comes in to create distinct **lanes**.

Two paths form separate lanes if they share no hubs between their divergence point and convergence point. Drones are distributed **cyclically** across the chosen lanes. Each lane receives one drone every two turns, perfectly matching its **2-turn occupancy per drone**, resulting in zero wait time.

### Implementation strategy

This project is structured as follows:

- **Parser**: Matches each line against regular expressions to determine its type (nb_drones, hub, connection, metadata) and routes it to the appropriate parsing function.
- **Exceptions**: Defines ConfigError, which is raised when the map file is invalid (e.g., malformed lines, unknown zones, duplicates, or missing start/end hubs).
- **Elements**: Contains all core classes, including Hub (StartHub or EndHub), Zone, Connection, and Drone.
- **Path Finder**: Implements the pathfinding algorithm using Dijkstra's algorithm.
- **Planner**: Creates distinct lanes for each selected path to optimize routing.
- **Simulation**: Moves the drones turn by turn along their assigned paths while respecting zone and link capacities until all drones have reached the destination.
- **Visualization**: Displays the recorded turns as an animation showing the drones moving across the map

## Instructions

### Installation

To install Fly-in:

Bash
```
git clone <repository>
cd <repository-folder>
```

Run **make install** to install all dependencies specified in ```pyproject.toml```.

### Execution

Several commands are available in the Makefile to run and maintain Fly-in:

- **make run**: Executes the complete application via uv run python.
- **make debug**: Launches interactive line-by-line debugging using pdb.
- **make clean**: Removes temporary cache files and build artifacts.
- **make lint**: Performs static code analysis with flake8 and mypy using flags --warn-return-any, --warn-unused-ignores, --ignore-missing-imports, --disallow-untyped-defs, and --check-untyped-defs.
- **make lint-strict**: Enforces strict type checking by running mypy --strict.

Additional Flags
* **--metrics**: Outputs detailed turn metrics, including zone names, zone capacities, and connection details.
* **--visual**: Opens the Pygame interface to animate the simulation visually.

#### Example input and expected output

Example of input file:

```
nb_drones: 5
start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: roof1 3 4 [zone=restricted color=red]
hub: roof2 6 2 [zone=normal color=blue]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]
hub: tunnelB 7 4 [zone=normal color=red]
hub: obstacleX 5 5 [zone=blocked color=gray]
connection: hub-roof1
connection: hub-corridorA
connection: roof1-roof2
connection: roof2-goal
connection: corridorA-tunnelB [max_link_capacity=2]
connection: tunnelB-goal
```

##### Feature list

- The first line must define the number of drones.
- Each hub line must specify the hub’s type, its name, and its (x, y) coordinates. It can also include optional metadata: a color, a max_drones capacity, and a zone type (restricted, priority, or blocked). If no zone type is given, it defaults to normal.
- Each connection line must specify the names of the two zones it links, separated by a dash (e.g. zone1-zone2). It can also include optional metadata: a max_link_capacity, if no max_link_capacity is given, it defaults to 1.

For this map, if we execute the program, the output looks like:

```
uv run python3 -m  main maps/config.txt
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.14.6)
D1-hub-roof1 D3-corridorA
D1-roof1 D3-tunnelB D4-corridorA
D3-goal D1-roof2 D4-tunnelB D2-hub-roof1 D5-corridorA
D2-roof1 D1-goal D4-goal D5-tunnelB
D5-goal D2-roof2
D2-goal
6
```

With the flag ```--metrics```:
```
uv run python3 -m  main maps/config.txt --metrics
pygame-ce 2.5.8 (SDL 2.32.10, Python 3.14.6)
TOUR:   D1-hub-roof1 D3-corridorA
ZONE hub: [3/5]
ZONE roof1: [1/1]
ZONE corridorA: [1/2]
CONNECTION hub-roof1: [1/1]
CONNECTION corridorA-hub: [1/1]

TOUR:   D1-roof1 D3-tunnelB D4-corridorA
ZONE hub: [2/5]
ZONE roof1: [1/1]
ZONE corridorA: [1/2]
ZONE tunnelB: [1/1]
CONNECTION hub-roof1: [1/1]
CONNECTION corridorA-hub: [1/1]
CONNECTION corridorA-tunnelB: [1/2]

TOUR:   D3-goal D1-roof2 D4-tunnelB D2-hub-roof1 D5-corridorA
ZONE goal: [1/5]
ZONE roof1: [1/1]
ZONE roof2: [1/1]
ZONE corridorA: [1/2]
ZONE tunnelB: [1/1]
CONNECTION hub-roof1: [1/1]
CONNECTION corridorA-hub: [1/1]
CONNECTION roof1-roof2: [1/1]
CONNECTION corridorA-tunnelB: [1/2]
CONNECTION goal-tunnelB: [1/1]

TOUR:   D2-roof1 D1-goal D4-goal D5-tunnelB
ZONE goal: [3/5]
ZONE roof1: [1/1]
ZONE tunnelB: [1/1]
CONNECTION hub-roof1: [1/1]
CONNECTION goal-roof2: [1/1]
CONNECTION corridorA-tunnelB: [1/2]
CONNECTION goal-tunnelB: [1/1]

TOUR:   D5-goal D2-roof2
ZONE goal: [4/5]
ZONE roof2: [1/1]
CONNECTION roof1-roof2: [1/1]
CONNECTION goal-tunnelB: [1/1]

TOUR:   D2-goal
ZONE goal: [5/5]
CONNECTION goal-roof2: [1/1]

6
```

And with the flag ```--visual```:

<p align="center">
  <img src="Background.png" width="100%" />
  <img src="Readme_pic.png" width="100%" />
</p>

#### Documentation of the visual representation features

During visualization, the following controls are available:

- **RETURN**: Transition from the home screen to the simulation.
- **SPACE**: Pause or resume the simulation.
- **Q**: Exit the visualizer.
- **R**: Restart the simulation.
- **LEFT ARROW**: Step forward.
- **RIGHT ARROW**: Step backward.

## Technical choices

## Resources

[Theorie des graphes](https://fr.wikipedia.org/wiki/Th%C3%A9orie_des_graphes) \
[Algo pathfinding](https://fr.wikipedia.org/wiki/Algorithme_de_Dijkstra) \
[Visualizer de algo pathfinding](https://graphisual.app/) \
[Regex en python](https://www.w3schools.com/python/python_regex.asp)

### AI Usage

AI was used for the following tasks:
- Rephrasing and polishing the README
- Generating some graphical assets for the visualization
- Restructuring parts of the code and writing docstrings