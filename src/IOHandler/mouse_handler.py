import numpy as np
from scipy.spatial import Delaunay
from typing import TypedDict
import cv2 as cv
from src.triangulation.triangulation import get_points_from_position
from src.region_growing.region_growing import update_matrix
from src.IOHandler.keyboard_handler import keyboard_handler
from src.params import TRIANGLE_COLOR
from loguru import logger
from src.colors.colors import Colors, CustomColor
from typing import Union

START_POS_ZOOM: tuple[int, int] | None = None
END_POS_ZOOM: tuple[int, int] | None = None
IS_DRAWING_RECTANGLE = False


class MouseEventParams(TypedDict):
    matrix: np.ndarray
    origin_matrix: np.ndarray
    color_bar: np.ndarray
    win_name: str
    tri: Delaunay
    points: np.ndarray
    array_info: tuple[dict[tuple[int, int], Union[Colors, CustomColor]], int, int]
    selected_color: tuple[int, int, int]
    zoom_position: tuple[tuple[int, int], tuple[int, int]] | None


def handle_mouse_move(
    img: np.ndarray,
    x: int,
    y: int,
    font: int,
    points: np.ndarray,
    tri: Delaunay,
    win_name: str,
) -> None:
    global TRIANGLE_COLOR, START_POS_ZOOM, IS_DRAWING_RECTANGLE

    # Show current position
    cv.putText(
        img, f"Position: ({x}, {y})", (10, 30), font, 0.7, Colors.BLACK["value"], 2
    )

    # If we're drawing a rectangle, show it
    if IS_DRAWING_RECTANGLE and START_POS_ZOOM is not None:
        img = show_zoom_section(img, START_POS_ZOOM, (x, y))
        cv.putText(
            img, "Drawing rectangle...", (10, 60), font, 0.7, Colors.RED["value"], 2
        )
    else:
        # Normal triangle highlighting
        triangle_points = get_points_from_position(x, y, points=points, triangles=tri)

        if triangle_points is not None:
            p1, p2, p3 = triangle_points

            cv.line(img, p1, p2, TRIANGLE_COLOR, 2)
            cv.line(img, p2, p3, TRIANGLE_COLOR, 2)
            cv.line(img, p1, p3, TRIANGLE_COLOR, 2)

        else:
            cv.putText(
                img,
                "Outside triangulation",
                (10, 60),
                font,
                0.7,
                Colors.BLACK["value"],
                2,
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
    if x > number_col:
        logger.debug("get color")
        # Calculate which color square was clicked
        color_panel_x = x - number_col
        row_index = (y // size) * size
        col_index = (color_panel_x // size) * size

        # Find the color at this position
        color_position = (row_index, col_index)
        selected_color_enum = all_colors.get(color_position, Colors.RED)
        selected_color = (
            selected_color_enum["value"] if selected_color_enum else Colors.RED["value"]
        )
        TRIANGLE_COLOR = selected_color
        logger.info(
            f"Color position clicked: {color_position}, Color: {selected_color_enum['name']}"
        )
    else:
        logger.debug("fill triangle")
        mouse_point = np.array([y, x])
        params["matrix"] = update_matrix(
            matrix=params["matrix"],
            mouse_point=mouse_point,
            points=points,
            tri=tri,
            color=TRIANGLE_COLOR,
            threshold=threshold,
        )

        img = update_matrix(
            matrix=img,
            mouse_point=mouse_point,
            tri=tri,
            points=points,
            color=TRIANGLE_COLOR,
            threshold=threshold,
        )
        cv.imshow(win_name, img)


def show_zoom_section(
    matrix: np.ndarray,
    start_pos: tuple[int, int] | None,
    end_pos: tuple[int, int] | None,
) -> np.ndarray:
    """Draw a rectangle on the matrix to show the zoom selection"""
    if start_pos is None or end_pos is None:
        return matrix

    logger.trace(f"Drawing rectangle from {start_pos} to {end_pos}")
    result_matrix = cv.rectangle(
        matrix.copy(), start_pos, end_pos, Colors.BLACK["value"], 2
    )
    return result_matrix


def zoom_in_image(
    img: np.ndarray, params: MouseEventParams, zoom_win_name: str = "zoom"
) -> np.ndarray | None:
    global START_POS_ZOOM, END_POS_ZOOM
    if START_POS_ZOOM is None or END_POS_ZOOM is None:
        return None
    x_start, y_start = START_POS_ZOOM
    x_end, y_end = END_POS_ZOOM
    sub_matrix = img[y_start:y_end, x_start:x_end].copy()
    cv.namedWindow(zoom_win_name)
    cv.imshow(zoom_win_name, sub_matrix)

    while True:
        escape_value, _ = keyboard_handler()
        if escape_value:
            break

    cv.destroyWindow(zoom_win_name)
    return sub_matrix


def mouse_event(
    event: int, x: int, y: int, flags: int, params: MouseEventParams | None
) -> None:
    global TRIANGLE_COLOR, START_POS_ZOOM, END_POS_ZOOM, IS_DRAWING_RECTANGLE
    if params is None:
        return
    win_name = params.get("win_name", "window")
    img = params["matrix"].copy()
    tri = params["tri"]
    points = params["points"]
    zoom_position = params["zoom_position"]
    font = cv.FONT_HERSHEY_SIMPLEX

    if zoom_position is not None:
        (start_x, start_y), (end_x, end_y) = zoom_position
        x = x + start_x
        y = y + start_y

    if event == cv.EVENT_MOUSEMOVE:
        handle_mouse_move(
            img=img, x=x, y=y, font=font, points=points, tri=tri, win_name=win_name
        )
    elif event == cv.EVENT_LBUTTONDOWN:
        if not IS_DRAWING_RECTANGLE:
            handle_left_click(x, y, points, params, img, win_name)
    elif event == cv.EVENT_RBUTTONDOWN:
        logger.info(f"START holding right button at ({x}, {y})")
        START_POS_ZOOM = (x, y)
        IS_DRAWING_RECTANGLE = True
    elif event == cv.EVENT_RBUTTONUP:
        logger.info(f"END holding right button at ({x}, {y})")
        END_POS_ZOOM = (x, y)
        IS_DRAWING_RECTANGLE = False

        # Show final rectangle
        if START_POS_ZOOM is not None:
            _ = zoom_in_image(img, params=params)
            logger.info(f"Rectangle drawn from {START_POS_ZOOM} to {END_POS_ZOOM}")

        # Reset zoom positions
        START_POS_ZOOM = None
        END_POS_ZOOM = None
