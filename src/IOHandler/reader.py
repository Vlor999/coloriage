from loguru import logger
from src.params import IMAGE_DIR
from subprocess import run
import numpy as np
import cv2 as cv
from src.Timer.Timer import Timer
from src.params import MIN_SCALE_COLOR, MAX_SCALE_COLOR


@Timer()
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
    im_frame = cv.imread(filename, flags=cv.IMREAD_COLOR_RGB)
    if im_frame is None:
        logger.warning(f"None matrix for file: {filename}")
        return None
    np_frame = np.array(im_frame)
    return np_frame


def get_matrices(files: list[str] | None = None) -> list[np.ndarray] | None:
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


@Timer()
def filter_matricies(
    matricies: list[np.ndarray] | None,
    threshold: float | int = 200,
    min: int = MIN_SCALE_COLOR,
    max: int = MAX_SCALE_COLOR,
) -> list[np.ndarray] | None:
    if matricies is None:
        return None
    filtered_mat = []
    for mat in matricies:
        gray_mat = cv.cvtColor(mat, cv.COLOR_RGB2GRAY)
        filtered_mat.append(np.where(gray_mat > threshold, max, min).astype(np.uint8))
    return filtered_mat


def main():
    mats = get_matrices()
    _ = filter_matricies(mats)


if __name__ == "__main__":
    main()
