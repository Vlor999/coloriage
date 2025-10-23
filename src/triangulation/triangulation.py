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
    points = extract_points(raw_matrix) # Only keeping points color 
    tri = scipy.spatial.Delaunay(points)
    return tri, points


def display_triangulation(points, tri):
    plt.triplot(points[:, 0], points[:, 1], tri.simplices)
    plt.plot(points[:, 0], points[:, 1], "o")
    plt.show()


def main():
    matricies = get_matrices(None)
    filtered_matricies = filter_matricies(matricies=matricies) # convert to grey scale, then either push value to 0 or 255
    if filtered_matricies is not None:
        for mat in filtered_matricies:
            tri, points = triangulation(mat)
            display_triangulation(tri=tri, points=points)


if __name__ == "__main__":
    main()
