from pathlib import Path


def check_width(width: str) -> int:
    """Checking if WIDTH and HEIGHT are valid keys.

        Args:
            width: width value read from the configuration file.
        Return:
            Return width as valid integers.
        Raises:
            ValueError: If is not an integer.
            ValueError: If is less than or equal to 0.
            """
    try:
        width_check = int(width)
    except ValueError as e:
        err = f"WIDTH must be integer, \
got: WIDTH:{width}"
        raise ValueError(err) from e

    if width_check <= 0:
        zero: str = f"WIDTH must be greater than 0, \
got: WIDTH:{width}"
        raise ValueError(zero)
    return width_check


def check_height(height: str) -> int:
    """Checking if HEIGHT are valid keys.

        Args:
            height: height value read from the configuration file.
        Return:
            Return height as valid integers.
        Raises:
            ValueError: If is not an integer.
            ValueError: If is less than or equal to 0.
            """
    try:
        heigth_check = int(height)
    except ValueError as e:
        err = f"HEIGHT must be integer, \
got: HEIGHT:{height}"
        raise ValueError(err) from e

    if heigth_check <= 0:
        zero: str = f"HEIGHT must be greater than 0, \
got: HEIGHT:{height}"
        raise ValueError(zero)
    return heigth_check


def check_entry(entry: str) -> tuple[int, int]:
    """ Checking if the entry coordinates are valids.
    Args:
        entry: Entry coordinates in x, y format
    Return:
        Return entry as a tuple of integers
    Raises:
        ValueError: If is not an integer.
        ValueError: If Entry is not in x, y format"""

    format_entry: str = f"ENTRY must be in (x, y) format, got: ({entry})"
    parts_entry = entry.split(",")
    if len(parts_entry) != 2:
        raise ValueError(format_entry)
    x, y = entry.split(",")

    try:
        entry_check: tuple[int, int] = (int(x), int(y))
    except ValueError as e:
        entryerr = f"ENTRY must be an integer, got: ({entry})"
        raise ValueError(entryerr) from e
    return entry_check


def check_exit(exit_maze: str) -> tuple[int, int]:
    """ Checking if the exit_maze coordinates are valids.
    Args:
        exit_maze: Exit coordinates in x, y format
    Return:
        Return exit_maze as a tuple of integers
    Raises:
        ValueError: If is not an integer.
        ValueError: If Exit is not in x, y format"""

    format_exit: str = f"EXIT must be in (x, y) format, got: ({exit_maze})"
    parts_exit = exit_maze.split(",")
    if len(parts_exit) != 2:
        raise ValueError(format_exit)
    x, y = exit_maze.split(",")

    try:
        exit_check: tuple[int, int] = (int(x), int(y))
    except ValueError as e:
        exiterr = f"EXIT must be an integer, got: ({exit_maze})"
        raise ValueError(exiterr) from e
    return exit_check


def check_outputfile(file: str) -> str:
    """ Check if the OUTPUTFILE is suitable for a file.
    Args:
        File: name or path of the file.
    return:
        The validated output file name.
    Raises:
        ValueError: If OUTPUTFILE value is a directory.
        ValueError: If OUTPUTFILE value is a path that doesn't exist.
    """
    path = Path(file)
    if not file.strip():
        return "No file"
    if path.is_dir():
        isdir: str = f"OUTPUTFILE is a directory: {file}"
        raise ValueError(isdir)

    parent = path.parent
    if not parent.exists():
        not_parent: str = "OUTPUTFILE path doesn't exist"
        raise ValueError(not_parent)
    return file


def check_isperfect(perfect: str) -> bool:
    """ Validate and convert the PERFECT configuration option.
    Args:
        perfect: PERFECT value read from the configuration file.
    Returns:
        True or False according to the configuration value.
    Raises:
        ValueError: If PERFECT value not True/TRUE or False/FALSE
    """

    if perfect == "TRUE" or perfect == "True":
        return True
    if perfect == "False" or perfect == "FALSE":
        return False
    raise ValueError(f"PERFECT must be True or False, got: {perfect}")


def check_seed(seed: str) -> int:
    """Validate the SEED value (must be an integer)."""
    try:
        return int(seed)
    except ValueError as e:
        raise ValueError(f"SEED must be integer, got: {seed}") from e


if __name__ == "__main__":
    try:
        print(check_width("1"))
    except ValueError as e:
        print(f"Error: {e}")
    try:
        print(check_height("1"))
    except ValueError as e:
        print(f"Error: {e}")
    try:
        print(check_entry("1, 1"))
    except ValueError as e:
        print(f"Error: {e}")
    try:
        print(check_exit("1, 0"))
    except ValueError as e:
        print(f"Error: {e}")
    try:
        print(check_outputfile(""))
    except ValueError as e:
        print(f"Error: {e}")
    try:
        print(check_isperfect("True"))
    except ValueError as e:
        print(f"Error: {e}")
