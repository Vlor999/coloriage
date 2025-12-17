from loguru import logger
import numpy as np
from src.Timer.Timer import Timer
import cv2 as cv


@Timer()
def scale(matrix: np.ndarray, upscale_coef: float | int, dtype=None) -> np.ndarray:
    logger.debug(f"🏁 Starting upscaling by a factor: {upscale_coef}")

    mat_dtype = np.uint8 if dtype is None else dtype
    nl, nc, n_color = matrix.shape

    final_nl, final_nc = round(nl * upscale_coef), round(nc * upscale_coef)

    # Compute index maps
    l_idx = (np.arange(final_nl) / upscale_coef).astype(int)
    c_idx = (np.arange(final_nc) / upscale_coef).astype(int)

    # Clip indices to avoid overflow
    l_idx = np.clip(l_idx, 0, nl - 1)
    c_idx = np.clip(c_idx, 0, nc - 1)

    # Use broadcasting for fast indexing
    output_matrix = matrix[l_idx[:, None], c_idx[None, :]]
    nl_final, nc_final, _ = output_matrix.shape
    logger.success(
        f"Final image have the size: ({nl}, {nc}, {n_color}) -> ({nl_final}, {nc_final}, {n_color})"
    )
    return output_matrix.astype(mat_dtype)

@Timer()
def clean_and_sharpen(img):
    return img

def clean_matricies(matricies: list[np.ndarray]) -> list[np.ndarray]:
    return [clean_and_sharpen(mat) for mat in matricies]

