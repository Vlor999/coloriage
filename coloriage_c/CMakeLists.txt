cmake_minimum_required(VERSION 3.23)

project(ColoringSpaces LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# ---- Find OpenCV ----
find_package(OpenCV REQUIRED)
find_package(spdlog REQUIRED)

# ---- Automatically gather all source files in src/ ----
file(GLOB_RECURSE PROJECT_SOURCES CONFIGURE_DEPENDS
    ${CMAKE_SOURCE_DIR}/src/*.cpp
)

# ---- Define the executable ----
add_executable(Color ${PROJECT_SOURCES})
# ---- Include directories ----
target_include_directories(Color
PRIVATE
${CMAKE_SOURCE_DIR}/include
${OpenCV_INCLUDE_DIRS}
)

# ---- Link libraries ----
target_link_libraries(Color
    PRIVATE
        ${OpenCV_LIBS}
    PRIVATE 
        spdlog::spdlog $<$<BOOL:${MINGW}>:ws2_32>
)

# ---- Optional: export compile commands for IDEs ----
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
