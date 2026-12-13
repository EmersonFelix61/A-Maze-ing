from random import Random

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
    """Return height rows of width fully closed cells."""
    return [[0b1111 for _ in range(width)] for _ in range(height)]


class MazeGenerator:
    """Generate reproducible perfect or imperfect mazes with a central 42."""

    def __init__(self, width: int, height: int) -> None:
        """Create a grid with the given width and height in cells.

        Raise ValueError unless both dimensions are positive integers.
        """
        if type(width) is not int or type(height) is not int:
            raise ValueError("WIDTH and HEIGHT must be integers.")
        if width <= 0 or height <= 0:
            raise ValueError("WIDTH and HEIGHT must be greater than zero.")
        self.width = width
        self.height = height
        self.grid = create_grid(width, height)

    def pattern_cells(self) -> set[tuple[int, int]]:
        """Return the closed cells forming the centered 42 pattern.

        A connected corridor layout needs at least 9 columns and 6 rows.
        For smaller grids, print a warning and return an empty set.
        """
        cells: set[tuple[int, int]] = set()

        offset_x = self.width // 2 - 3
        offset_y = self.height // 2 - 2

        if self.width < 9 or self.height < 6:
            print("Maze is too small to display the 42 pattern.")
            return cells

        for y, row in enumerate(PATTERN_42):
            for x, cell in enumerate(row):
                if cell == "#":
                    cells.add((x + offset_x, y + offset_y))

        return cells

    def find_dead_ends(self) -> list[tuple[int, int]]:
        """Return coordinates of cells with exactly one open passage."""
        dead_ends: list[tuple[int, int]] = []

        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                if cell.bit_count() == 3:
                    dead_ends.append((x, y))

        return dead_ends

    def openable_walls(
            self, x: int, y: int
    ) -> list[tuple[int, int, int, int]]:
        """Return closed walls at (x, y) facing non-pattern neighbours.

        Each result contains neighbour x, neighbour y, wall and opposite wall.
        """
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
        """Return whether any 3x3 area has all twelve internal walls open."""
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
        """Open the wall option from (x, y) unless it creates an open 3x3.

        Return True on success, or restore both wall bits and return False.
        """
        nx, ny, wall, opposite_wall = option

        self.grid[y][x] &= ~wall
        self.grid[ny][nx] &= ~opposite_wall

        if self.has_open_3x3():
            self.grid[y][x] |= wall
            self.grid[ny][nx] |= opposite_wall
            return False

        return True

    def find_real_dead_ends(self) -> list[tuple[int, int]]:
        """Return dead ends that can open toward another corridor."""
        real_dead_ends: list[tuple[int, int]] = []

        for x, y in self.find_dead_ends():
            if self.openable_walls(x, y):
                real_dead_ends.append((x, y))

        return real_dead_ends

    def make_imperfect(self, random_number: Random) -> None:
        """Use random_number to add loops and reduce avoidable dead ends.

        Modify self.grid. Raise ValueError if two loops or the dead-end limit
        cannot be achieved without creating a fully open 3x3 area.
        """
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
        perfect: bool = False,
    ) -> list[list[int]]:
        """Return a new maze grid, also available as self.grid.

        Args:
            entry: Starting (x, y) cell inside the grid.
            seed: Integer seed for reproducibility, or None for a random maze.
            exit_: Optional distinct ending cell inside the grid.
            perfect: True for a tree; False (default) for multiple routes.

        Raises:
            ValueError: Invalid coordinates, overlap or impossible maze.

        A failed generation preserves the previous self.grid.
        """
        for label, position in (("ENTRY", entry), ("EXIT", exit_)):
            if label == "EXIT" and position is None:
                continue
            if (not isinstance(position, tuple) or len(position) != 2
                    or any(type(value) is not int for value in position)):
                raise ValueError(f"{label} must be a pair of integers.")
            x, y = position
            if not (0 <= x < self.width and 0 <= y < self.height):
                raise ValueError(f"{label} is outside the maze.")
        if entry == exit_:
            raise ValueError("ENTRY and EXIT must be different.")
        if self.width * self.height < 2:
            raise ValueError("The maze needs at least two cells.")
        if not perfect and (self.width - 1) * (self.height - 1) < 2:
            raise ValueError("Maze cannot have two independent loops.")
        grid = create_grid(self.width, self.height)
        random_number = Random(seed)

        reserved = self.pattern_cells()
        visited = {entry}
        stack = [entry]

        if entry in reserved or exit_ in reserved:
            raise ValueError("The 42 pattern overlaps ENTRY or EXIT")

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

        previous_grid = self.grid
        self.grid = grid
        try:
            if not perfect:
                self.make_imperfect(random_number)
        except ValueError:
            self.grid = previous_grid
            raise

        return grid
