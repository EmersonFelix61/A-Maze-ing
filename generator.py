from random import Random


def create_grid(width: int, height: int) -> list[list[int]]:
    return [[0b1111 for _ in range(width)] for _ in range(height)]


class MazeGenerator:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.grid = create_grid(width, height)

    def generate_maze(
        self, entry: tuple[int, int], seed: int | None = None
    ) -> list[list[int]]:

        grid = create_grid(self.width, self.height)
        random_number = Random(seed)

        directions = (
            (0, -1, 0b0001, 0b0100),  # N / S
            (1, 0, 0b0010, 0b1000),  # L / W
            (0, 1, 0b0100, 0b0001),  # S / N
            (-1, 0, 0b1000, 0b0010),  # W / L
        )

        visited = {entry}
        stack = [entry]

        while stack:
            x, y = stack[-1]
            neighbors = []

            for dx, dy, wall, opposite_wall in directions:
                next_x = x + dx
                next_y = y + dy

                if 0 <= next_x < self.width and 0 <= next_y < self.height:
                    if (next_x, next_y) not in visited:
                        neighbors.append((next_x, next_y, wall, opposite_wall))

            if not neighbors:
                stack.pop()
                continue

            next_x, next_y, wall, opposite_wall = random_number.choice(neighbors)

            grid[y][x] &= ~wall
            grid[next_y][next_x] &= ~opposite_wall

            visited.add((next_x, next_y))
            stack.append((next_x, next_y))
        
        self.grid = grid
        return grid
