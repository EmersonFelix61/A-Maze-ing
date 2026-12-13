from random import Random

PATTERN_42 = (
    "#...###",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.###",
)


def create_grid(width: int, height: int) -> list[list[int]]:
    return [[0b1111 for _ in range(width)] for _ in range(height)]


class MazeGenerator:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.grid = create_grid(width, height)

    def pattern_cells(self) -> set[tuple[int, int]]:
        cells: set[tuple[int, int]] = set()

        offset_x = self.width // 2 - 3
        offset_y = self.height // 2 - 2

        if self.width < 7 or self.height < 5:
            print("Maze is too small to display the 42 pattern.")
            return cells

        for y, row in enumerate(PATTERN_42):
            for x, cell in enumerate(row):
                if cell == "#":
                    cells.add((x + offset_x, y + offset_y))

        return cells

    def generate_maze(
        self,
        entry: tuple[int, int],
        seed: int | None = None,
        exit_: tuple[int, int] | None = None,
    ) -> list[list[int]]:

        grid = create_grid(self.width, self.height)
        random_number = Random(seed)

        directions = (
            (0, -1, 0b0001, 0b0100),  # N / S
            (1, 0, 0b0010, 0b1000),  # E / W
            (0, 1, 0b0100, 0b0001),  # S / N
            (-1, 0, 0b1000, 0b0010),  # W / E
        )

        reserved = self.pattern_cells()
        visited = {entry}
        stack = [entry]

        if entry in reserved or exit_ in reserved:
            raise ValueError("The 42 pattern overlaps ENTRY or EXIT")
            if entry in reserved or exit_ in reserved:
                raise ValueError("The 42 pattern overlaps ENTRY or EXIT.")

        while stack:
            x, y = stack[-1]
            neighbors = []

            for dx, dy, wall, oposit_wall in directions:
                nextx = x + dx
                nexty = y + dy

                next_cell = nextx, nexty
                if 0 <= nextx < self.width and 0 <= nexty < self.height:
                    if next_cell not in visited and next_cell not in reserved:
                        neighbors.append((nextx, nexty, wall, oposit_wall))

            if not neighbors:
                stack.pop()
                continue

            nextx, nexty, wall, oposit_wall = random_number.choice(neighbors)

            grid[y][x] &= ~wall
            grid[nexty][nextx] &= ~oposit_wall

            visited.add((nextx, nexty))
            stack.append((nextx, nexty))

        expected = self.width * self.height - len(reserved)
        if len(visited) != expected:
            raise ValueError("The maze contains disconected cells.")

        self.grid = grid
        return grid
