import cv2 as cv
from loguru import logger
from src.IOHandler.reader import get_matrices, filter_matricies
from src.triangulation.triangulation import (
    triangulation,
    get_points_from_position,
)
import numpy as np
import sys
from typing import Any
from src.params import COLOR_PANEL_SIZE
from src.colors.colors import Colors

# Initialize global variable
TRIANGLE_COLOR = Colors.RED["value"]
COLORED_TRIANGLES = set()  # Pour suivre les triangles coloriés
IS_COMPLETE = False  # Pour bloquer le coloriage une fois terminé


def should_colorize_triangle(
    tri, points, triangle_index: int, threshold: float
) -> bool:
    """Check if a triangle should be colorized based on its largest segment"""
    triangle_vertices = tri.simplices[triangle_index]
    p1 = points[triangle_vertices[0]][::-1]  # Convert to (x, y)
    p2 = points[triangle_vertices[1]][::-1]
    p3 = points[triangle_vertices[2]][::-1]

    _ = np.array([p1, p2, p3])
    # TODO: Implement largest_segment_triangle function
    # largest_seg = largest_segment_triangle(triangle_points)
    # return largest_seg >= threshold
    return True  # Simplified logic for now


def update_matrix(
    matrix: np.ndarray,
    triangle: np.ndarray,
    color: tuple[int, int, int],
    threshold: float | int = 5,
    tri=None,
    points=None,
    triangle_index: int = -1,
) -> np.ndarray:
    global COLORED_TRIANGLES, IS_COMPLETE

    # Si déjà terminé, ne rien faire
    if IS_COMPLETE:
        return matrix

    logger.debug("Changing the color of the triangle and eligible neighbors")

    # Always colorize the clicked triangle
    triangle_points = np.array(triangle, dtype=np.int32)
    # TODO: Implement largest_segment_triangle function
    # largest_seg = largest_segment_triangle(triangle_points)
    # logger.debug(f"Main triangle largest segment: {largest_seg}")
    cv.fillPoly(matrix, [triangle_points], color)

    # Colorier les triangles voisins
    if tri is not None and points is not None and triangle_index >= 0:
        # TODO: Implement get_neighbor_triangles function
        # neighbor_indices = get_neighbor_triangles(tri, triangle_index)
        neighbor_indices = tri.neighbors[triangle_index]  # Using basic neighbor access
        logger.debug(f"Found {len(neighbor_indices)} neighbor triangles")

        for neighbor_idx in neighbor_indices:
            # Get neighbor triangle points
            neighbor_vertices = tri.simplices[neighbor_idx]
            np1 = tuple(points[neighbor_vertices[0]][::-1])
            np2 = tuple(points[neighbor_vertices[1]][::-1])
            np3 = tuple(points[neighbor_vertices[2]][::-1])

            neighbor_triangle = np.array([np1, np2, np3], dtype=np.int32)
            cv.fillPoly(matrix, [neighbor_triangle], color)

    return matrix


def handle_mouse_move(img, x, y, font, points, tri, win_name):
    cv.putText(
        img, f"Position: ({x}, {y})", (10, 30), font, 0.7, Colors.BLACK["value"], 2
    )
    points = get_points_from_position(x, y, points=points, triangles=tri)

    if points is not None:
        p1, p2, p3 = points

        cv.line(img, p1, p2, TRIANGLE_COLOR, 2)
        cv.line(img, p2, p3, TRIANGLE_COLOR, 2)
        cv.line(img, p1, p3, TRIANGLE_COLOR, 2)

    else:
        cv.putText(
            img, "Outside triangulation", (10, 60), font, 0.7, Colors.BLACK["value"], 2
        )

    cv.imshow(win_name, img)


