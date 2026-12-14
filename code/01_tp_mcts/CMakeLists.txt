cmake_minimum_required(VERSION 3.21)

# Prefer a system compiler; requirements-build.txt supplies Zig when needed.
if(NOT CMAKE_CXX_COMPILER AND NOT CMAKE_TOOLCHAIN_FILE AND "$ENV{CXX}" STREQUAL "")
    find_program(TP_MCTS_SYSTEM_CXX NAMES c++ g++ clang++)
    if(NOT TP_MCTS_SYSTEM_CXX)
        set(CMAKE_TOOLCHAIN_FILE "${CMAKE_CURRENT_LIST_DIR}/cmake/zig-toolchain.cmake"
            CACHE FILEPATH "Portable C++ compiler")
    endif()
endif()

project(tp_mcts VERSION 1.0 LANGUAGES CXX)
# Require the same ISO C++ mode for the library, CLI and test translation units.
# GCC's default GNU dialect enables optional quadmath headers in Boost.
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

add_library(tp_mcts_runtime OBJECT
    src/core/model.cc
    src/core/stn.cc
    src/core/values.cc
    src/core/search.cc
    src/core/c_api.cc
    src/core/leaf_input.cc
    src/core/sapa_model_input.cc
    src/online/leaf_replay.cc
    src/online/online_model.cc
    src/online/online_search.cc
    src/online/online_protocol.cc
    src/diagnostics/paper_metrics.cc
    src/legacy_heuristics/til_relaxed.cc
    src/legacy_heuristics/deadline_heuristics.cc
    src/legacy_heuristics/optic_relaxed_plan.cc
    src/legacy_heuristics/temporal_landmark.cc
    src/legacy_heuristics/deadline_minus_slack.cc
)
target_include_directories(tp_mcts_runtime PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/include")
target_include_directories(tp_mcts_runtime SYSTEM PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/third_party/boost")
target_compile_features(tp_mcts_runtime PUBLIC cxx_std_17)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(tp_mcts_runtime PUBLIC -ffp-contract=off)
endif()

# main.cc includes the manager and its methods in one translation unit.
add_executable(tp_mcts src/main.cc)
target_link_libraries(tp_mcts PRIVATE tp_mcts_runtime)

# Library users get the same manager without the CLI's main function.
add_library(tp_mcts_core OBJECT EXCLUDE_FROM_ALL src/heuristic/heuristic.cc)
target_link_libraries(tp_mcts_core PUBLIC tp_mcts_runtime INTERFACE $<TARGET_OBJECTS:tp_mcts_runtime>)
install(TARGETS tp_mcts RUNTIME DESTINATION bin)

include(CTest)
if(BUILD_TESTING)
    add_executable(deadline_heuristics_test tests/cpp/deadline_heuristics.cc)
    target_link_libraries(deadline_heuristics_test PRIVATE tp_mcts_core)
    add_test(NAME deadline_heuristics COMMAND deadline_heuristics_test)
    add_executable(optic_relaxed_plan_test tests/cpp/optic_relaxed_plan.cc)
    target_link_libraries(optic_relaxed_plan_test PRIVATE tp_mcts_core)
    add_test(NAME optic_relaxed_plan COMMAND optic_relaxed_plan_test)
    add_executable(temporal_landmark_test tests/cpp/temporal_landmark.cc)
    target_link_libraries(temporal_landmark_test PRIVATE tp_mcts_core)
    add_test(NAME temporal_landmark COMMAND temporal_landmark_test)
    add_executable(stn_numeric_test tests/cpp/stn_numeric.cc)
    target_link_libraries(stn_numeric_test PRIVATE tp_mcts_core)
    add_test(NAME stn_numeric COMMAND stn_numeric_test)
    set_tests_properties(stn_numeric PROPERTIES TIMEOUT 5)
    add_executable(root_interval_conditional_test tests/cpp/root_interval_conditional.cc)
    target_link_libraries(root_interval_conditional_test PRIVATE tp_mcts_core)
    add_test(NAME root_interval_conditional COMMAND root_interval_conditional_test)
endif()
