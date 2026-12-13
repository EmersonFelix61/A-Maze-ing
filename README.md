*This project has been created as part of the 42 curriculum by emda-sil, adas-nev.*

# A-Maze-Ing

## Description

A-Maze-Ing is a configurable maze generator and solver developed in Python as part of the 42 Porto curriculum.

The project generates random mazes, finds the shortest path between two specified cells, exports the resulting maze using a hexadecimal wall representation, and provides an interactive graphical visualization using MiniLibX.

It supports two generation modes:

- **Perfect:** a connected maze without loops, containing exactly one path between any two accessible cells.
- **Imperfect:** a connected maze with multiple routes and a reduced number of dead ends, suitable for a Pac-Man-like game.

The generation logic is also distributed as an independent Python package named `mazegen`, designed to be reused in future projects without depending on the graphical interface.

### Features

- Iterative Depth-First Search maze generation.
- Breadth-First Search shortest-path resolution.
- Perfect and imperfect maze generation.
- Reproducible generation through random seeds.
- Central "42" pattern made of fully closed cells.
- Hexadecimal maze representation and file export.
- Configuration parsing and error handling.
- Interactive maze regeneration.
- Solution visibility toggle.
- Customizable wall, background and pattern colors.
- Independent, installable Python package.

## Instructions

### Requirements

- Python 3.10 or later.
- GNU Make.
- A Linux graphical environment compatible with the supplied MiniLibX library.
- The system libraries required by MiniLibX.
- Internet access to install Python development dependencies.

The repository includes the MiniLibX 2.2 wheels supplied by 42 for Ubuntu and Fedora.

The Makefile detects the Linux distribution and selects the corresponding wheel.

### Installation

Clone the repository:

```bash
git clone https://github.com/EmersonFelix61/A-Maze-ing.git
cd A-Maze-ing
```

Install the project dependencies:

```bash
make install
```

This command creates a Python virtual environment in `.venv` and installs the required dependencies, including MiniLibX, Flake8 and mypy.

### Execution

Run the application using the default configuration:

```bash
make run
```

To use a different configuration file:

```bash
make run CONFIG=custom_config.txt
```

Alternatively, activate the virtual environment and execute the main script directly:

```bash
source .venv/bin/activate
python3 a_maze_ing.py config.txt
```

The program expects exactly one argument: the path to the configuration file.

### Makefile commands

| Command | Description |
|---|---|
| `make venv` | Create the Python virtual environment if it does not exist |
| `make install` | Create the environment and install project dependencies |
| `make run` | Generate, solve and display the maze |
| `make debug` | Execute the application using the Python debugger |
| `make lint` | Run Flake8 and mypy checks |
| `make clean` | Remove Python caches and temporary build files |
| `make package` | Build the reusable mazegen wheel at the repository root |

All commands use the project's virtual environment automatically. Manual activation is not required.

## Configuration file

The application reads its parameters from a plain text file containing one `KEY=VALUE` pair per line.

Empty lines and lines beginning with `#` are ignored.

Example:

