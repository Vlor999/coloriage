import cv2 as cv
from loguru import logger
from src.IOHandler.reader import get_matrices, filter_matricies
from src.triangulation.triangulation import triangulation_threads
import numpy as np
from typing import Union
import sys
from src.IOHandler.mouse_handler import mouse_event
from src.IOHandler.keyboard_handler import keyboard_handler
from src.params import COLOR_PANEL_SIZE, EXIT, EXIT_FAILED, EXIT_SUCCESS
from src.colors.colors import Colors, CustomColor
from math import ceil
from src.IOHandler.mouse_handler import MouseEventParams


def update_color_bar(
    params: MouseEventParams, color: tuple[int, int, int] | None
) -> None:
    logger.debug(f"🏁 Updating the color bar with new color: {color}")

    if color is None:
        logger.warning("No color provided to update_color_bar")
        return

    # Get the color bar and other necessary parameters
    color_bar = params["color_bar"]
    _, init_nc, _ = params["origin_matrix"].shape
    current_image = params["matrix"][:, :init_nc, :]
    all_colors, _, size = params["array_info"]

    # Find the first available position in the color bar
    nl, nc, n_color = color_bar.shape
    colors_per_column = nl // size
    colors_per_row = nc // size

    # Check if there's space for a new color
    current_color_count = len(all_colors)
    max_colors = colors_per_column * colors_per_row

    if current_color_count >= max_colors:
        logger.warning("Color bar is full, cannot add more colors")
        return

    # Calculate position for the new color
    row = current_color_count % colors_per_column
    col = current_color_count // colors_per_column
    starting_position = (row * size, col * size)

    # Create a custom color object for the new color
    custom_color = CustomColor(value=color, name=f"CUSTOM_{current_color_count}")

    # Add the color to the color bar
    start_row, start_col = starting_position
    end_row = min(start_row + size, nl)
    end_col = min(start_col + size, nc)

    # Color is already in BGR format from keyboard handler
    color_square = np.full(
        (end_row - start_row, end_col - start_col, n_color),
        color,
        dtype=color_bar.dtype,
    )

    color_bar[start_row:end_row, start_col:end_col] = color_square

    # Update the all_colors dictionary
    all_colors[starting_position] = custom_color

    # Update the display
    concat = np.concatenate([current_image, color_bar], axis=1)
    params["matrix"] = concat
    cv.imshow(params["win_name"], concat)

    logger.success(
        f"Added new color {color} to color bar at position {starting_position}"
    )


def display(
    win_name: str,
    matrix: np.ndarray,
    color_bar: np.ndarray,
    tri_points: tuple,
    all_colors: dict[tuple[int, int], Union[Colors, CustomColor]],
    size: int,
) -> None:
    logger.debug(f"🏁 Display the window: {win_name}")
    tri, points = tri_points

    concat = np.concatenate([matrix, color_bar], axis=1)

    cv.namedWindow(win_name)
    cv.imshow(win_name, concat)

    _, number_col, _ = matrix.shape

    params: MouseEventParams = {
        "matrix": concat,
        "origin_matrix": matrix,
        "color_bar": color_bar,
        "win_name": win_name,
        "tri": tri,
        "points": points,
        "array_info": (all_colors, number_col, size),
        "selected_color": Colors.RED["value"],
        "zoom_position": None,
    }

    cv.setMouseCallback(win_name, mouse_event, param=params)

    while True:
        escape_value, args = keyboard_handler()
        if escape_value == EXIT:
            break
        color = args.get("color", None)
        if color is not None:
            update_color_bar(params, color)

    cv.destroyWindow(win_name)
    logger.success("🎬 end of the drawing session")


def add_color_to_vect(
    vect: np.ndarray,
    color: Colors,
    starting_position: tuple[int, int],
    size: int = COLOR_PANEL_SIZE,
) -> dict[tuple[int, int], Colors]:
    logger.debug("🏁 Adding new color to the map")
    nl, nc, n_color = vect.shape
    start_row, start_col = starting_position
    end_row = min(start_row + size, nl)
    end_col = min(start_col + size, nc)

    color_value = color.value["value"]

    color_square = np.full(
        (end_row - start_row, end_col - start_col, n_color),
        color_value,
        dtype=vect.dtype,
    )

    vect[start_row:end_row, start_col:end_col] = color_square
    return {starting_position: color}


def add_all_colors(
    color_panel: np.ndarray, size: int = COLOR_PANEL_SIZE
) -> dict[tuple[int, int], Union[Colors, CustomColor]]:
    logger.debug("🏁 Adding all the colors to the table of color")
    all_colors: dict[tuple[int, int], Union[Colors, CustomColor]] = {}

    nl, nc, _ = color_panel.shape
    colors_per_column = nl // size
    colors_per_row = nc // size

    i = 0
    for color_obj in Colors:
        row = i % colors_per_column
        col = i // colors_per_column

        # Stop if we exceed the available space
        if col >= colors_per_row:
            logger.warning(f"Not enough space for all colors. Stopping at color {i}")
            break

        color_dict = add_color_to_vect(
            vect=color_panel,
            color=color_obj,
            starting_position=(row * size, col * size),
            size=size,
        )
        all_colors.update(color_dict)
        i += 1

    return all_colors


def create_color_panel(
    matrix_shape: tuple[int, int, int],
    size: int = COLOR_PANEL_SIZE,
) -> tuple[np.ndarray, dict[tuple[int, int], Union[Colors, CustomColor]]]:
    logger.debug("Starting to add the color panel")

    number_line, _, number_color = matrix_shape
    number_color_per_col = number_line // size
    number_col_to_add = ceil(len(Colors) / number_color_per_col)

    color_panel = np.zeros(
        (number_line, number_col_to_add * size, number_color), dtype=np.uint8
    )

    all_colors = add_all_colors(color_panel=color_panel, size=size)
    logger.debug(f"all the colors are: {all_colors}")

    return color_panel, all_colors


def main():
    matrices = get_matrices(None)
    if matrices is None:
        sys.exit(EXIT_FAILED)

    filtered_matricies = filter_matricies(matricies=matrices)
    triangulated = triangulation_threads(filtered_matricies)

    if filtered_matricies is None:
        sys.exit(EXIT_FAILED)

    for i, mat in enumerate(matrices):
        color_panel, all_colors = create_color_panel(
            matrix_shape=mat.shape, size=COLOR_PANEL_SIZE
        )
        tri_points = triangulated[i]
        display(
            f"Window - {i + 1}",
            matrix=mat,
            color_bar=color_panel,
            tri_points=tri_points,
            all_colors=all_colors,
            size=COLOR_PANEL_SIZE,
        )
    sys.exit(EXIT_SUCCESS)


if __name__ == "__main__":
    main()
