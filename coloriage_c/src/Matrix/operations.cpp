#include "Matrix/operations.hpp"
#include "IOHandler/display.hpp"


Mat filter_matrix(const Mat& matrix){
    int n_rows = matrix.rows;
    int n_cols = matrix.cols;
    int _stride = matrix.step;
    int channels = matrix.channels();
    Mat filtered_matrix = Mat::zeros(n_rows, n_cols, CV_8UC1);
    spdlog::debug("Shape of the current matrix : ({}, {}, {})", n_rows, n_cols, channels);
    for(int l = 0; l < n_rows; l++){
        for(int c = 0; c < n_cols; c++){
            Vec3b pixel = matrix.at<Vec3b>(l, c);
            int grey_val = (pixel[0] + pixel[1] + pixel[2]) / 3;
            // Set all three channels to the same grey value
            filtered_matrix.at<uchar>(l, c) = grey_val;
        }
    }
    return filtered_matrix;
}
float dist_2(const CGALPoint& p1, const CGALPoint& p2) {
    double dx = p1.x() - p2.x();
    double dy = p1.y() - p2.y();
    return static_cast<float>(dx * dx + dy * dy);
}

// -------------------- Maximum edge length of a triangle --------------------
float max_length(Face_handle fit) {
    CGALPoint p1 = fit->vertex(0)->point();
    CGALPoint p2 = fit->vertex(1)->point();
    CGALPoint p3 = fit->vertex(2)->point();

    float d1 = dist_2(p1, p2);
    float d2 = dist_2(p1, p3);
    float d3 = dist_2(p2, p3);

    return std::max({d1, d2, d3});
}

// -------------------- BFS to find all neighbors below threshold --------------------
vector<Face_handle> found_neighbors(Face_handle start, float threshold, const Delaunay& triangulation) {
    vector<Face_handle> neighbors;
    set<Face_handle> visited;
    queue<Face_handle> to_visit;

    to_visit.push(start);
    visited.insert(start);

    while (!to_visit.empty()) {
        Face_handle current = to_visit.front();
        to_visit.pop();

        neighbors.push_back(current);

        for (int i = 0; i < 3; ++i) {
            Face_handle neigh = current->neighbor(i);

            if (triangulation.is_infinite(neigh)) continue;
            if (visited.find(neigh) != visited.end()) continue;

            if (max_length(neigh) > threshold * threshold) {
                to_visit.push(neigh);
                visited.insert(neigh);
            }
        }
    }

    return neighbors;
}

// -------------------- Region growing from mouse click --------------------
void region_growing(const int x, const int y, void* userdata, float threshold) {
    Delaunay_Matrix* dm = static_cast<Delaunay_Matrix*>(userdata);
    CGALPoint mousePoint(x, y);

    Face_handle fit_handle = nullptr;
    bool found_triangle = false;

    // Find the triangle containing the click
    for (Finite_faces_iterator fit = dm->triangulation.finite_faces_begin();
         fit != dm->triangulation.finite_faces_end(); ++fit) {

        CGALPoint p1 = fit->vertex(0)->point();
        CGALPoint p2 = fit->vertex(1)->point();
        CGALPoint p3 = fit->vertex(2)->point();

        if (isInside(p1, p2, p3, mousePoint)) {
            spdlog::debug("Triangle found at click position ({}, {})", x, y);
            draw_matrix_full_triangle(dm->image, fit);
            fit_handle = fit; // store Face_handle for BFS
            found_triangle = true;
            break;
        }
    }

    if (!found_triangle) {
        spdlog::warn("Click at ({}, {}) is outside of the triangulation", x, y);
        return;
    }

    // Grow region and draw neighbors
    vector<Face_handle> neighbors_fit = found_neighbors(fit_handle, threshold, dm->triangulation);
    for (Face_handle neigh : neighbors_fit) {
        draw_matrix_full_triangle(dm->image, neigh);
    }
}