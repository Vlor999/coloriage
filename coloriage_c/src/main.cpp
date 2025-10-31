#include "main.hpp"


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
        debug("File: {}", file);
        const Mat matrix = get_image_from_filename(file, "Original Image");
        if (matrix.empty()) {
            return EXIT_FAILURE;
        }
        
        Mat filtered_matrix = filter_matrix(matrix);
        if (filtered_matrix.empty()) {
            spdlog::error("Failed to filter matrix");
            return EXIT_FAILURE;
        }
        
        // display_image_mat(filtered_matrix, "Filtered Image");
        Delaunay triangulation =  triangulation_delaunay(filtered_matrix);
        int continue_display = display_image_triangle(triangulation, filtered_matrix, "Current triangle");
        if(!continue_display){
            return EXIT_SUCCESS;
        }
    }

    return EXIT_SUCCESS;
}
