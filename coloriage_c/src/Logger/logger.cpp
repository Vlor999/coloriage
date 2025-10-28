#include "logger/logger.hpp"
#include "spdlog/spdlog.h"
#include "spdlog/sinks/basic_file_sink.h"
#include "spdlog/sinks/stdout_color_sinks.h"
#include <iostream>
#include <vector>

using namespace std;

void logfile(const string& filename)
{
    try 
    {
        string log_file = "../logs/" + filename + ".log";
        
        // Create console sink
        auto console_sink = std::make_shared<spdlog::sinks::stdout_color_sink_mt>();
        console_sink->set_level(spdlog::level::debug);
        
        // Create file sink
        auto file_sink = std::make_shared<spdlog::sinks::basic_file_sink_mt>(log_file, true);
        file_sink->set_level(spdlog::level::debug);
        
        // Create logger with multiple sinks
        std::vector<spdlog::sink_ptr> sinks{console_sink, file_sink};
        auto logger = std::make_shared<spdlog::logger>("Color_logger", sinks.begin(), sinks.end());
        logger->set_level(spdlog::level::debug);
        
        // Set as default logger
        spdlog::set_default_logger(logger);
        spdlog::info("Logger initialized with filename: {} (console + file output)", filename);
    }
    catch (const spdlog::spdlog_ex &ex)
    {
        cout << "Log init failed: " << ex.what() << endl;
    }
    return;
}

void init_logger(){
    logfile("color");
    spdlog::set_level(spdlog::level::debug);
}