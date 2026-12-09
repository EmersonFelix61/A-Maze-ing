
from mlx import Mlx


class MazeView:
    def __init__(self, width: int, height: int) -> None:
        self.m = Mlx()
        self.mlx = self.m.mlx_init()
        self.win = self.m.mlx_new_window(self.mlx, width, height, "A-Maze-ing")

        self.m.mlx_hook(self.win, 33, 0, self.close_window, None)
        self.m.mlx_hook(self.win, 2, 1 << 0, self.handle_key, None)

    def close_window(self, param) -> int:
        self.m.mlx_loop_exit(self.mlx)
        return 0

    def handle_key(self, keycode: int, param) -> int:
        # 65307 it's ESC in Linux
        if keycode == 65307:
            self.close_window(param)
        return 0

    def run(self) -> None:
        self.m.mlx_loop(self.mlx)
        self.m.mlx_destroy_window(self.mlx, self.win)
        self.m.mlx_release(self.mlx)
