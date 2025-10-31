#ifndef DISPLAY_HPP
#define DISPLAY_HPP

#include <CGAL/Exact_predicates_inexact_constructions_kernel.h>
#include <CGAL/Delaunay_triangulation_2.h>
#include <opencv2/opencv.hpp>
#include <string>
#include <vector>
#include <iostream>
#include <algorithm>
#include "spdlog/spdlog.h"

typedef CGAL::Exact_predicates_inexact_constructions_kernel K;
typedef CGAL::Delaunay_triangulation_2<K>      Delaunay;
typedef Delaunay::Vertex_handle                Vertex_handle;
typedef Delaunay::Point                        CGALPoint;
typedef Delaunay::Finite_vertices_iterator     Finite_vertices_iterator;
typedef Delaunay::Finite_faces_iterator        Finite_faces_iterator;
typedef Delaunay::Face_handle                  Face_handle;

using namespace cv;
using namespace std;
using namespace spdlog;

constexpr int MIN_SCALE_COLOR = 0;
constexpr int MAX_SCALE_COLOR = 255;
constexpr float THRESHOLD = 7.0;

struct ColorData {
    Mat mat;
    string window_name;
    int r = 0, g = 0, b = 0;
};

class Delaunay_Matrix{
    public:
        Mat image;
        Delaunay triangulation;
        string win_name;
        Scalar color;
};

Mat get_image_from_filename(const string& filename, const string& win_name);
void display_image_mat(const Mat& image, const string& win_name);
bool isInside(CGALPoint p1, CGALPoint p2, CGALPoint p3, CGALPoint expectedPoint);
void draw_matrix_full_triangle(Delaunay_Matrix* dm, Face_handle fit);
void draw_matrix_triangle(Delaunay_Matrix* dm, Finite_faces_iterator fit);
bool display_image_triangle(const Delaunay& triangulation, const Mat& image, const string& win_name);
float dist_2(const CGALPoint& p1, const CGALPoint& p2);
float max_length(const Finite_faces_iterator& fit);
void color_selector(Delaunay_Matrix* dm, string win_name);
void on_trackbar(int, void* userdata);

#endif // DISPLAY_HPP