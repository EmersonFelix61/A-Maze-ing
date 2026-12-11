from generator import MazeGenerator
from viewer import MazeView

grid = MazeGenerator(10, 8).generate_maze((0, 0), 42)
MazeView(grid, 30, (0, 0), (9, 7)).run()
