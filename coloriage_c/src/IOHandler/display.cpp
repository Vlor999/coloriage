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

void draw_matrix_full_triangle(Delaunay_Matrix* dm, Face_handle fit) {
    Mat image = dm->image;
    Scalar selected_color = dm->color;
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
    cv::fillPoly(image, fillContAll, selected_color);
    dm->image = image;
    
    spdlog::trace("Triangle filled and displayed");
}

void draw_matrix_triangle(Delaunay_Matrix* dm, Finite_faces_iterator fit) {
    Mat image = dm->image.clone();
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
    line(result, cv_p1, cv_p2, dm->color, 2, LINE_AA);
    line(result, cv_p2, cv_p3, dm->color, 2, LINE_AA);
    line(result, cv_p3, cv_p1, dm->color, 2, LINE_AA);

    // Refresh the display
    imshow(dm->win_name, result);
    
    spdlog::trace("Triangle outline highlighted");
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
    trace("Current event: {}", event);

    if (event == EVENT_LBUTTONDOWN || event == EVENT_LBUTTONDOWN){
        spdlog::info("Click detected at ({}, {}), starting region growing", x, y);
        region_growing(x, y, userdata, THRESHOLD);
        return;
    }

    CGALPoint mousePoint(x, y);
    bool found_triangle = false;

    for (Finite_faces_iterator fit = dm->triangulation.finite_faces_begin();
            fit != dm->triangulation.finite_faces_end(); ++fit) {

        CGALPoint p1 = fit->vertex(0)->point();
        CGALPoint p2 = fit->vertex(1)->point();
        CGALPoint p3 = fit->vertex(2)->point();

        if (isInside(p1, p2, p3, mousePoint)) {
            spdlog::trace("Triangle found at click position");
            draw_matrix_triangle(dm, fit);
            found_triangle = true;
            break;
        }
    }

    if (!found_triangle){
        spdlog::info("Mouse is outside of the triangulation");
    }
    
}

void on_trackbar(int, void* userdata) {
    ColorData* data = static_cast<ColorData*>(userdata);
    int r = getTrackbarPos("Red", data->window_name);
    int g = getTrackbarPos("Green", data->window_name);
    int b = getTrackbarPos("Blue", data->window_name);

    data->r = r;
    data->g = g;
    data->b = b;

    // Fill background
    data->mat.setTo(Scalar(b, g, r));

    // Choose text color for contrast
    int avg = (r + g + b) / 3;
    Scalar text_color = (avg > (MIN_SCALE_COLOR + MAX_SCALE_COLOR) >> 1) ? Scalar(MIN_SCALE_COLOR, MIN_SCALE_COLOR, MIN_SCALE_COLOR) : Scalar(MAX_SCALE_COLOR, MAX_SCALE_COLOR, MAX_SCALE_COLOR);

    putText(data->mat, cv::format("RGB: (%d, %d, %d)", data->r, data->g, data->b),
            Point(10, 30), FONT_HERSHEY_COMPLEX_SMALL, 0.7, text_color, 2);

    imshow(data->window_name, data->mat);
}


void color_selector(Delaunay_Matrix* dm, string win_name){
    ColorData data;
    data.window_name = win_name;
    data.mat = Mat::zeros(300, 300, CV_8UC3);

    namedWindow(win_name, WINDOW_AUTOSIZE);

    createTrackbar("Red",   win_name, nullptr, MAX_SCALE_COLOR, on_trackbar, &data);
    createTrackbar("Green", win_name, nullptr, MAX_SCALE_COLOR, on_trackbar, &data);
    createTrackbar("Blue",  win_name, nullptr, MAX_SCALE_COLOR, on_trackbar, &data);

    // Initialize display once
    on_trackbar(0, &data);

    Scalar selected_color(0, 0, 0);

    while (true) {
        int key = waitKey(20) & 0xFF;
        if (key == 27 || key == 'q') {
            spdlog::warn("ESC/q pressed, closing color selector.");
            break;
        }
        if (key == 13) {  // Enter key
            selected_color = Scalar(data.b, data.g, data.r);
            spdlog::info("✅ Color selected: RGB({}, {}, {}) -> BGR({}, {}, {})",
                         data.r, data.g, data.b, data.b, data.g, data.r);
            break;
        }
    }

    destroyWindow(win_name);
    dm->color = Scalar(data.b, data.g, data.r);
}

bool display_image_triangle(const Delaunay& triangulation, const Mat& image, const string& win_name){
    static Delaunay_Matrix dm;
    dm.image = image.clone(); 
    dm.triangulation = triangulation;
    dm.win_name = win_name;
    dm.color = cv::Scalar(MIN_SCALE_COLOR, MIN_SCALE_COLOR, MAX_SCALE_COLOR);

    namedWindow(win_name, WINDOW_AUTOSIZE);
    setMouseCallback(win_name, onMouse, &dm);
    imshow(win_name, image);

    bool keep_showing = true;

    while (true) {
        int key = waitKey(20);
        if (key == 27) {
            return false;
        }
        if(key == 'q'){
            break;
        }
        if (key == 'c'){
            color_selector(&dm, "Color selector");
        }
    }

    destroyWindow(win_name);
    return true;
}