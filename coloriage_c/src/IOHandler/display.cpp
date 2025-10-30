#include "IOHandler/display.hpp"
#include "Matrix/operations.hpp"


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

    destroyWindow(win_name);
}



bool isInside(CGALPoint p1, CGALPoint p2, CGALPoint p3, CGALPoint expectedPoint){
    double x1 = p1.x(); double y1 = p1.y();
    double x2 = p2.x(); double y2 = p2.y();
    double x3 = p3.x(); double y3 = p3.y();
    double x_exp = expectedPoint.x(); double y_exp = expectedPoint.y();
    
    double denominator = ((y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3));
    if (std::abs(denominator) < 1e-10) return false;
    
    double a = ((y2 - y3) * (x_exp - x3) + (x3 - x2) * (y_exp - y3)) / denominator;
    double b = ((y3 - y1) * (x_exp - x3) + (x1 - x3) * (y_exp - y3)) / denominator;
    double c = 1 - a - b;

    return (a >= 0 && b >= 0 && c >= 0);
}

void draw_matrix_full_triangle(Mat& image, Face_handle fit) {
    if (image.channels() != 3){
        cvtColor(image, image, COLOR_GRAY2BGR);
    }

    // Get the three vertices of the triangle
    CGALPoint p1 = fit->vertex(0)->point();
    CGALPoint p2 = fit->vertex(1)->point();
    CGALPoint p3 = fit->vertex(2)->point();

    // Convert CGAL points to OpenCV points
    cv::Point cv_p1(static_cast<int>(p1.x()), static_cast<int>(p1.y()));
    cv::Point cv_p2(static_cast<int>(p2.x()), static_cast<int>(p2.y()));
    cv::Point cv_p3(static_cast<int>(p3.x()), static_cast<int>(p3.y()));

    // Fill the triangle with a semi-transparent color
    std::vector<cv::Point> fillContAll;
    fillContAll.push_back(cv_p1);
    fillContAll.push_back(cv_p2);
    fillContAll.push_back(cv_p3);
    
    // Create a filled triangle with a distinct color
    cv::fillPoly(image, fillContAll, cv::Scalar(0, 128, 255)); // Orange color
    
    spdlog::info("Triangle filled and displayed");
}

void draw_matrix_triangle(Mat& image, Finite_faces_iterator fit, const string& win_name) {
    Mat result;
    if (image.channels() == 3)
        result = image.clone();
    else
        cvtColor(image, result, COLOR_GRAY2BGR);

    // Get the three vertices of the triangle
    CGALPoint p1 = fit->vertex(0)->point();
    CGALPoint p2 = fit->vertex(1)->point();
    CGALPoint p3 = fit->vertex(2)->point();

    // Convert CGAL points to OpenCV points
    cv::Point cv_p1(static_cast<int>(p1.x()), static_cast<int>(p1.y()));
    cv::Point cv_p2(static_cast<int>(p2.x()), static_cast<int>(p2.y()));
    cv::Point cv_p3(static_cast<int>(p3.x()), static_cast<int>(p3.y()));

    // Draw triangle edges with thicker lines for better visibility
    line(result, cv_p1, cv_p2, Scalar(0, 255, 0), 2, LINE_AA); // Green edges
    line(result, cv_p2, cv_p3, Scalar(0, 255, 0), 2, LINE_AA);
    line(result, cv_p3, cv_p1, Scalar(0, 255, 0), 2, LINE_AA);

    // Update the image
    image = result.clone();

    // Refresh the display
    imshow(win_name, image);
    
    spdlog::info("Triangle outline highlighted");
}

float max_length(const Finite_faces_iterator& fit) {
    CGALPoint p1 = fit->vertex(0)->point();
    CGALPoint p2 = fit->vertex(1)->point();
    CGALPoint p3 = fit->vertex(2)->point();

    float d1 = dist_2(p1, p2);
    float d2 = dist_2(p1, p3);
    float d3 = dist_2(p2, p3);

    return std::max({d1, d2, d3});
}

static void onMouse(int event, int x, int y, int flags, void* userdata) {
    Delaunay_Matrix* dm = static_cast<Delaunay_Matrix*>(userdata);
    int key = dm->key;
    cout << key << endl;
    if (key == 'd'){
        spdlog::info("Double-click detected at ({}, {}), starting region growing", x, y);
        region_growing(x, y, userdata, 7.0);
        dm->key = 0;
        return;
    }

    spdlog::debug("Mouse click at position: ({}, {})", x, y);

    CGALPoint mousePoint(x, y);

    bool found_triangle = false;

    for (Finite_faces_iterator fit = dm->triangulation.finite_faces_begin();
            fit != dm->triangulation.finite_faces_end(); ++fit) {

        CGALPoint p1 = fit->vertex(0)->point();
        CGALPoint p2 = fit->vertex(1)->point();
        CGALPoint p3 = fit->vertex(2)->point();

        if (isInside(p1, p2, p3, mousePoint)) {
            spdlog::info("Triangle found at click position");
            Mat img = dm->image.clone();
            draw_matrix_triangle(img, fit, dm->win_name);
            found_triangle = true;
            break;
        }
    }

    if (!found_triangle){
        spdlog::warn("Click is outside of the triangulation");
    }
    
}

void display_image_triangle(const Delaunay& triangulation, const Mat& image, const string& win_name){
    static Delaunay_Matrix dm;
    dm.image = image.clone(); 
    dm.triangulation = triangulation;
    dm.win_name = win_name;
    dm.key = 0; // initially no key pressed

    namedWindow(win_name, WINDOW_AUTOSIZE);
    setMouseCallback(win_name, onMouse, &dm);
    imshow(win_name, image);

    while (true) {
        int key = waitKey(20);
        if (key == 27 || key == 'q') break;

        // Store 'd' key state in dm
        if (key == 'd' || key == 0) {
            dm.key = key;
        }
    }

    destroyWindow(win_name);
}