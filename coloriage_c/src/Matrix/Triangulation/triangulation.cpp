#include "Matrix/Triangulation/triangulation.hpp"

// Create the Delaunay triangulation from a matrix that is only 255 or 0
// take vertices as black points and return a Delaunay triangulation
Delaunay triangulation_delaunay(const Mat& matrix) {
    spdlog::info("Starting Delaunay triangulation");
    
    if (matrix.empty()) {
        spdlog::error("Input matrix is empty");
        return Delaunay(); // Return empty triangulation
    }
    
    // Apply threshold to ensure binary image (0 or 255)
    Mat binary_matrix;
    threshold(matrix, binary_matrix, (MIN_SCALE_COLOR + MAX_SCALE_COLOR) >> 1, MAX_SCALE_COLOR, THRESH_BINARY);
    
    // Extract black points (value 0) as vertices for triangulation
    vector<CGALPoint> points;
    
    
    // Find black pixels and add them as points
    for (int y = 0; y < binary_matrix.rows; y++) {
        for (int x = 0; x < binary_matrix.cols; x++) {
            if (binary_matrix.at<uchar>(y, x) == 0) { // Black pixel
                points.push_back(CGALPoint(x, y));
            }
        }
    }
    
    spdlog::info("Found {} points for triangulation", points.size());
    
    if (points.size() < 3) {
        spdlog::warn("Not enough points for triangulation, adding random points");
        // Add some random points if we don't have enough
        random_device rd;
        mt19937 gen(rd());
        uniform_int_distribution<> dis_x(0, binary_matrix.cols - 1);
        uniform_int_distribution<> dis_y(0, binary_matrix.rows - 1);
        
        while (points.size() < 10) {
            points.push_back(CGALPoint(dis_x(gen), dis_y(gen)));
        }
    }
    
    // Create Delaunay triangulation
    Delaunay dt;
    dt.insert(points.begin(), points.end());
    
    spdlog::info("Triangulation created with {} vertices and {} faces", 
                 dt.number_of_vertices(), dt.number_of_faces());
    
    return dt;
}

// Helper function to render the triangulation as an image
Mat render_triangulation(const Delaunay& dt, const Mat& original_matrix) {
    spdlog::info("Rendering Delaunay triangulation");
    
    if (original_matrix.empty()) {
        spdlog::error("Original matrix is empty");
        return Mat();
    }
    
    // Create output image (colored version of the input)
    Mat result;
    if (original_matrix.channels() == 3) {
        result = original_matrix.clone();
    } else {
        cvtColor(original_matrix, result, COLOR_GRAY2BGR);
    }
    
    // Draw triangulation edges
    for (Finite_faces_iterator fit = dt.finite_faces_begin(); 
         fit != dt.finite_faces_end(); ++fit) {
        
        // Get the three vertices of the triangle
        CGALPoint p1 = fit->vertex(0)->point();
        CGALPoint p2 = fit->vertex(1)->point();
        CGALPoint p3 = fit->vertex(2)->point();
        
        // Convert CGAL points to OpenCV points
        cv::Point cv_p1(static_cast<int>(p1.x()), static_cast<int>(p1.y()));
        cv::Point cv_p2(static_cast<int>(p2.x()), static_cast<int>(p2.y()));
        cv::Point cv_p3(static_cast<int>(p3.x()), static_cast<int>(p3.y()));
        
        // Draw triangle edges
        line(result, cv_p1, cv_p2, Scalar(MIN_SCALE_COLOR, MAX_SCALE_COLOR, MIN_SCALE_COLOR), 1, LINE_AA);
        line(result, cv_p2, cv_p3, Scalar(MIN_SCALE_COLOR, MAX_SCALE_COLOR, MIN_SCALE_COLOR), 1, LINE_AA);
        line(result, cv_p3, cv_p1, Scalar(MIN_SCALE_COLOR, MAX_SCALE_COLOR, MIN_SCALE_COLOR), 1, LINE_AA);
    }
    
    // Draw vertices as red circles
    for (Finite_vertices_iterator vit = dt.finite_vertices_begin(); 
         vit != dt.finite_vertices_end(); ++vit) {
        CGALPoint p = vit->point();
        cv::Point cv_p(static_cast<int>(p.x()), static_cast<int>(p.y()));
        circle(result, cv_p, 2, Scalar(MIN_SCALE_COLOR, MIN_SCALE_COLOR, MAX_SCALE_COLOR), -1); // Red vertices
    }
    
    spdlog::info("Triangulation visualization completed");
    return result;
}

vector<CGALPoint> get_vertices(const Delaunay& dt) {
    vector<CGALPoint> vertices;
    for (Finite_vertices_iterator vit = dt.finite_vertices_begin(); 
         vit != dt.finite_vertices_end(); ++vit) {
        vertices.push_back(vit->point());
    }
    return vertices;
}

vector<array<CGALPoint, 3>> get_triangles(const Delaunay& dt) {
    vector<array<CGALPoint, 3>> triangles;
    for (Finite_faces_iterator fit = dt.finite_faces_begin(); 
         fit != dt.finite_faces_end(); ++fit) {
        array<CGALPoint, 3> triangle = {
            fit->vertex(0)->point(),
            fit->vertex(1)->point(),
            fit->vertex(2)->point()
        };
        triangles.push_back(triangle);
    }
    return triangles;
}
