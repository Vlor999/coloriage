from typing import overload
from loguru import logger
from src.params import IMAGE_DIR
from subprocess import run
import numpy as np
import cv2 as cv

def find_all_files() -> list[str] | None:
    result = run(["ls", IMAGE_DIR], capture_output=True)
    if result.returncode != 0:
        logger.error(result.stderr)
        return None
    output_files = result.stdout.decode().split("\n")
    res = list(filter(lambda x: x != "", output_files))
    files = [IMAGE_DIR + "/" + filename for filename in res]
    return files

def get_matrix(filename: str) -> np.ndarray | None:
    im_frame = cv.imread(filename, flags=cv.IMREAD_GRAYSCALE)
    if im_frame is None:
        logger.warning(f"None matrix for file: {filename}")
        return None
    np_frame = np.array(im_frame)
    binary_frame = np.where(np_frame > 127, 255, 0).astype(np.uint8)
    return binary_frame

def get_matrices(files: list[str] | None) -> list[np.ndarray] | None:
    if files is None:
        files = find_all_files()
        matricies = get_matrices(files=files if files is not None else [])
        return matricies
    matrices = []
    for file in files:
        current_mat = get_matrix(file)
        if current_mat is None:
            continue
        matrices.append(current_mat)
    return matrices

def main():
    files = find_all_files()
    print(files)

if __name__ == "__main__":
    main()