def handle_click(x, y, points, params, img, win_name, threshold: float = 1.0):
    global TRIANGLE_COLOR
    tri = params["tri"]
    (all_colors, number_col, size) = params["array_info"]
    logger.info(f"Left click: ({x}, {y})")
    selected_color: tuple[int, int, int] = Colors.RED["value"]
    if x > number_col:
        logger.debug("get color")
        y_color = (y // size) * size
        selected_color = all_colors.get(y_color, Colors.RED["value"])
        TRIANGLE_COLOR = selected_color
    else:
        logger.debug("fill triangle")
        # Find triangle index and points
        mouse_point = np.array([y, x])
        triangle_index = tri.find_simplex(mouse_point)

        if triangle_index >= 0:
            triangle_points = get_points_from_position(
                x, y, points=points, triangles=tri
            )

            if triangle_points is not None:
                p1, p2, p3 = triangle_points
                triangle = np.array([p1, p2, p3])

                # Update the persistent matrix stored in params with neighbor checking
                params["matrix"] = update_matrix(
                    params["matrix"],
                    triangle,
                    TRIANGLE_COLOR,
                    threshold=threshold,
                    tri=tri,
                    points=points,
                    triangle_index=triangle_index,
                )

                # Update the current image copy and display it
                img = update_matrix(
                    img,
                    triangle,
                    TRIANGLE_COLOR,
                    threshold=threshold,
                    tri=tri,
                    points=points,
                    triangle_index=triangle_index,
                )
                cv.imshow(win_name, img)

    logger.debug(f"Selected color: {selected_color}")


def mouse_event(event: int, x: int, y: int, flags: int, params: Any | None):
    global TRIANGLE_COLOR
    if params is None or not isinstance(params, dict):
        return
    win_name = params.get("win_name", "window")
    img = params["matrix"].copy()
    tri = params["tri"]
    points = params["points"]
    pass_event = True
    font = cv.FONT_HERSHEY_SIMPLEX

    if event == cv.EVENT_MOUSEMOVE:
        handle_mouse_move(img, x, y, font, points, tri, win_name)
        pass_event = False
    elif event == cv.EVENT_LBUTTONDOWN:
        handle_click(x, y, points, params, img, win_name)
        pass_event = False
    elif event == cv.EVENT_RBUTTONDOWN:
        logger.info(f"Right click: ({x}, {y})")
        r, g, b = img[y, x]
        cv.putText(img, f"{r},{g},{b}", (x, y), font, 1, Colors.BLACK["value"], 2)
    else:
        pass_event = False

    if pass_event:
        cv.imshow(win_name, img)


def display(
    win_name: str,
    matrix: np.ndarray,
    filtered_matrix: np.ndarray,
    all_colors: dict,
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
        "selected_color": Colors.RED["value"],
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
    starting_position: int,
    size: int = 50,
) -> dict:
    logger.debug("🏁 Adding new color to the map")
    nl, nc, n_color = vect.shape
    start_row = starting_position
    end_row = min(start_row + size, nl)
    end_col = min(size, nc)

    color_square = np.full(
        (end_row - start_row, end_col, n_color), color, dtype=vect.dtype
    )

    vect[start_row:end_row, 0:end_col] = color_square
    return {starting_position: color}


def add_all_colors(
    color_panel, colors: list[tuple[int, int, int]], size: int = 50
) -> dict:
    logger.debug("🏁 Adding all the colors to the table of color")
    all_colors = {}
    for i, color in enumerate(colors):
        all_colors.update(
            add_color_to_vect(
                vect=color_panel,
                color=color,
                starting_position=i * size,
                size=size,
            )
        )
    return all_colors


def create_color_panel(
    matrix_shape: tuple,
    size: int = 50,
    colors: list[tuple[int, int, int]] | None = None,
) -> tuple[np.ndarray, dict]:
    logger.debug("Starting to add the color panel")
    number_line, _, number_color = matrix_shape
    color_panel = np.zeros((number_line, size, number_color), dtype=np.uint8)

    colors = (
        [
            Colors.RED["value"],
            Colors.GREEN["value"],
            Colors.BLUE["value"],
            Colors.CYAN["value"],
            Colors.MAGENTA["value"],
            Colors.WHITE["value"],
        ]
        if colors is None
        else colors
    )

    all_colors = add_all_colors(color_panel=color_panel, colors=colors)

    logger.debug(f"all the colors are: {all_colors}")
    return color_panel, all_colors


def main():
    matrices = get_matrices(None)
    filtered_matricies = filter_matricies(matricies=matrices)
    if filtered_matricies is None:
        return
    if matrices is None:
        sys.exit(0)

    for i, mat in enumerate(matrices):
        color_panel, all_colors = create_color_panel(
            matrix_shape=mat.shape, size=COLOR_PANEL_SIZE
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
