#include "spdlog/spdlog.h"
#include "spdlog/sinks/basic_file_sink.h"
#include <string>
#include <iostream>

using namespace std;
using namespace spdlog;

void logfile(const string& filename);

void init_logger();
