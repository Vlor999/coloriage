#include <cstdlib>
#include <cstdio>
#include <string>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <array>
#include <vector>
#include "spdlog/spdlog.h"

using namespace std;

vector<string> exec(const char* cmd) {
    array<char, 128> buffer;
    vector<string> result;
    unique_ptr<FILE, decltype(&pclose)> pipe(popen(cmd, "r"), pclose);
    if (!pipe) {
        throw runtime_error("popen() failed!");
    }
    
    while (fgets(buffer.data(), static_cast<int>(buffer.size()), pipe.get()) != nullptr) {
        string line(buffer.data());
        // Remove trailing newline
        if (!line.empty() && line.back() == '\n') {
            line.pop_back();
        }
        if (!line.empty()) {
            result.push_back(line);
            spdlog::debug("Found file: {}", line);
        }
    }
    return result;
}

vector<string> get_files(){
    vector<string> output = exec("ls ../../data/SketchesColoriage/*.png 2>/dev/null || echo 'No files found'");
    return output;
}