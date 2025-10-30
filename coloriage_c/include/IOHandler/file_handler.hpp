#ifndef FILE_HANDLER_HPP
#define FILE_HANDLER_HPP

#include "spdlog/spdlog.h"
#include <vector>
#include <string>
#include <cstdlib>
#include <cstdio>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <array>

using namespace std;

vector<string> get_files();

#endif // FILE_HANDLER_HPP