import numpy as np
from scipy.spatial import Delaunay
from typing import TypedDict
import cv2 as cv
from src.params import COLORS
from src.triangulation.triangulation import get_points_from_position
from src.region_growing.region_growing import update_matrix
from src.params import TRIANGLE_COLOR
from loguru import logger


class MouseEventParams(TypedDict):
    matrix: np.ndarray
    win_name: str
    tri: Delaunay
    points: np.ndarray
    array_info: tuple[dict[tuple[int, int], tuple[int, int, int]], int, int]
    selected_color: tuple[int, int, int]


def handle_mouse_move(
    img: np.ndarray,
    x: int,
    y: int,
    font: int,
    points: np.ndarray,
    tri: Delaunay,
    win_name: str,
) -> None:
    global TRIANGLE_COLOR
    cv.putText(img, f"Position: ({x}, {y})", (10, 30), font, 0.7, COLORS["BLACK"], 2)
    triangle_points = get_points_from_position(x, y, points=points, triangles=tri)

    if triangle_points is not None:
        p1, p2, p3 = triangle_points

        cv.line(img, p1, p2, TRIANGLE_COLOR, 2)
        cv.line(img, p2, p3, TRIANGLE_COLOR, 2)
        cv.line(img, p1, p3, TRIANGLE_COLOR, 2)

    else:
        cv.putText(
            img, "Outside triangulation", (10, 60), font, 0.7, COLORS["BLACK"], 2
        )

    cv.imshow(win_name, img)


def handle_left_click(
    x: int,
    y: int,
    points: np.ndarray,
    params: MouseEventParams | None,
    img: np.ndarray,
    win_name: str,
    threshold: float | int = 7.0,
) -> None:
    global TRIANGLE_COLOR
    if params is None:
        logger.warning("`params` is None")
        return
    tri = params["tri"]
    (all_colors, number_col, size) = params["array_info"]
    logger.info(f"Left click: ({x}, {y})")
    selected_color: tuple[int, int, int] = COLORS["RED"]
    if x > number_col:
        logger.debug("get color")
        # Calculate which color square was clicked
        color_panel_x = x - number_col
        row_index = (y // size) * size
        col_index = (color_panel_x // size) * size

        # Find the color at this position
        color_position = (row_index, col_index)
        selected_color = all_colors.get(color_position, COLORS["RED"])
        TRIANGLE_COLOR = selected_color
        logger.debug(f"Color position clicked: {color_position}")
    else:
        logger.debug("fill triangle")
        # Find triangle index and points
        mouse_point = np.array([y, x])
        # Update the persistent matrix stored in params with neighbor checking
        params["matrix"] = update_matrix(
            matrix=params["matrix"],
            mouse_point=mouse_point,
            points=points,
            tri=tri,
            color=TRIANGLE_COLOR,
            threshold=threshold,
        )

        # Update the current image copy and display it
        img = update_matrix(
            matrix=img,
            mouse_point=mouse_point,
            tri=tri,
            points=points,
            color=TRIANGLE_COLOR,
            threshold=threshold,
        )
        cv.imshow(win_name, img)

    logger.debug(f"Selected color: {selected_color}")
