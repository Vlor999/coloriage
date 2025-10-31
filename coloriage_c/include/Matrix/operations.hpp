#ifndef OPERATIONS_HPP
#define OPERATIONS_HPP

#include <CGAL/Exact_predicates_inexact_constructions_kernel.h>
#include <CGAL/Delaunay_triangulation_2.h>
#include <opencv2/opencv.hpp>
#include <iostream>
#include <vector>
#include <queue>
#include <set>
#include "spdlog/spdlog.h"
#include "Logger/logger.hpp"
#include "IOHandler/display.hpp"

using namespace cv;
using namespace spdlog;
using namespace std;

typedef CGAL::Exact_predicates_inexact_constructions_kernel K;
typedef CGAL::Delaunay_triangulation_2<K>      Delaunay;
typedef Delaunay::Vertex_handle                Vertex_handle;
typedef Delaunay::Point                        CGALPoint;
typedef Delaunay::Finite_vertices_iterator     Finite_vertices_iterator;
typedef Delaunay::Finite_faces_iterator        Finite_faces_iterator;
typedef Delaunay::Face_handle                  Face_handle;

Mat filter_matrix(const Mat& matrix);
vector<Face_handle> found_neighbors(Face_handle start, float threshold, const Delaunay& triangulation);
void region_growing(const int x, const int y, void* userdata, float threshold);

#endif // OPERATIONS_HPP