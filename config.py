def read_config(path: str) -> dict[str, str]:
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

    required_keys = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")

    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing mandatory key: {key}")

    return config

def parse_position(value: str) -> tuple[int, int]:
    x, y = value.split(",")
    return int(x), int(y)
