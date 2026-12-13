from typing import Callable
from mlx import Mlx
import ctypes
import os
import sys
import time
LOAD_SECONDS = 3.0
DIRS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
WALL_COLORS = (0xFFFFFFFF, 0xFF000000)
BG_COLORS = (0xFF000000, 0xFFFFFFFF)
COLOR_42 = (0xFFFFFFFF, 0xFF000000)
HELP_LINES = (
    "R: new maze   SPACE: path",
    "C: colors   ESC: quit",
)


def check_display() -> None:
    """Check the XCB display connection before MLX initialization.

    Raise OSError if DISPLAY is absent or the connection is unavailable.
    XCB is already a native dependency of the supplied Linux MLX wheels.
    """
    if not os.environ.get("DISPLAY"):
        raise OSError("No graphical display available")
    xcb = ctypes.CDLL("libxcb.so.1")
    xcb.xcb_connect.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_int)]
    xcb.xcb_connect.restype = ctypes.c_void_p
    xcb.xcb_connection_has_error.argtypes = [ctypes.c_void_p]
    xcb.xcb_connection_has_error.restype = ctypes.c_int
    xcb.xcb_disconnect.argtypes = [ctypes.c_void_p]
    xcb.xcb_disconnect.restype = None
    connection = xcb.xcb_connect(None, None)
    if not connection:
        raise OSError("Cannot connect to the graphical display")
    try:
        if xcb.xcb_connection_has_error(connection):
            raise OSError("Cannot connect to the graphical display")
    finally:
        xcb.xcb_disconnect(connection)


def path_to_cells(
    entry: tuple[int, int], path: str
) -> list[tuple[int, int]]:
    """Return the visited (x, y) cells from entry along a NESW path.

    Raise KeyError if path contains an unknown direction.
    """
    x, y = entry
    cells = [entry]
    for letter in path:
        dx, dy = DIRS[letter]
        x = x + dx
        y = y + dy
        cells.append((x, y))
    return cells


