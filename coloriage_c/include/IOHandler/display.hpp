#include <opencv2/opencv.hpp>
#include <string>

using namespace cv;
using namespace std;

Mat get_image_from_filename(const string& filename, const string& win_name);
void display_image_mat(const Mat& image, const string& win_name);