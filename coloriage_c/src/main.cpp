#include <iostream>
#include <opencv2/opencv.hpp>
#include <string>
#include "IOHandler/display.hpp"
#include "IOHandler/file_handler.hpp"
#include "Matrix/operations.hpp"
#include "Logger/logger.hpp"
#include "spdlog/spdlog.h"

using namespace cv;
using namespace std;
using namespace spdlog;


int main(int argc, char** argv) {
    init_logger();
    vector<string> files;
    if (argc != 2) {
        files = get_files();
        if (files.empty()){
            return EXIT_FAILURE;
        }
    }
    else{
        files.push_back(argv[1]);
    }

    for(string file: files){
        Mat matrix = display_image(file, "Display Image");
        Mat black_white_mat = filter_matrix(matrix);
        if (black_white_mat.empty()) {
            return EXIT_FAILURE;
        }
    }

    return EXIT_SUCCESS;
}
