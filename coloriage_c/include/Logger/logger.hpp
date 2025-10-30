#ifndef LOGGER_HPP
#define LOGGER_HPP

#include "spdlog/spdlog.h"
#include "spdlog/sinks/basic_file_sink.h"
#include "spdlog/sinks/stdout_color_sinks.h"
#include <iostream>
#include <vector>
#include <string>

using namespace std;
using namespace spdlog;

void logfile(const string& filename);

void init_logger();

#endif // LOGGER_HPP
