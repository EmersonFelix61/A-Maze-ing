
# MazeGen

MazeGen is a reusable Python library developed as part of the A-Maze-Ing project at 42 Porto by Emerson and Arthur.

It generates perfect and imperfect mazes using an iterative Depth-First Search (DFS) algorithm with backtracking and provides a Breadth-First Search (BFS) solver to find the shortest path between two cells.

## Installation

Python 3.10 or later is required.

```bash
pip install mazegen-0.1.0-py3-none-any.whl
```

## Basic usage

```python
from mazegen import MazeGenerator, solve

maze = MazeGenerator(20, 15)

grid = maze.generate_maze(
    entry=(0, 0),
    exit_=(19, 14),
    seed=42,
    perfect=True,
)

path = solve(grid, (0, 0), (19, 14))

print(grid)
print(path)
```

## Generation parameters

| Parameter | Description |
|---|---|
| `width` | Number of columns |
| `height` | Number of rows |
| `entry` | Starting cell coordinates |
| `exit_` | Ending cell coordinates |
| `seed` | Optional seed for reproducible generation |
| `perfect` | Enables perfect generation; defaults to `False` |

Perfect mazes contain a unique path between connected cells. Imperfect mazes provide alternative routes by opening additional walls.

Invalid or impossible maze configurations may raise a `ValueError`.
Dimensions must be positive integers. Entry and exit must be distinct cells
inside the grid and must not overlap the 42 pattern. The optional exit may be
omitted. A maze needs at least two cells; imperfect mode also needs room for at
least two independent loops.

The centered 42 pattern is omitted with a console warning below 9 columns or
6 rows, where its corridors cannot stay connected. A failed generation keeps
the previous `maze.grid`.

## Maze representation

The generated maze is represented by a two-dimensional list of integers, accessible through `maze.grid` or the return value of `generate_maze()`.

Each cell uses four bits to represent its walls:

| Direction | Binary | Decimal |
|---|---|---:|
| North | `0001` | 1 |
| East | `0010` | 2 |
| South | `0100` | 4 |
| West | `1000` | 8 |

A set bit represents a closed wall. A cleared bit represents an open passage.

The value `15` (`1111`) represents a completely closed cell.

## Maze solution

The `solve()` function returns the shortest path as a string containing the characters `N`, `E`, `S` and `W`.

For example, `EESS` represents two movements east followed by two movements south.

`write_output(path, grid, entry, exit_, path_str)` saves the hexadecimal grid and
solution. It replaces the output only after the new file is completely written;
an I/O failure raises `OSError` and preserves any previous output file.

## Dependencies

MazeGen uses only the Python standard library and can be imported independently of the graphical interface.

## License

See the project's `LICENSE.md` for licensing information.
