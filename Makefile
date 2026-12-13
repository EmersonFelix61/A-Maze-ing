PYTHON = .venv/bin/python
CONFIG ?= config.txt
DISTRO = $(shell . /etc/os-release && echo $$ID)
MLX = dependencies/$(DISTRO)/mlx-2.2-py3-none-any.whl

.PHONY: install run debug clean lint

install:
	test -f "$(MLX)" || { echo "Missing MLX wheel: $(MLX)" >&2; exit 1; }
	python3 -m venv .venv
	$(PYTHON) -m pip install --no-cache-dir -r requirements.txt "$(MLX)"

run:
	$(PYTHON) a_maze_ing.py "$(CONFIG)"

debug:
	$(PYTHON) -m pdb a_maze_ing.py "$(CONFIG)"

clean:
	find . -path './.venv' -prune -o -type d -name '__pycache__' -exec rm -rf {} +
	rm -rf .mypy_cache
	rm -rf build/ *.egg-info/ dist/

lint:
	$(PYTHON) -m flake8 . --extend-exclude=.venv,build
	$(PYTHON) -m mypy . --exclude '(\.venv|build)/' \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--check-untyped-defs \
		--disallow-untyped-defs
