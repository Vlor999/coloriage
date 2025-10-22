import cv2 as cv
from loguru import logger
from src.IOHandler.reader import get_matrices, find_all_files
import numpy as np
import sys

def display(win_name:str, matrix: np.ndarray) -> None:
    logger.debug(f"Windows: {win_name}")
    cv.imshow(win_name, matrix)
    cv.waitKey(0)
    cv.destroyAllWindows()

def main():
    files = find_all_files()
    matrices = get_matrices(files=files)
    if matrices is None:
        sys.exit(0)
    for mat in matrices:
        display("Window", mat)
        

if __name__ == "__main__":
    main()