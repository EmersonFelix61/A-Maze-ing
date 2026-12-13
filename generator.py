from random import Random
from types import TracebackType

PATTERN_42 = (
    "#.#.###",
    "#.#...#",
    "###.###",
    "..#.#..",
    "..#.###",
)

DIRECTIONS = (
    (0, -1, 0b0001, 0b0100),  # N / S
    (1, 0, 0b0010, 0b1000),  # E / W
    (0, 1, 0b0100, 0b0001),  # S / N
    (-1, 0, 0b1000, 0b0010),  # W / E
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

    def find_dead_ends(self) -> list[tuple[int, int]]:
        dead_ends: list[tuple[int, int]] = []

        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                if cell.bit_count() == 3:
                    dead_ends.append((x, y))

        return dead_ends

    def openable_walls(
            self, x: int, y: int
    ) -> list[tuple[int, int, int, int]]:
        options: list[tuple[int, int, int, int]] = []

        for dx, dy, wall, oposite_wall in DIRECTIONS:
            nx = x + dx
            ny = y + dy

            if not (0 <= nx < self.width and 0 <= ny < self.height):
                continue

            if self.grid[ny][nx] == 0b1111:
                continue

            if self.grid[y][x] & wall:
                options.append((nx, ny, wall, oposite_wall))

        return options

    def has_open_3x3(self) -> bool:
        for y in range(self.height - 2):
            for x in range(self.width - 2):
                open_walls = 0

                for dy in range(3):
                    for dx in range(3):
                        cell = self.grid[y + dy][x + dx]

                        if dx < 2 and not cell & 0b0010:
                            open_walls += 1

                        if dy < 2 and not cell & 0b0100:
                            open_walls += 1

                    if open_walls == 12:
                        return True
        return False

    def try_open_wall(
        self,
        x: int,
        y: int,
        option: tuple[int, int, int, int],
    ) -> bool:
        nx, ny, wall, opposite_wall = option

        self.grid[y][x] &= ~wall
        self.grid[ny][nx] &= ~opposite_wall

        if self.has_open_3x3():
            self.grid[y][x] |= wall
            self.grid[ny][nx] |= opposite_wall
            return False

        return True

    def find_real_dead_ends(self) -> list[tuple[int, int]]:
        real_dead_ends: list[tuple[int, int]] = []

        for x, y in self.find_dead_ends():
            if self.openable_walls(x, y):
                real_dead_ends.append((x, y))

        return real_dead_ends

    def make_imperfect(self, random_number: Random) -> None:
        loops = 0

        for x, y in self.find_real_dead_ends():
            if self.grid[y][x].bit_count() != 3:
                continue

            options = self.openable_walls(x, y)
            random_number.shuffle(options)

            for option in options:
                if self.try_open_wall(x, y, option):
                    loops += 1
                    break

        if len(self.find_real_dead_ends()) > 2:
            raise ValueError("Too many dead ends.")

        if loops >= 2:
            return
        
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                if cell == 0b1111:
                    continue

                for option in self.openable_walls(x, y):
                    if self.try_open_wall(x, y, option):
                        loops += 1
                        if loops >= 2:
                            return
        raise ValueError("Maze cannot have two independent loops.")


    def generate_maze(
        self,
        entry: tuple[int, int],
        seed: int | None = None,
        exit_: tuple[int, int] | None = None,
        perfect: bool = True,
    ) -> list[list[int]]:

        grid = create_grid(self.width, self.height)
        random_number = Random(seed)

        reserved = self.pattern_cells()
        visited = {entry}
        stack = [entry]

        if entry in reserved or exit_ in reserved:
            raise ValueError("The 42 pattern overlaps ENTRY or EXIT")
<<<<<<< HEAD
=======
        if entry in reserved or exit_ in reserved:
            raise ValueError("The 42 pattern overlaps ENTRY or EXIT.")
>>>>>>> 8aa2d56c7f40a6a485a9ae43810cc99947c358d4

        while stack:
            x, y = stack[-1]
            neighbors = []

            for dx, dy, wall, oposit_wall in DIRECTIONS:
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
        if not perfect:
            self.make_imperfect(random_number)

        return grid
