import scipy
import numpy as np
from src.IOHandler.reader import get_matrices

def triangulation(matrix: np.ndarray):
    return scipy.spatial.Delaunay(matrix)


def main():
    matricies = get_matrices(None)
    if matricies is not None:
        for mat in matricies:
            print(triangulation(mat))


if __name__ == "__main__":
    main()