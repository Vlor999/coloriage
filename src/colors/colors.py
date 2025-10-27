from enum import Enum


class CustomColor:
    def __init__(self, value: tuple[int, int, int], name: str) -> None:
        self.value = {"value": value, "name": name}

    def __getitem__(self, key: str):
        return self.value[key]

    def __setitem__(self, key: str, newvalue):
        self.value[key] = newvalue

    def __str__(self) -> str:
        return self.value["name"]

    def __repr__(self) -> str:
        return self.value["name"]


class Colors(Enum):
    WHITE = {"value": (255, 255, 255), "name": "WHITE"}
    BLACK = {"value": (0, 0, 0), "name": "BLACK"}
    GRAY = {"value": (128, 128, 128), "name": "GRAY"}
    LIGHT_GRAY = {"value": (200, 200, 200), "name": "LIGHT_GRAY"}
    DARK_GRAY = {"value": (50, 50, 50), "name": "DARK_GRAY"}
    # Primary / Secondary,
    BLUE = {"value": (255, 0, 0), "name": "BLUE"}
    GREEN = {"value": (0, 255, 0), "name": "GREEN"}
    RED = {"value": (0, 0, 255), "name": "RED"}
    CYAN = {"value": (255, 255, 0), "name": "CYAN"}
    MAGENTA = {"value": (255, 0, 255), "name": "MAGENTA"}
    YELLOW = {"value": (0, 255, 255), "name": "YELLOW"}
    # Variations,
    ORANGE = {"value": (0, 165, 255), "name": "ORANGE"}
    PURPLE = {"value": (128, 0, 128), "name": "PURPLE"}
    PINK = {"value": (203, 192, 255), "name": "PINK"}
    BROWN = {"value": (42, 42, 165), "name": "BROWN"}
    GOLD = {"value": (0, 215, 255), "name": "GOLD"}
    SILVER = {"value": (192, 192, 192), "name": "SILVER"}
    TURQUOISE = {"value": (208, 224, 64), "name": "TURQUOISE"}
    NAVY = {"value": (128, 0, 0), "name": "NAVY"}
    TEAL = {"value": (128, 128, 0), "name": "TEAL"}
    LIME = {"value": (0, 255, 128), "name": "LIME"}
    # Pastel / Soft tones,
    PASTEL_BLUE = {"value": (255, 229, 204), "name": "PASTEL_BLUE"}
    PASTEL_GREEN = {"value": (204, 255, 204), "name": "PASTEL_GREEN"}
    PASTEL_PINK = {"value": (255, 204, 229), "name": "PASTEL_PINK"}
    PASTEL_YELLOW = {"value": (204, 255, 255), "name": "PASTEL_YELLOW"}
    PASTEL_PURPLE = {"value": (229, 204, 255), "name": "PASTEL_PURPLE"}

    def __str__(self) -> str:
        return self.value["name"]

    def __getitem__(self, key):
        return self.value[key]

    def __repr__(self) -> str:
        return self.value["name"]

    def __len__(self) -> int:
        return len(self.value)
