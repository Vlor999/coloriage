import numpy as np
import cv2 as cv
from src.params import EXIT, STAY, MIN_SCALE_COLOR, MAX_SCALE_COLOR, EXIT_SUCCESS
from loguru import logger
from typing import Any
import sys


def on_change(val):
    pass


def ask_color() -> None | tuple[int, int, int]:
    color = None
    color_window_name = "Color selector"
    mat = np.zeros((300, 300, 3), dtype=np.uint8)
    cv.namedWindow(color_window_name)

    cv.createTrackbar(
        "Red", color_window_name, MIN_SCALE_COLOR, MAX_SCALE_COLOR, on_change
    )
    cv.createTrackbar(
        "Green", color_window_name, MIN_SCALE_COLOR, MAX_SCALE_COLOR, on_change
    )
    cv.createTrackbar(
        "Blue", color_window_name, MIN_SCALE_COLOR, MAX_SCALE_COLOR, on_change
    )

    while True:
        r = cv.getTrackbarPos("Red", color_window_name)
        g = cv.getTrackbarPos("Green", color_window_name)
        b = cv.getTrackbarPos("Blue", color_window_name)

        # Fill the matrix with BGR color (OpenCV uses BGR)
        mat[:, :] = [b, g, r]

        # Add text with proper positioning
        font = cv.FONT_HERSHEY_COMPLEX_SMALL
        avg = (b + g + r) / 3
        col = 0 if avg > 127 else MAX_SCALE_COLOR
        text_color = (col, col, col)
        cv.putText(mat, f"RGB: {r}, {g}, {b}", (10, 30), font, 0.7, text_color, 2)

        cv.imshow(color_window_name, mat)

        key = cv.waitKey(20) & 0xFF
        if key == 27 or key == ord("q"):
            logger.info("ESC/q pressed, closing color selector.")
            break
        if key == 13:
            logger.success(f"Color selected: RGB({r}, {g}, {b}) -> BGR({b}, {g}, {r})")
            color = (b, g, r)  # Convert to BGR format for OpenCV
            break

    cv.destroyWindow(color_window_name)
    return color


def keyboard_handler(delay: int = 20) -> tuple[int, Any]:
    key = cv.waitKey(delay) & 0xFF
    data = {}
    if key == 27:
        logger.success("Exiting")
        sys.exit(EXIT_SUCCESS)
    if key == ord("q"):
        logger.info("ESC/q pressed, closing window.")
        return EXIT, data
    if key == ord("c"):
        logger.info("c pressed, selecting colors")
        color = ask_color()
        data["color"] = color
    return STAY, data


def main():
    win = "test"
    cv.namedWindow(win)
    while True:
        exit, args = keyboard_handler()
        if exit == EXIT:
            break
    cv.destroyAllWindows()


if __name__ == "__main__":
    main()
