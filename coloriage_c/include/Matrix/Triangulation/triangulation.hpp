#ifndef TRIANGULATION_HPP
#define TRIANGULATION_HPP
#pragma once

#include <CGAL/Exact_predicates_inexact_constructions_kernel.h>
#include <CGAL/Delaunay_triangulation_2.h>
#include <opencv2/opencv.hpp>
#include <iostream>
#include <vector>
#include <array>
#include <random>
#include "spdlog/spdlog.h"
#include "IOHandler/display.hpp"

using namespace cv;
using namespace std;
using namespace spdlog;

// ----- CGAL type aliases -----
typedef CGAL::Exact_predicates_inexact_constructions_kernel K;
typedef CGAL::Delaunay_triangulation_2<K> Delaunay;
typedef Delaunay::Vertex_handle           Vertex_handle;
typedef Delaunay::Point                   CGALPoint;
typedef Delaunay::Finite_vertices_iterator Finite_vertices_iterator;
typedef Delaunay::Finite_faces_iterator   Finite_faces_iterator;
typedef Delaunay::Face_handle             Face_handle;

// ----- Custom collections -----
typedef std::vector<Vertex_handle>        Finite_vertex_handles;
typedef Finite_vertex_handles::iterator   Finite_vertex_handles_iterator;

// ----- Function declarations -----
Delaunay triangulation_delaunay(const Mat& matrix);
Mat render_triangulation(const Delaunay& dt, const Mat& original_matrix);
vector<CGALPoint> get_vertices(const Delaunay& dt);
vector<array<CGALPoint, 3>> get_triangles(const Delaunay& dt);

#endif // TRIANGULATION_HPP
