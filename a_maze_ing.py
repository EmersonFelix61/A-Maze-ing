#!/usr/bin/env python3

import sys
from config import read_config, parse_position

def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return
    
    try:
        config = read_config(sys.argv[1])

        width = int(config["WIDTH"])
        height = int(config["HEIGHT"])

        entry_position = parse_position(config["ENTRY"])
        exit_position = parse_position(config["EXIT"])
        
        entry_x, entry_y = entry_position
        exit_x, exit_y =  exit_position
        
        if not (0 <= entry_x < width and 0 <= entry_y < height):
            raise ValueError("Entry is outside the maze.")

        if not (0 <= exit_x < width and 0 <= exit_y < height):
            raise ValueError("Exit is outside the maze.")

        if entry_position == exit_position:
            raise ValueError("ENTRY and EXIT must be different.")

        if width <= 0 or height <= 0:
            raise ValueError("WIDTH and HEIGHT must be positive.")

    except(OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return
    
main()
