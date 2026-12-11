#!/usr/bin/env python3

import sys
from generator import MazeGenerator
from config import load_config


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1

    try:
        config = load_config(sys.argv[1])

        width = config["WIDTH"]
        height = config["HEIGHT"]
        entry = config["ENTRY"]
        
        maze = MazeGenerator(width, height)
        grid = maze.generate_maze(entry)

        for row in grid:
            print(row)

    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
