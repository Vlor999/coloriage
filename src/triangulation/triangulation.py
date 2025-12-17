from scipy.spatial import Delaunay
import numpy as np
from src.IOHandler.reader import get_matrices, filter_matricies
from loguru import logger
from src.Timer.Timer import Timer
import matplotlib.pyplot as plt
from multiprocessing import Pool
from src.params import NUMBER_MAX_THREADS


@Timer()
def extract_points(raw_matrix: np.ndarray, color_point: int = 0) -> np.ndarray:
    logger.debug("Starting to extract interesting points")
    nl, nc = raw_matrix.shape

    raw_matrix[0,0] = color_point
    raw_matrix[nl - 1,0] = color_point
    raw_matrix[0,nc-1] = color_point
    raw_matrix[nl-1,nc-1] = color_point

    points = np.argwhere(raw_matrix == color_point)

    length = len(points)

    logger.debug(f"Extracted values: {length}/{nl * nc}")

    return points.astype(np.uint64)


@Timer(level="SUCCESS")
def triangulation(raw_matrix: np.ndarray) -> tuple[Delaunay, np.ndarray]:
    points = extract_points(raw_matrix)
    tri = Delaunay(points)
    return tri, points


def get_points_from_position(
    x: int, y: int, points: np.ndarray, triangles: Delaunay
) -> tuple[tuple[int, int], tuple[int, int], tuple[int, int]] | None:
    mouse_point = np.array([y, x])
    triangle_index = triangles.find_simplex(mouse_point)
    if triangle_index < 0:
        return None

    triangle_vertices = triangles.simplices[triangle_index]
    p1 = tuple(points[triangle_vertices[0]][::-1])
    p2 = tuple(points[triangle_vertices[1]][::-1])
    p3 = tuple(points[triangle_vertices[2]][::-1])

    return (p1, p2, p3)


def display_triangulation(points: np.ndarray, tri: Delaunay) -> None:
    plt.triplot(points[:, 0], points[:, 1], tri.simplices)
    plt.plot(points[:, 0], points[:, 1])
    plt.show()


@Timer(level="SUCCESS")
def triangulation_threads(filtered_matricies) -> list[tuple]:
    with Pool(min(NUMBER_MAX_THREADS, len(filtered_matricies))) as p:
        results = p.map(triangulation, filtered_matricies)

    results_tri_points = [(result[0], result[1]) for result in results]
    return results_tri_points


def main():
    matricies = get_matrices(None)
    filtered_matricies = filter_matricies(matricies=matricies)
    if filtered_matricies is None:
        return

    results_tri_points = triangulation_threads(filtered_matricies=filtered_matricies)

    for i in range(len(results_tri_points)):
        tri = results_tri_points[i][0]
        points = results_tri_points[i][1]
        display_triangulation(tri=tri, points=points)


if __name__ == "__main__":
    main()
