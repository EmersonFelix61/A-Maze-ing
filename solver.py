from collections import deque

Cell = tuple[int, int]

MOVES = (
    (0, -1, 0b0001, "N"),
    (1, 0, 0b0010, "E"),
    (0, 1, 0b0100, "S"),
    (-1, 0, 0b1000, "W"),
)


def solve(grid: list[list[int]], entry: Cell, exit_: Cell) -> str:
    queue = deque([entry])
    came_from: dict[Cell, tuple[Cell, str]] = {}
    visited = {entry}
    while queue:
        x, y = queue.popleft()
        if (x, y) == exit_:
            break
        for dx, dy, wall, letter in MOVES:
            if grid[y][x] & wall == 0:
                nx = x + dx
                ny = y + dy
                if (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append((nx, ny))
                    came_from[(nx, ny)] = ((x, y), letter)
    if exit_ not in visited:
        raise ValueError("No path between ENTRY and EXIT")
    letters: list[str] = []
    node = exit_
    while node != entry:
        node, letter = came_from[node]
        letters.append(letter)
    letters.reverse()
    return "".join(letters)


def write_output(
    path: str,
    grid: list[list[int]],
    entry: Cell,
    exit_: Cell,
    path_str: str,
) -> None:
    with open(path, "w", encoding="utf-8") as file:
        for row in grid:
            line = "".join(f"{cell:X}" for cell in row)
            file.write(f"{line}\n")
        file.write("\n")
        file.write(f"{entry[0]},{entry[1]}\n")
        file.write(f"{exit_[0]},{exit_[1]}\n")
        file.write(f"{path_str}\n")
