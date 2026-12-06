
def create_grid(width: int, height: int) -> list[list[int]]:
    return [[0b1111 for _ in range(width)] for _ in range(height)]
