#!/usr/bin/env python3

import sys
from generator import MazeGenerator
from config import load_config
from viewer import MazeView, path_to_cells
from solver import solve, write_output


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1

    try:
        config = load_config(sys.argv[1])

        width = config["WIDTH"]
        height = config["HEIGHT"]
        entry = config["ENTRY"]
        exit_ = config["EXIT"]
        seed = config["SEED"]

        maze = MazeGenerator(width, height)
<<<<<<< HEAD
        grid = maze.generate_maze(entry, seed, exit_, config["PERFECT"])

=======
        grid = maze.generate_maze(entry, seed, exit_)
        reserved = maze.pattern_cells()
>>>>>>> 8aa2d56c7f40a6a485a9ae43810cc99947c358d4
        path = solve(grid, entry, exit_)
        write_output(config["OUTPUT_FILE"], grid, entry, exit_, path)
        view = MazeView(grid, 30, entry, exit_, path_to_cells(entry, path),
                        reserved)
        view.run()
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
