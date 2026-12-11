from mlx import Mlx


class MazeView:
    def __init__(
        self,
        grid: list[list[int]],
        cell_size: int,
        entry: tuple[int, int],
        exit_: tuple[int, int],
    ) -> None:
        self.entry = entry
        self.exit = exit_
        self.grid = grid
        self.size = cell_size
        self.wall_color = 0xFFFFFFFF
        self.margin = 20
        self.width = len(grid[0]) * cell_size + 2 * self.margin + 1
        self.height = len(grid) * cell_size + 2 * self.margin + 1
        self.m = Mlx()
        self.mlx = self.m.mlx_init()
        self.win = self.m.mlx_new_window(
            self.mlx, self.width, self.height, "A-Maze-ing"
        )
        self.img = self.m.mlx_new_image(self.mlx, self.width, self.height)
        self.data, self.bpp, self.line, _ = self.m.mlx_get_data_addr(self.img)
        self.m.mlx_hook(self.win, 33, 0, self.close_window, None)
        self.m.mlx_hook(self.win, 2, 1 << 0, self.handle_key, None)

    def put_pixel(self, x: int, y: int, color: int) -> None:
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        pixel = y * self.line + x * 4
        self.data[pixel:pixel + 4] = color.to_bytes(4, "little")

    def close_window(self, param: object) -> int:
        self.m.mlx_loop_exit(self.mlx)
        return 0

    def handle_key(self, keycode: int, param: object) -> int:
        # 65307 it's ESC in Linux
        if keycode == 65307:
            self.close_window(param)
        return 0

    def hline(self, x: int, y: int, length: int, color: int) -> None:
        for i in range(length):
            self.put_pixel(x + i, y, color)

    def vline(self, x: int, y: int, length: int, color: int) -> None:
        for i in range(length):
            self.put_pixel(x, y + i, color)

    def draw_cell(self, cell: int, x0: int, y0: int) -> None:
        if cell & 0b0001:
            self.hline(x0, y0, self.size + 1, self.wall_color)
        if cell & 0b0010:
            self.vline(x0 + self.size, y0, self.size + 1, self.wall_color)
        if cell & 0b0100:
            self.hline(x0, y0 + self.size, self.size + 1, self.wall_color)
        if cell & 0b1000:
            self.vline(x0, y0, self.size + 1, self.wall_color)

    def draw_maze(self) -> None:
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                x0 = self.margin + x * self.size
                y0 = self.margin + y * self.size
                self.draw_cell(cell, x0, y0)

    def fill_cell(self, x: int, y: int, color: int) -> None:
        x0 = self.margin + x * self.size
        y0 = self.margin + y * self.size
        pad = self.size // 4
        for j in range(pad, self.size - pad):
            for i in range(pad, self.size - pad):
                self.put_pixel(x0 + i, y0 + j, color)

    def run(self) -> None:
        self.draw_maze()
        self.fill_cell(*self.entry, 0xFF00FF00)
        self.fill_cell(*self.exit, 0xFFFF0000)
        self.m.mlx_put_image_to_window(self.mlx, self.win, self.img, 0, 0)
        self.m.mlx_loop(self.mlx)
        self.m.mlx_destroy_window(self.mlx, self.win)
        self.m.mlx_release(self.mlx)
