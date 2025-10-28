#include "spdlog/spdlog.h"
#include <opencv2/opencv.hpp>
#include <iostream>

using namespace cv;
using namespace spdlog;
using namespace std;

Mat filter_matrix(const Mat& matrix) {
    int n_rows = matrix.rows;
    int n_cols = matrix.cols;
    Mat filtered_matrix = Mat::zeros(n_rows, n_cols, CV_8UC1);
    for(int l = 0; l < n_rows; l++){
        for (int c = 0; c < n_cols; c++){
            Vec3b pixel = matrix.at<Vec3b>(l,c);
            int mean = (pixel[0] + pixel[1] + pixel[2]) / 3; 
            if (mean > 127){
                filtered_matrix.at<uchar>(l,c) = 255;
            }
            else{
                filtered_matrix.at<uchar>(l,c) = 0;
            }
        }
    }
    return filtered_matrix;
}