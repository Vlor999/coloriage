import cv2 as cv
from loguru import logger
from src.IOHandler.reader import get_matrices, filter_matricies
from src.triangulation.triangulation import triangulation
import numpy as np
import sys
from typing import Any

def get_points_from_position(x: int, y: int, points, triangles) -> tuple | None:
    mouse_point = np.array([y, x])
    triangle_index = triangles.find_simplex(mouse_point)
    if triangle_index < 0: 
        return None
    
    triangle_vertices = triangles.simplices[triangle_index]
    p1 = tuple(points[triangle_vertices[0]][::-1])
    p2 = tuple(points[triangle_vertices[1]][::-1])
    p3 = tuple(points[triangle_vertices[2]][::-1])
    
    return p1, p2, p3

def mouse_event(event: int, x: int, y: int, flags: int, params: Any | None):
    if params is None or not isinstance(params, dict):
        return
    win_name = params.get("win_name", "window")
    img = params["matrix"].copy()
    tri = params["tri"]
    points = params["points"]
    pass_event = True
    font = cv.FONT_HERSHEY_SIMPLEX
    
    if event == cv.EVENT_MOUSEMOVE:
        # Continuously display mouse position
        cv.putText(img, f"Position: ({x}, {y})", (10, 30), font, 0.7, (0, 255, 0), 2)
        
        mouse_point = np.array([y, x])
        triangle_index = tri.find_simplex(mouse_point)

        points = get_points_from_position(x, y, points=points, triangles=tri)
        
        if points is not None:
            p1, p2, p3 = points
            
            # Draw the triangle
            cv.line(img, p1, p2, (0, 0, 255), 2)  # Red line
            cv.line(img, p2, p3, (0, 0, 255), 2)
            cv.line(img, p1, p3, (0, 0, 255), 2)
            
            cv.putText(img, f"Triangle: {triangle_index}", (10, 60), font, 0.7, (0, 255, 255), 2)
        else:
            cv.putText(img, "Outside triangulation", (10, 60), font, 0.7, (0, 0, 255), 2)
        
        cv.imshow(win_name, img)
        pass_event = False
    elif event == cv.EVENT_LBUTTONDOWN:
        logger.info(f"Left click: ({x}, {y})")
        cv.putText(img, f"{x},{y}", (x, y), font, 1, (255, 0, 0), 2)
    elif event == cv.EVENT_RBUTTONDOWN:
        logger.info(f"Right click: ({x}, {y})")
        r, g, b = img[y, x]
        cv.putText(img, f"{r},{g},{b}", (x, y), font, 1, (255, 255, 0), 2)
    else:
        pass_event = False

    if pass_event:
        cv.imshow(win_name, img)


def display(win_name: str, matrix: np.ndarray, filtered_matrix: np.ndarray) -> None:
    logger.debug(f"Window: {win_name}")
    tri, points = triangulation(filtered_matrix)
    cv.namedWindow(win_name)
    cv.imshow(win_name, matrix)

    # register callback
    params = {"matrix": matrix, "win_name": win_name, "tri": tri, "points": points}
    cv.setMouseCallback(win_name, mouse_event, param=params)

    while True:
        key = cv.waitKey(20) & 0xFF
        if key == 27 or key == ord("q"):
            logger.info("ESC pressed, closing window.")
            break

    cv.destroyWindow(win_name)


def main():
    matrices = get_matrices(None)
    filtered_matricies = filter_matricies(matricies=matrices)
    if filtered_matricies is None:
        return
    if matrices is None:
        sys.exit(0)

    for i, mat in enumerate(matrices):
        filtered_matrix = filtered_matricies[i]
        display(f"Window - {i + 1}", mat, filtered_matrix)
        break


if __name__ == "__main__":
    main()