class MazeView:
    """Display a maze and handle regeneration, solution and colour controls."""

    def __init__(
        self,
        grid: list[list[int]],
        cell_size: int,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        path: list[tuple[int, int]],
        reserved: set[tuple[int, int]],
        regenerate: Callable[[], tuple[list[list[int]], list[tuple[int, int]]]]
    ) -> None:
        """Create an MLX window for grid, using cell_size pixels per cell.

        Args:
            grid: Rectangular maze with four wall bits per cell.
            cell_size: Cell width and height in pixels.
            entry: Entrance coordinates.
            exit_: Exit coordinates.
            path: Solution cells, starting at entry and ending at exit_.
            reserved: Closed cells forming the 42 pattern.
            regenerate: Callback returning a saved new grid and solution cells.

        Raises:
            OSError: Display connection, window or image creation failed.
        """
        self.entry = entry
        self.exit = exit_
        self.grid = grid
        self.size = cell_size
        self.wall_color = WALL_COLORS[0]
        self.margin = 20
        self.footer = 50
        self.width = len(grid[0]) * cell_size + 2 * self.margin + 1
        self.height = (len(grid) * cell_size + 2 * self.margin + 1
                       + self.footer)
        check_display()
        self.m = Mlx()
        self.mlx = self.m.mlx_init()
        if not self.mlx:
            raise OSError("Failed to initialize Minilibx")
        self.win = self.m.mlx_new_window(
            self.mlx, self.width, self.height, "A-Maze-ing"
        )
        if not self.win:
            self.m.mlx_release(self.mlx)
            raise OSError("Failed to create the maze window")
        self.img = self.m.mlx_new_image(self.mlx, self.width, self.height)
        if not self.img:
            self.m.mlx_destroy_window(self.mlx, self.win)
            self.m.mlx_release(self.mlx)
            raise OSError("Failed to create the maze image")
        try:
            self.data, self.bpp, self.line, _ = self.m.mlx_get_data_addr(
                self.img
            )
        except (OSError, ValueError):
            self.m.mlx_destroy_image(self.mlx, self.img)
            self.m.mlx_destroy_window(self.mlx, self.win)
            self.m.mlx_release(self.mlx)
            raise
        self.m.mlx_hook(self.win, 33, 0, self.close_window, None)
        self.m.mlx_hook(self.win, 2, 1 << 0, self.handle_key, None)
        self.path = path
        self.show_path = False
        self.color_index = 0
        self.bg_index = 0
        self.bg_color = BG_COLORS[0]
        self.reserved = reserved
        self.regenerate = regenerate
        self.index42 = 0
        self.color42 = COLOR_42[0]
        self.thickness = 3
        self.loading = True
        self.load_start = 0.0
        self.load_frame = -1
        self.m.mlx_loop_hook(self.mlx, self.update, None)

    def update(self, param: object) -> int:
        """Advance the loading screen and return 0 to the MLX loop.

        The callback parameter param is unused.
        """
        if not self.loading:
            return 0
        elapsed = time.monotonic() - self.load_start
        if elapsed >= LOAD_SECONDS:
            self.loading = False
            self.redraw()
            return 0
        frame = int(elapsed / 0.4)          # muda de "frame" a cada 0.4 s
        if frame != self.load_frame:
            self.load_frame = frame
            self.m.mlx_clear_window(self.mlx, self.win)
            text = "Loading" + "." * (frame % 4)
            self.m.mlx_string_put(
                self.mlx, self.win,
                self.width // 2 - 30, self.height // 2,
                0xFFFFFF, text,
            )
        return 0

    def draw_help(self) -> None:
        """Draw the keyboard instructions below the maze."""
        y = self.height - self.footer + 10
        for line in HELP_LINES:
            self.m.mlx_string_put(
                self.mlx, self.win, self.margin, y, 0xFFFFFF, line
            )
            y += 18

    def put_pixel(self, x: int, y: int, color: int) -> None:
        """Write ARGB color at (x, y), ignoring out-of-bounds pixels."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        pixel = y * self.line + x * 4
        self.data[pixel:pixel + 4] = color.to_bytes(4, "little")

    def close_window(self, param: object) -> int:
        """Request loop termination and return 0; param is unused."""
        self.m.mlx_loop_exit(self.mlx)
        return 0

    def handle_key(self, keycode: int, param: object) -> int:
        """Handle an MLX keycode and return 0; param is unused.

        Report regeneration errors without replacing the displayed maze.
        """
        # 65307 it's ESC in Linux
        if keycode == 65307:
            self.close_window(param)
        elif self.loading:
            return 0
        elif keycode == ord("r"):
            try:
                grid, path = self.regenerate()
            except (OSError, ValueError) as error:
                print(f"Cannot regenerate maze: {error}", file=sys.stderr)
                return 0
            self.grid, self.path = grid, path
            self.redraw()
        elif keycode == ord(" "):
            self.show_path = not self.show_path
            self.redraw()
        elif keycode == ord("c"):
            self.color_index = (self.color_index + 1) % len(WALL_COLORS)
            self.wall_color = WALL_COLORS[self.color_index]
            self.bg_index = (self.bg_index + 1) % len(BG_COLORS)
            self.bg_color = BG_COLORS[self.bg_index]
            self.index42 = (self.index42 + 1) % len(COLOR_42)
            self.color42 = COLOR_42[self.index42]
            self.redraw()
        return 0

    def thick_hline(self, x: int, y: int, length: int, color: int) -> None:
        """Draw a horizontal line at (x, y) with length and ARGB color."""
        for offset in range(self.thickness):
            for i in range(length):
                self.put_pixel(x + i, y + offset, color)

    def thick_vline(self, x: int, y: int, length: int, color: int) -> None:
        """Draw a vertical line at (x, y) with pixel length and ARGB color."""
        for offset in range(self.thickness):
            for i in range(length):
                self.put_pixel(x + offset, y + i, color)

    def draw_cell(self, cell: int, x0: int, y0: int) -> None:
        """Draw the walls encoded by cell at pixel origin (x0, y0)."""
        if cell & 0b0001:
            self.thick_hline(x0, y0, self.size + self.thickness,
                             self.wall_color)
        if cell & 0b0010:
            self.thick_vline(x0 + self.size, y0, self.size + self.thickness,
                             self.wall_color)
        if cell & 0b0100:
            self.thick_hline(x0, y0 + self.size, self.size + self.thickness,
                             self.wall_color)
        if cell & 0b1000:
            self.thick_vline(x0, y0, self.size + self.thickness,
                             self.wall_color)

    def draw_maze(self) -> None:
        """Draw the wall bits of every cell using the current wall colour."""
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                x0 = self.margin + x * self.size
                y0 = self.margin + y * self.size
                self.draw_cell(cell, x0, y0)

    def fill_cell(self, x: int, y: int, color: int) -> None:
        """Fill the centre of maze cell (x, y) with the given ARGB color."""
        x0 = self.margin + x * self.size
        y0 = self.margin + y * self.size
        pad = self.size // 4
        for j in range(pad, self.size - pad):
            for i in range(pad, self.size - pad):
                self.put_pixel(x0 + i, y0 + j, color)

    def paint_background(self, color: int) -> None:
        """Fill the maze area with the given ARGB color."""
        for y in range(len(self.grid)):
            for x in range(len(self.grid[0])):
                x0 = self.margin + x * self.size
                y0 = self.margin + y * self.size
                for j in range(self.size + 1):
                    for i in range(self.size + 1):
                        self.put_pixel(x0 + i, y0 + j, color)

    def clear(self) -> None:
        """Clear the image, including margins and footer, to black."""
        for y in range(self.height):
            for x in range(self.width):
                self.put_pixel(x, y, 0xFF000000)

    def center(self, x: int, y: int) -> tuple[int, int]:
        """Return the pixel coordinates of the centre of maze cell (x, y)."""
        px = self.margin + x * self.size + self.size // 2
        py = self.margin + y * self.size + self.size // 2
        return px, py

    def draw_path(self) -> None:
        """Draw the current solution as red segments between cell centres."""
        for i in range(len(self.path) - 1):
            x1, y1 = self.center(*self.path[i])
            x2, y2 = self.center(*self.path[i + 1])
            if y1 == y2:
                self.thick_hline(min(x1, x2), y1, abs(x2 - x1) +
                                 self.thickness, 0xFFFF0000)
            else:
                self.thick_vline(x1, min(y1, y2), abs(y2 - y1) +
                                 self.thickness, 0xFFFF0000)

    def redraw(self) -> None:
        """Render the current maze, markers, optional path and instructions."""
        self.clear()
        self.paint_background(self.bg_color)
        for cell in self.reserved:
            self.fill_cell(*cell, self.color42)
        if self.show_path:
            self.draw_path()
        self.fill_cell(*self.entry, 0xFF00FF00)
        self.fill_cell(*self.exit, 0xFFFF0000)
        self.draw_maze()
        self.m.mlx_put_image_to_window(self.mlx, self.win, self.img, 0, 0)
        self.draw_help()

    def run(self) -> None:
        """Run the MLX event loop and release its image, window and context.

        Propagate loop errors after releasing the allocated resources.
        """
        self.load_start = time.monotonic()
        try:
            self.m.mlx_loop(self.mlx)
        finally:
            self.m.mlx_destroy_image(self.mlx, self.img)
            self.m.mlx_destroy_window(self.mlx, self.win)
            self.m.mlx_release(self.mlx)
