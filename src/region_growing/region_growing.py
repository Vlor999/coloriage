import numpy as np
import cv2 as cv
from loguru import logger
from src.Timer.Timer import Timer
from scipy.spatial import Delaunay
from collections import deque

from src.params import COLORS


def update_matrix(
    matrix: np.ndarray,
    mouse_point: np.ndarray | None,
    points: np.ndarray | None,
    tri: Delaunay,
    color: tuple[int, int, int] = COLORS["RED"],
    threshold: float | int = 7.0,
) -> np.ndarray:
    logger.debug("Changing the color of the triangle and eligible neighbors")
    if mouse_point is None:
        logger.warning("The mouse position is None")
        raise Exception("Mouse point is None")

    if points is None:
        logger.warning("The points is None")
        raise Exception("Pooints point is None")

    region_growing(
        matrix=matrix,
        color=color,
        tri=tri,
        points=points,
        threshold=threshold,
        mouse_point=mouse_point,
    )

    return matrix


def fill_triangle(matrix, vertices, points, color) -> None:
    p1 = tuple(points[vertices[0]][::-1])
    p2 = tuple(points[vertices[1]][::-1])
    p3 = tuple(points[vertices[2]][::-1])

    triangle_points = np.array([p1, p2, p3], dtype=np.int32)

    cv.fillPoly(matrix, [triangle_points], color)


def get_area(index_tri, tri: Delaunay, points: np.ndarray) -> float:
    """Calculate the area of a triangle given its index in the triangulation."""
    if index_tri < 0 or index_tri >= len(tri.simplices):
        logger.warning(f"Invalid triangle index: {index_tri}")
        return 0.0

    vert = tri.simplices[index_tri]

    y1, x1 = points[vert[0]]
    y2, x2 = points[vert[1]]
    y3, x3 = points[vert[2]]

    area = abs(x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2)) / 2
    logger.debug(f"Triangle {index_tri} area: {area}")

    return area


def dist(p1: np.ndarray, p2: np.ndarray) -> float:
    return (float(p1[0]) - float(p2[0])) ** 2 + (float(p1[1]) - float(p2[1])) ** 2


def get_max_length_2(index_tri, tri: Delaunay, points: np.ndarray) -> float:
    if index_tri < 0 or index_tri >= len(tri.simplices):
        logger.warning(f"Invalid triangle index: {index_tri}")
        return 0.0

    vert = tri.simplices[index_tri]

    p1 = points[vert[0]]
    p2 = points[vert[1]]
    p3 = points[vert[2]]

    d1 = dist(p1, p2)
    d2 = dist(p1, p3)
    d3 = dist(p2, p3)

    return np.max([d1, d2, d3])


@Timer()
def region_growing(
    matrix: np.ndarray,
    color: tuple[int, int, int],
    tri: Delaunay,
    points: np.ndarray,
    threshold: float | int,
    mouse_point: np.ndarray,
) -> None:
    logger.debug("🏁 Starting the region growing")
    triangle_id = tri.find_simplex(mouse_point)

    if triangle_id == -1:
        logger.warning("Clicked point is outside the triangulation")
        return

    to_see = deque()
    seen_triangle = {int(triangle_id)}
    to_see.append(int(triangle_id))

    sizes = []

    while len(to_see) != 0:
        current = to_see.popleft()
        seen_triangle.add(int(current))
        neighbors = tri.neighbors[current]

        vert = tri.simplices[current]
        fill_triangle(matrix=matrix, vertices=vert, points=points, color=color)

        for neighbor_idx in neighbors:
            if neighbor_idx == -1:
                logger.warning("No neighboor for this triangle")
                continue
            if (neighbor_idx not in seen_triangle) and (neighbor_idx not in to_see):
                size = get_max_length_2(neighbor_idx, tri=tri, points=points)
                sizes.append(size)
                if size >= threshold**2:
                    to_see.append(neighbor_idx)

        logger.trace(f"Processed triangle {current} with neighbors: {neighbors}")
    logger.info(f"Mean: {np.mean(sizes)}, Max: {np.max(sizes)}, Min: {np.min(sizes)}")