```ini
WIDTH=20
HEIGHT=20
ENTRY=0,0
EXIT=19,19
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

### Configuration parameters

| Key | Required | Description |
|---|---|---|
| `WIDTH` | Yes | Number of columns |
| `HEIGHT` | Yes | Number of rows |
| `ENTRY` | Yes | Entrance coordinates in `x,y` format |
| `EXIT` | Yes | Exit coordinates in `x,y` format |
| `OUTPUT_FILE` | Yes | Path to the generated output file |
| `PERFECT` | Yes | Selects perfect or imperfect generation |
| `SEED` | No | Integer seed for reproducible generation |

Coordinates start at zero. The x coordinate represents the column and the y coordinate represents the row.

Both endpoints must be inside the maze, must be different and must not overlap the reserved 42 pattern.

The default configuration uses `PERFECT=False`.

When a seed is provided, generating a maze with the same parameters and seed produces the same result. When omitted, the generator uses a non-deterministic seed.

If the requested dimensions cannot accommodate the 42 pattern with connected corridors, the pattern is omitted and a warning is printed.

Invalid or impossible configurations are rejected with an error message.

## Project architecture

The project separates its main responsibilities into independent modules.

| File or directory | Responsibility |
|---|---|
| `a_maze_ing.py` | Application entry point and component integration |
| `config.py` | Configuration reading and coordination of validation |
| `parsing.py` | Validation and conversion of configuration values |
| `viewer.py` | Graphical representation and keyboard interaction |
| `mazegen/generator.py` | Maze generation and structural constraints |
| `mazegen/solver.py` | Shortest-path resolution and output serialization |
| `mazegen/__init__.py` | Public interface of the reusable package |
| `mazegen/README.md` | Documentation of the reusable package |
| `pyproject.toml` | Python package build configuration |
| `dependencies/` | Supplied MiniLibX distributions |
| `maze_analyzer.py` | Maze analysis utility supplied with the subject |

The main application follows this sequence:

```text
Configuration file
        |
        v
Reading and validation
        |
        v
Maze generation
        |
        v
Shortest-path resolution
        |
        v
Hexadecimal file export
        |
        v
Graphical visualization
```

Separating these responsibilities allowed both team members to work on different components while keeping generation independent of configuration parsing and graphical rendering.

## Maze generation algorithm

### Depth-First Search with iterative backtracking

The maze is generated using a randomized Depth-First Search algorithm (DFS).

Initially, every cell contains four closed walls.

The generation process follows these steps:

1. Create a grid of fully closed cells.
2. Reserve the cells that form the 42 pattern.
3. Start the exploration from the configured entrance.
4. Identify valid, unvisited neighboring cells.
5. Randomly select one of these neighbors.
6. Remove the shared wall between the current cell and the selected neighbor.
7. Mark the neighbor as visited and add it to the exploration stack.
8. Backtrack whenever the current cell has no available unvisited neighbors.
9. Continue until every accessible cell has been visited.

The walls of both neighboring cells are updated simultaneously, ensuring that their shared wall remains consistent.

### Why DFS?

DFS was selected because it provides a relatively simple and understandable way to generate a connected maze without cycles.

The explicit stack allows the algorithm to backtrack without using recursive function calls.

This approach has several advantages:

- Straightforward implementation and debugging.
- No dependency on Python's recursion limit.
- Natural generation of perfect mazes.
- Easy integration of reserved cells and wall constraints.
- Reproducibility using a dedicated random number generator.

DFS also provided a suitable learning opportunity for understanding graph traversal, stacks, sets and backtracking while keeping the code accessible to developers learning Python.

### Imperfect maze generation

An imperfect maze starts from a perfect maze generated using DFS.

Additional walls are then selectively removed to create alternative routes and reduce avoidable dead ends.

Before accepting a wall removal, the generator checks whether it creates a fully open 3×3 area. If it does, both wall bits are restored.

The algorithm ensures that accepted imperfect mazes contain at least two independent loops.

Dead ends that cannot be removed because of the reserved 42 pattern are treated separately from avoidable dead ends, following the interpretation used by the supplied maze analyzer.

### The 42 pattern

The 42 pattern is represented using a fixed arrangement of fully closed cells.

The generator calculates its position using the maze dimensions and reserves the corresponding coordinates before exploration begins.

Reserved cells are excluded from the DFS traversal.

Because these cells are never opened, the pattern remains visible in both the generated structure and the graphical representation.

The current centered pattern is omitted for grids smaller than nine columns or six rows, where its placement cannot reliably preserve connected corridors.

## Maze solving algorithm

The shortest path between the entrance and exit is calculated using Breadth-First Search (BFS).

Unlike DFS, BFS explores cells in increasing order of distance from the starting position.

The solver uses a queue and records the predecessor of each visited cell. Once the exit is reached, the path is reconstructed by following these predecessors in reverse.

Since every movement between neighboring cells has the same cost, BFS guarantees a shortest path in a valid maze.

The resulting solution is represented as a string containing the characters `N`, `E`, `S` and `W`.

## Maze representation

The maze is stored internally as a two-dimensional list of integers.

Each integer contains four bits representing the walls of a cell.

| Direction | Bit position | Binary mask | Decimal value |
|---|---:|---|---:|
| North | 0 | `0001` | 1 |
| East | 1 | `0010` | 2 |
| South | 2 | `0100` | 4 |
| West | 3 | `1000` | 8 |

A bit set to 1 represents a closed wall.

A bit set to 0 represents an open passage.

Examples:

| Hexadecimal | Binary | Representation |
|---|---|---|
| `F` | `1111` | All walls closed |
| `3` | `0011` | North and east walls closed |
| `A` | `1010` | East and west walls closed |
| `0` | `0000` | No closed walls |

The initial value of every cell is 15 (`1111`).

Walls are removed using bitwise operations, allowing the complete structure of a cell to be represented by a single integer.

## Output file format

The generated maze is exported using one hexadecimal digit per cell.

Each row of the maze occupies one line in the output file.

After the maze structure, an empty line separates the grid from:

1. The entrance coordinates.
2. The exit coordinates.
3. The shortest path between the entrance and exit.

The output file ends with a newline.

The file is written through a temporary file located in the same directory. The previous output is replaced only after the new file has been successfully written.

This prevents an interrupted write from immediately destroying a previously valid maze.

## Reusable package — mazegen

The maze generation and solving logic is available as a standalone Python package.

It contains:

- `MazeGenerator` — maze generation.
- `solve` — shortest-path resolution.
- `write_output` — maze serialization and file export.

The package uses only the Python standard library and does not require MiniLibX, a graphical environment or the application's configuration parser.

### Installation

Install the wheel provided at the root of the repository:

```bash
python3 -m pip install mazegen-0.1.0-py3-none-any.whl
```

Using a virtual environment is recommended.

### Basic usage

```python
from mazegen import MazeGenerator, solve

