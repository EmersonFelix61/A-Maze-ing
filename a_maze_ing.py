#!/usr/bin/env python3

import random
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
        grid = maze.generate_maze(entry, seed, exit_, config["PERFECT"])
        reserved = maze.pattern_cells()
        path = solve(grid, entry, exit_)
        write_output(config["OUTPUT_FILE"], grid, entry, exit_, path)

        def regenerate() -> tuple[list[list[int]], list[tuple[int, int]]]:
            grid = maze.generate_maze(entry, random.randrange(10**9), exit_,
                                      config["PERFECT"])
            path = solve(grid, entry, exit_)
            write_output(config["OUTPUT_FILE"], grid, entry, exit_, path)
            return grid, path_to_cells(entry, path)
        view = MazeView(grid, 30, entry, exit_, path_to_cells(entry, path),
                        reserved, regenerate)
        view.run()
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
