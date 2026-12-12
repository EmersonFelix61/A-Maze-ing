from mlx import Mlx
import os
DIRS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
WALL_COLORS = (
    0xFFFFFFFF,  # branco
    0xFFFFEB3B,  # amarelo vivo
    0xFF00E5FF,  # ciano neon
    0xFFFF4081,  # rosa choque
    0xFF76FF03,  # verde lima
    0xFFFFAB00,  # âmbar
)
BG_COLORS = (
    0xFF6A0DAD,  # roxo vivo
    0xFF0B6E4F,  # verde esmeralda
    0xFFC0392B,  # vermelho carmim
    0xFF0077B6,  # azul oceano
    0xFFD35400,  # laranja queimado
    0xFFC2185B,  # magenta escuro
    0xFF00897B,  # turquesa
)


def path_to_cells(
    entry: tuple[int, int], path: str
) -> list[tuple[int, int]]:
    x, y = entry
    cells = [entry]
    for letter in path:
        dx, dy = DIRS[letter]
        x = x + dx
        y = y + dy
        cells.append((x, y))
    return cells


class MazeView:
    def __init__(
        self,
        grid: list[list[int]],
        cell_size: int,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        path: list[tuple[int, int]],
    ) -> None:
        self.entry = entry
        self.exit = exit_
        self.grid = grid
        self.size = cell_size
        self.wall_color = WALL_COLORS[0]
        self.margin = 20
        self.width = len(grid[0]) * cell_size + 2 * self.margin + 1
        self.height = len(grid) * cell_size + 2 * self.margin + 1
        if not os.environ.get("DISPLAY"):
            raise OSError("No graphical display avaible")
        self.m = Mlx()
        self.mlx = self.m.mlx_init()
        if not self.mlx:
            raise OSError("Failed to initialize Minilibx")
        self.win = self.m.mlx_new_window(
            self.mlx, self.width, self.height, "A-Maze-ing"
        )
        self.img = self.m.mlx_new_image(self.mlx, self.width, self.height)
        self.data, self.bpp, self.line, _ = self.m.mlx_get_data_addr(self.img)
        self.m.mlx_hook(self.win, 33, 0, self.close_window, None)
        self.m.mlx_hook(self.win, 2, 1 << 0, self.handle_key, None)
        self.path = path
        self.show_path = False
        self.color_index = 0
        self.bg_index = 0
        self.bg_color = BG_COLORS[0]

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
        elif keycode == ord(" "):
            self.show_path = not self.show_path
            self.redraw()
        elif keycode == ord("c"):
            self.color_index = (self.color_index + 1) % len(WALL_COLORS)
            self.wall_color = WALL_COLORS[self.color_index]
            self.redraw()
        elif keycode == ord("b"):
            self.bg_index = (self.bg_index + 1) % len(BG_COLORS)
            self.bg_color = BG_COLORS[self.bg_index]
            self.redraw()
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

    def paint_background(self, color: int) -> None:
        for y in range(len(self.grid)):
            for x in range(len(self.grid[0])):
                x0 = self.margin + x * self.size
                y0 = self.margin + y * self.size
                for j in range(self.size + 1):
                    for i in range(self.size + 1):
                        self.put_pixel(x0 + i, y0 + j, color)

    def clear(self) -> None:
        for y in range(self.height):
            for x in range(self.width):
                self.put_pixel(x, y, 0xFF000000)

    def center(self, x: int, y: int) -> tuple[int, int]:
        px = self.margin + x * self.size + self.size // 2
        py = self.margin + y * self.size + self.size // 2
        return px, py

    def draw_path(self) -> None:
        for i in range(len(self.path) - 1):
            x1, y1 = self.center(*self.path[i])
            x2, y2 = self.center(*self.path[i + 1])
            if y1 == y2:
                self.hline(min(x1, x2), y1, abs(x2 - x1) + 1, 0xFF000000)
            else:
                self.vline(x1, min(y1, y2), abs(y2 - y1) + 1, 0xFF000000)

    def redraw(self) -> None:
        self.clear()
        self.paint_background(self.bg_color)
        if self.show_path:
            self.draw_path()
        self.fill_cell(*self.entry, 0xFF00FF00)
        self.fill_cell(*self.exit, 0xFFFF0000)
        self.draw_maze()
        self.m.mlx_put_image_to_window(self.mlx, self.win, self.img, 0, 0)

    def run(self) -> None:
        self.redraw()
        self.m.mlx_loop(self.mlx)
        self.m.mlx_destroy_window(self.mlx, self.win)
        self.m.mlx_release(self.mlx)