maze = MazeGenerator(20, 15)

grid = maze.generate_maze(
    entry=(0, 0),
    exit_=(19, 14),
    seed=42,
    perfect=False,
)

path = solve(grid, (0, 0), (19, 14))

print(grid)
print(path)
```

### Custom parameters

The constructor receives the width and height of the desired maze.

Generation-specific parameters are passed to `generate_maze()`:

| Parameter | Description |
|---|---|
| `entry` | Starting cell |
| `seed` | Optional reproducibility seed |
| `exit_` | Optional ending cell |
| `perfect` | Enables perfect generation when True; defaults to False |

The generated structure is returned directly by `generate_maze()` and can also be accessed through `maze.grid`.

The solution is obtained through `solve()` and returned as a string of cardinal directions.

Invalid or impossible generation parameters raise a `ValueError`.

### Exporting a generated maze

```python
from mazegen import write_output

write_output(
    "maze.txt",
    grid,
    (0, 0),
    (19, 14),
    path,
)
```

### Rebuilding the package

From the root of the repository, run:

```bash
make package
```

This command creates the virtual environment if necessary, installs the build tool and generates the mazegen wheel at the repository root.

The package metadata and build requirements are defined in `pyproject.toml`.

The resulting wheel includes the source code, package documentation and MIT license.

### Testing the package in an isolated environment

To verify that the application can use mazegen as an installed package rather than importing its local source files, run the following commands from the repository root on a supported Linux distribution:

```bash
set -e

PROJECT="$PWD"
DISTRO="$(. /etc/os-release && echo "$ID")"

# Rebuild the package.
make package

# Create an independent virtual environment.
CHECK_DIR="$(mktemp -d)"
python3 -m venv "$CHECK_DIR/venv"

