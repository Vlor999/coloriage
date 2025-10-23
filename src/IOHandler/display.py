import cv2 as cv
from loguru import logger
from src.IOHandler.reader import get_matrices
import numpy as np
import sys

def display(win_name:str, matrix: np.ndarray) -> None:
    logger.debug(f"Windows: {win_name}")
    cv.imshow(win_name, matrix)
    cv.waitKey(0)
    cv.destroyAllWindows()

def main():
    matrices = get_matrices(None)
    if matrices is None:
        sys.exit(0)
    count = 0
    for mat in matrices:
        display(f"Window - {count + 1}", mat)
        count += 1
        

if __name__ == "__main__":
    main()