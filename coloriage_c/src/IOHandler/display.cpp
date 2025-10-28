#include <iostream>
#include <opencv2/opencv.hpp>
#include <string>
#include "spdlog/spdlog.h"

using namespace cv;
using namespace std;

Mat get_image_from_filename(const string& filename, const string& win_name) {
    Mat image = imread(filename, IMREAD_COLOR);

    if (image.empty()) {
        spdlog::error("❌ No image data found for file: {}", filename);
        return Mat();
    }
    return image;
}

void display_image_mat(const Mat& image, const string& win_name) {
    if (image.empty()) {
        spdlog::error("❌ No image data found for matrix");
        return;
    }

    spdlog::info("✅ Displaying processed matrix");

    namedWindow(win_name, WINDOW_AUTOSIZE);
    imshow(win_name, image);

    spdlog::info("Press ESC or 'q' to close the window.");

    while (true) {
        int key = waitKey(0);
        if (key == 27 || key == 'q') {
            break;
        }
    }

    destroyAllWindows();
}