PYTHON="$CHECK_DIR/venv/bin/python"

# Install the generated mazegen package.
"$PYTHON" -m pip install --no-deps \
    "$PROJECT/mazegen-0.1.0-py3-none-any.whl"

# Install the official MiniLibX distribution.
"$PYTHON" -m pip install \
    "$PROJECT/dependencies/$DISTRO/mlx-2.2-py3-none-any.whl"

# Copy the application without the mazegen source directory.
mkdir "$CHECK_DIR/app"

cp "$PROJECT/a_maze_ing.py" \
   "$PROJECT/viewer.py" \
   "$PROJECT/config.py" \
   "$PROJECT/parsing.py" \
   "$PROJECT/config.txt" \
   "$CHECK_DIR/app/"

# Execute the application outside the original repository.
cd "$CHECK_DIR/app"

# Verify where the package is imported from.
"$PYTHON" -c "import mazegen; print(mazegen.__file__)"

# Run the application.
"$PYTHON" a_maze_ing.py config.txt
```

The application should display the maze normally using the installed mazegen package.

Since the original mazegen source directory is not copied, this test demonstrates that maze generation and solving are available through the installed wheel.

A working graphical environment is required for this final execution.

To remove the temporary test environment after closing the application:

```bash
cd "$PROJECT"
rm -rf "$CHECK_DIR"
```

## Team and project management

### Team members

| Developer | Main responsibilities |
|---|---|
| Emerson da Silva Felix — `emda-sil` | Configuration file reading, maze generation, perfect and imperfect modes, 42 pattern, application integration, environment setup, Makefile and reusable package |
| Arthur das Neves Cassiano — `ARTHUR_LOGIN` | Configuration parsing and validation, shortest-path solver, graphical representation, MiniLibX integration and interactive controls |

Both developers participated in testing, integration, code review and final validation.

### Initial planning

The initial plan was to divide the project into two main areas: maze generation and graphical interaction.

The configuration parser and solver were developed alongside the generator, allowing the two developers to work in parallel.

The project was intentionally built incrementally instead of defining a complex architecture before the implementation began.

Each component was developed and tested individually before being integrated into the main application.

### Evolution of the project

The development was divided into the following stages:

1. Understanding the subject and dividing responsibilities.
2. Reading and validating the configuration file.
3. Implementing a basic grid and perfect maze generator.
4. Integrating the solver and graphical viewer.
5. Adding the reserved 42 pattern.
6. Implementing imperfect maze generation.
7. Configuring the development environment and Makefile.
8. Packaging the reusable generator as mazegen.
9. Completing graphical interaction and regeneration.
10. Auditing, testing, improving error handling and documenting the project.

The initial architecture evolved as the requirements became clearer.

The generator was organized around a single reusable class, while configuration parsing, solving and rendering remained separate.

Several integration issues were resolved during development, particularly dependency installation, Git branch synchronization and communication between the generator and viewer.

### Development environment challenges

One of the main practical challenges was configuring the official MiniLibX library within the restricted environment of the 42 school computers.

An initial attempt to build the library manually introduced unnecessary complexity. This approach was replaced by the official MiniLibX 2.2 wheels supplied by the school.

A Python virtual environment and a Makefile were then introduced to make installation and execution more reproducible.

The package build process was also separated from the graphical application, allowing mazegen to be installed and tested independently.

### What worked well

- Clear separation of responsibilities between the developers.
- Incremental development with frequent testing.
- Modular organization of the generation, solving and rendering logic.
- Use of Git branches and pull requests to integrate contributions.
- Iterative DFS, which kept the generation logic understandable.
- Automated validation using Flake8, mypy and the supplied maze analyzer.
- Independent packaging of the generation logic.

### What could be improved

- Establishing a shared development environment earlier.
- Verifying the official dependency distributions before attempting manual compilation.
- Synchronizing branches more frequently to reduce integration conflicts.
- Introducing automated edge-case testing earlier in development.
- Writing docstrings alongside implementation instead of leaving them until the final stage.
- Considering the performance of imperfect maze generation for particularly large grids.

These lessons helped improve the team's understanding of collaborative development, dependency management, testing and software distribution.

### Tools used

- Python.
- Git and GitHub.
- Neovim and terminal-based development tools.
- MiniLibX 2.2.
- Python virtual environments and pip.
- GNU Make.
- Flake8.
- mypy.
- Setuptools, wheel and build.
- The maze analyzer supplied with the subject.

## Testing and validation

The project was validated through manual testing, static analysis and automated tests.

The automated checks covered:

- Small, medium and large maze dimensions.
- Multiple seeds and generation modes.
- Reproducibility.
- Connectivity.
- Consistency between adjacent walls.
- External border integrity.
- Independent loops.
- Dead ends and reserved cells.
- Forbidden open areas.
- Shortest-path validity.
- Configuration parsing and invalid parameters.
- Graphical regeneration and error recovery.
- Independent package installation.

The final automated audit reported 1,523 test cases, including 1,493 successful cases and 30 expected rejections of impossible configurations, without reported unexpected failures.

The application was also tested with the real MiniLibX library and graphical keyboard events.

Static analysis was performed using Flake8 and mypy with the flags required by the subject.

These results describe the tested environments and configurations rather than guaranteeing compatibility with every possible system or maze size.

## Resources

### Documentation and algorithms

- [Python official documentation](https://docs.python.org/3/)
- [Python random module](https://docs.python.org/3/library/random.html)
- [Python collections — deque](https://docs.python.org/3/library/collections.html#collections.deque)
- [Python virtual environments](https://docs.python.org/3/library/venv.html)
- [Depth-First Search](https://en.wikipedia.org/wiki/Depth-first_search)
- [Breadth-First Search](https://en.wikipedia.org/wiki/Breadth-first_search)
- [Python Packaging User Guide](https://packaging.python.org/)
- [Setuptools documentation](https://setuptools.pypa.io/)
- [PEP 8 — Python Style Guide](https://peps.python.org/pep-0008/)
- [PEP 257 — Docstring Conventions](https://peps.python.org/pep-0257/)
- [Flake8 documentation](https://flake8.pycqa.org/)
- [mypy documentation](https://mypy.readthedocs.io/)
- [The MIT License](https://opensource.org/license/mit)
- The official A-Maze-Ing subject, maze analyzer and MiniLibX resources supplied by 42.

### Use of artificial intelligence

Artificial intelligence was used as a learning, development and review assistant during the project.

ChatGPT was used to:

- Interpret and clarify the subject requirements.
- Discuss the division of responsibilities and project architecture.
- Explain Python concepts, including classes, type hints, exceptions, list comprehensions and data structures.
- Study DFS, BFS, backtracking and bitwise wall representation.
- Assist with implementation and debugging of the maze generator.
- Troubleshoot dependency installation, virtual environments and MiniLibX integration.
- Assist with packaging, licensing and technical documentation.
- Draft and organize the final README based on the development history.

Codex was used to:

- Audit the implementation against the subject.
- Execute automated tests across multiple dimensions, seeds and configurations.
- Identify edge cases and robustness problems.
- Implement targeted final corrections.
- Improve error handling and resource management.
- Complete missing docstrings.
- Rebuild and validate the reusable package.
- Verify that the final corrections preserved the existing algorithms and architecture.

AI assistance included explanations, code suggestions, automated testing, direct code corrections and documentation generation.

The development priorities were simplicity, understanding and maintainability. The authors remain responsible for reviewing, understanding and explaining the submitted implementation.

## License

The original source code of this project is distributed under the MIT License.

See [LICENSE.md](LICENSE.md) for details.

Third-party components, including the supplied MiniLibX distributions, retain their respective licensing terms.
