import scipy
import numpy as np
from src.IOHandler.reader import get_matrices, filter_matricies
from loguru import logger
from src.Timer.Timer import Timer
import matplotlib.pyplot as plt


@Timer()
def extract_points(raw_matrix: np.ndarray, color_point: int = 0) -> np.ndarray:
    logger.debug("Starting to extract interesting points")

    points = np.argwhere(raw_matrix == color_point)

    nl, nc = raw_matrix.shape
    length = len(points)

    logger.debug(f"Extracted values: {length}/{nl * nc}")

    return points.astype(np.uint64)


@Timer()
def triangulation(raw_matrix: np.ndarray):
    points = extract_points(raw_matrix)  # Only keeping points color
    tri = scipy.spatial.Delaunay(points)
    return tri, points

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

def largest_segment_triangle(matrix: np.ndarray) -> float:
    p1, p2, p3 = matrix
    l1 = np.linalg.norm(p1 - p2)
    l2 = np.linalg.norm(p1 - p3)
    l3 = np.linalg.norm(p2 - p3)
    max_size = np.max([l1, l2, l3]).__float__()
    return max_size

def get_neighbor_triangles(tri, triangle_index: int) -> list[int]:
    """Get all neighbor triangles of a given triangle"""
    neighbors = []
    triangle_neighbors = tri.neighbors[triangle_index]
    
    for neighbor_idx in triangle_neighbors:
        if neighbor_idx != -1:  # -1 means no neighbor (boundary)
            neighbors.append(neighbor_idx)
    
    return neighbors

def display_triangulation(points, tri):
    plt.triplot(points[:, 0], points[:, 1], tri.simplices)
    plt.plot(points[:, 0], points[:, 1], "o")
    plt.show()


def main():
    matricies = get_matrices(None)
    filtered_matricies = filter_matricies(
        matricies=matricies
    )  # convert to grey scale, then either push value to 0 or 255
    if filtered_matricies is not None:
        for mat in filtered_matricies:
            tri, points = triangulation(mat)
            display_triangulation(tri=tri, points=points)


if __name__ == "__main__":
    main()
