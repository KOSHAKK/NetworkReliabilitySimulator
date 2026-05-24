# Network Reliability Simulator

A desktop application for calculating and comparing the reliability of common network topologies. The simulator helps estimate how likely a network is to keep working when its nodes, channels, or central device may fail.

The project is written in Python and uses Tkinter for the graphical interface. Matplotlib is used for charts.

## What The Program Does

Network Reliability Simulator can:

- calculate reliability for one selected topology;
- compare several topologies with the same input parameters;
- build a table that shows how reliability changes as the number of nodes grows;
- draw a reliability chart for visual analysis;
- run Monte Carlo simulation and compare it with formula-based results;
- import input data from `.txt` or `.csv` files;
- export results to `.txt` or `.csv`.

Supported topologies:

- Star
- Ring
- Bus
- Tree

## Why It Is Useful

Network design is always a tradeoff between cost, simplicity, and fault tolerance. This program gives a quick way to test how different structures behave when component reliability changes.

It is useful for:

- studying network reliability basics;
- comparing topology behavior before choosing a design;
- coursework, lab work, or demonstrations;
- checking how node count affects the final probability of successful network operation;
- seeing the difference between analytical calculation and random simulation.

## How It Works

The application takes these input values:

- `n` - number of nodes;
- `Pv` - reliability of one node;
- `Pk` - reliability of one communication channel;
- `Pc` - reliability of the central device, used for the star topology;
- `experiments` - number of Monte Carlo experiments.

The program then calculates reliability with topology-specific formulas. For simulation mode, it randomly generates many network states and counts how often the whole network remains operational.

## Installation

Requirements:

- Python 3.10 or newer;
- Tkinter, usually included with Python;
- Matplotlib.

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running The App

Start the simulator with:

```bash
python NetworkReliabilitySimulator.py
```

After launch, choose a topology, enter reliability values from `0` to `1`, and click the action you need.

## Import Format

The app can import input values from `.txt` and `.csv` files.

Example `.txt` file:

```txt
topology=star
n=5
pv=0.95
pk=0.90
pc=0.98
experiments=10000
```

Example `.csv` file:

```csv
topology,n,pv,pk,pc,experiments
star,5,0.95,0.90,0.98,10000
```

The program also accepts Ukrainian topology names in imported files, such as `зірка`, `кільце`, `шина`, and `дерево`.

## Output

Depending on the selected action, the simulator can show:

- a single reliability value;
- a comparison of all supported topologies;
- a table for node counts from 2 to 15;
- a chart of reliability trends;
- Monte Carlo simulation results;
- exported reports in TXT or CSV format.

## Project Structure

```txt
NetworkReliabilitySimulator.py   Main application source code
requirements.txt                 Python dependencies
README.md                        Project documentation
```

## A Nice Detail

The simulator is small enough to read in one file, but it still has several practical features: GUI controls, validation, file import/export, analytical formulas, random simulation, and charting. That makes it a compact example of how math, programming, and real network engineering ideas can meet in one coursework project.

## License

No license file is included yet. Add one before distributing or reusing the project publicly.
