from typing import TypedDict
from parsing import (
    check_entry,
    check_exit,
    check_height,
    check_isperfect,
    check_outputfile,
    check_width,
    check_seed,
)


def read_config(path: str) -> dict[str, str]:
    """Read KEY=VALUE pairs from the UTF-8 file at path.

    Return a string dictionary. Raise ValueError for invalid syntax or missing
    keys, and OSError if the file cannot be read.
    """
    config: dict[str, str] = {}

    with open(path, encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if "=" not in line:
                raise ValueError(f"Line {line_number}: expected KEY=VALUE.")

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()

            if not key or not value:
                raise ValueError(f"Line {line_number}: KEY or VALUE empty.")

            if key in config:
                raise ValueError(f"Line {line_number}: duplicate key")

            config[key] = value

    required_keys = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE",
                     "PERFECT")

    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing mandatory key: {key}")

    return config


class MazeConfig(TypedDict):
    """Store validated dimensions, endpoints, output path, mode and seed."""

    WIDTH: int
    HEIGHT: int
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    PERFECT: bool
    OUTPUT_FILE: str
    SEED: int | None


def load_config(path: str) -> MazeConfig:
    """Validate the file at path and return a typed maze configuration.

    Raise ValueError for invalid values or OSError for unreadable files.
    """
    config = read_config(path)
    width = check_width(config["WIDTH"])
    height = check_height(config["HEIGHT"])
    entry = check_entry(config["ENTRY"])
    exit_position = check_exit(config["EXIT"])
    perfect = check_isperfect(config["PERFECT"])
    output_file = check_outputfile(config["OUTPUT_FILE"])

    if not (0 <= entry[0] < width and 0 <= entry[1] < height):
        raise ValueError("Entry is outside the maze.")
    if not (0 <= exit_position[0] < width and 0 <= exit_position[1] < height):
        raise ValueError("Exit is outside the maze.")
    if entry == exit_position:
        raise ValueError("ENTRY and EXIT must be different.")

    return {
        "WIDTH": width,
        "HEIGHT": height,
        "ENTRY": entry,
        "EXIT": exit_position,
        "PERFECT": perfect,
        "OUTPUT_FILE": output_file,
        "SEED": check_seed(config["SEED"]) if "SEED" in config else None,
    }
