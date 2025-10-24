import cv2 as cv
from loguru import logger
from src.IOHandler.reader import get_matrices, filter_matricies
from src.triangulation.triangulation import triangulation
import numpy as np
import sys
from src.IOHandler.mouse_handler import (
    MouseEventParams,
    handle_mouse_move,
    handle_left_click,
)
from src.params import COLORS, COLOR_PANEL_SIZE, TRIANGLE_COLOR
from math import ceil


def mouse_event(
    event: int, x: int, y: int, flags: int, params: MouseEventParams | None
) -> None:
    global TRIANGLE_COLOR
    if params is None:
        return
    win_name = params.get("win_name", "window")
    img = params["matrix"].copy()
    tri = params["tri"]
    points = params["points"]
    font = cv.FONT_HERSHEY_SIMPLEX

    if event == cv.EVENT_MOUSEMOVE:
        handle_mouse_move(
            img=img, x=x, y=y, font=font, points=points, tri=tri, win_name=win_name
        )
    elif event == cv.EVENT_LBUTTONDOWN:
        handle_left_click(x, y, points, params, img, win_name)
    elif event == cv.EVENT_RBUTTONDOWN:
        logger.info(f"Right click: ({x}, {y})")
        r, g, b = img[y, x]
        cv.putText(img, f"{r},{g},{b}", (x, y), font, 1, COLORS["BLACK"], 2)


def display(
    win_name: str,
    matrix: np.ndarray,
    filtered_matrix: np.ndarray,
    all_colors: dict[tuple[int, int], tuple[int, int, int]],
    number_col: int,
    size: int,
) -> None:
    logger.debug(f"Window: {win_name}")
    tri, points = triangulation(filtered_matrix)
    cv.namedWindow(win_name)
    cv.imshow(win_name, matrix)

    params = {
        "matrix": matrix,
        "win_name": win_name,
        "tri": tri,
        "points": points,
        "array_info": (all_colors, number_col, size),
        "selected_color": COLORS["RED"],
    }

    cv.setMouseCallback(win_name, mouse_event, param=params)

    while True:
        key = cv.waitKey(20) & 0xFF
        if key == 27 or key == ord("q"):
            logger.info("ESC pressed, closing window.")
            break

    cv.destroyWindow(win_name)


def add_color_to_vect(
    vect: np.ndarray,
    color: tuple[int, int, int],
    starting_position: tuple[int, int],
    size: int = 50,
) -> dict[tuple[int, int], tuple[int, int, int]]:
    logger.debug("🏁 Adding new color to the map")
    nl, nc, n_color = vect.shape
    start_row, start_col = starting_position
    end_row = min(start_row + size, nl)
    end_col = min(start_col + size, nc)

    color_square = np.full(
        (end_row - start_row, end_col - start_col, n_color), color, dtype=vect.dtype
    )

    vect[start_row:end_row, start_col:end_col] = color_square
    return {starting_position: color}


def add_all_colors(
    color_panel: np.ndarray, colors: list[tuple[int, int, int]], size: int = 50
) -> dict[tuple[int, int], tuple[int, int, int]]:
    logger.debug("🏁 Adding all the colors to the table of color")
    all_colors: dict[tuple[int, int], tuple[int, int, int]] = {}

    nl, nc, _ = color_panel.shape
    colors_per_column = nl // size
    colors_per_row = nc // size

    for i, color in enumerate(colors):
        row = i % colors_per_column
        col = i // colors_per_column

        # Stop if we exceed the available space
        if col >= colors_per_row:
            logger.warning(f"Not enough space for all colors. Stopping at color {i}")
            break

        color_dict = add_color_to_vect(
            vect=color_panel,
            color=color,
            starting_position=(row * size, col * size),
            size=size,
        )
        all_colors.update(color_dict)

    return all_colors


def create_color_panel(
    matrix_shape: tuple[int, int, int],
    size: int = 50,
    colors: list[tuple[int, int, int]] | None = None,
) -> tuple[np.ndarray, dict[tuple[int, int], tuple[int, int, int]]]:
    logger.debug("Starting to add the color panel")

    colors = (
        [
            COLORS["RED"],
            COLORS["GREEN"],
            COLORS["BLUE"],
            COLORS["CYAN"],
            COLORS["MAGENTA"],
            COLORS["WHITE"],
        ]
        if colors is None
        else colors
    )

    number_line, _, number_color = matrix_shape
    number_color_per_col = number_line // size
    number_col_to_add = ceil(len(colors) / number_color_per_col)
    print(f"Need: {number_col_to_add} column")
    color_panel = np.zeros(
        (number_line, number_col_to_add * size, number_color), dtype=np.uint8
    )

    all_colors = add_all_colors(color_panel=color_panel, colors=colors, size=size)

    logger.debug(f"all the colors are: {all_colors}")
    return color_panel, all_colors


def main():
    matrices = get_matrices(None)
    filtered_matricies = filter_matricies(matricies=matrices)
    if filtered_matricies is None:
        return
    if matrices is None:
        sys.exit(0)

    col = list(COLORS.values())

    for i, mat in enumerate(matrices):
        color_panel, all_colors = create_color_panel(
            matrix_shape=mat.shape, size=COLOR_PANEL_SIZE, colors=col
        )
        _, number_col, _ = mat.shape
        updated_matrix = np.concatenate([mat, color_panel], axis=1)
        filtered_matrix = filtered_matricies[i]
        display(
            f"Window - {i + 1}",
            updated_matrix,
            filtered_matrix,
            all_colors,
            number_col,
            COLOR_PANEL_SIZE,
        )
        break


if __name__ == "__main__":
    main()
