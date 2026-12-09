cmake_minimum_required(VERSION 3.20)
project(MobiCoreRecoveredRendering LANGUAGES CXX)

enable_testing()

add_library(mobicore_cut_frame_evidence STATIC CutFramePixels.cpp)
target_compile_features(mobicore_cut_frame_evidence PUBLIC cxx_std_20)

add_executable(cut_frame_pixels_test ../../tests/phase6/cut_frame_pixels.cpp)
target_link_libraries(cut_frame_pixels_test PRIVATE mobicore_cut_frame_evidence)
add_test(NAME cut_frame_pixels COMMAND cut_frame_pixels_test)

if(WIN32)
    add_library(mobicore_video_release_evidence STATIC VideoCanvasResourceRelease.cpp)
    target_compile_features(mobicore_video_release_evidence PUBLIC cxx_std_20)
    add_executable(video_resource_release_test ../../tests/phase6/video_resource_release.cpp)
    target_link_libraries(video_resource_release_test PRIVATE mobicore_video_release_evidence)
    add_test(NAME video_resource_release COMMAND video_resource_release_test)
endif()
