cmake_minimum_required(VERSION 3.23)

project(ColoringSpaces LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)

# ---- Find OpenCV ----
find_package(OpenCV REQUIRED)
find_package(spdlog REQUIRED)
find_package(CGAL REQUIRED)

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
    CGAL::CGAL
)

if(APPLE)
    message(STATUS "Detected Apple Silicon – enabling ARM-specific optimizations.")
    target_compile_options(Color PRIVATE
        -O3 
        -ffast-math
        -funroll-loops
        -flto
        -march=armv8.6-a
        -mtune=apple-m4
        -fstrict-aliasing
        -ffast-math
        -fomit-frame-pointer
    )
    target_link_options(Color PRIVATE
        -flto
    )
endif()

# ---- Optional: export compile commands for IDEs ----
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
