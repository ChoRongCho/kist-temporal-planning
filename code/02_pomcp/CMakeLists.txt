cmake_minimum_required(VERSION 3.21)
project(pomcp_cpp VERSION 1.0 LANGUAGES CXX)
if(CMAKE_TOOLCHAIN_FILE MATCHES "zig-toolchain")
    set(CMAKE_AR "${CMAKE_CXX_COMPILER}")
endif()
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()
add_library(pomcp_core
    src/core/model.cc
    src/core/models.cc
    src/core/protocol.cc
    src/core/random.cc
    src/core/search.cc
    src/core/tree.cc
    src/envs/barman_env.cc
    src/envs/butler_env.cc
    src/envs/cafe_env.cc
    src/envs/common_env.cc
    src/envs/domain_env.cc
    src/envs/machine_shop_env.cc
    src/envs/prob_match_cellar_env.cc
    src/envs/tomato_env.cc
    src/temporal/counted_prior.cc
    src/temporal/ptrpg_stn.cc
    src/temporal/reachable_belief.cc
    src/temporal/temporal.cc
    src/temporal/temporal_belief.cc
    src/temporal/temporal_input.cc
    src/temporal/temporal_runner.cc
    src/temporal/tomato_rollout.cc
)
add_library(pomcp_temporal_components STATIC
    src/temporal_components/model.cc
    src/temporal_components/stn.cc
    src/temporal_components/heuristic.cc
    src/temporal_components/paper_metrics.cc
    src/temporal_components/sapa_rtpg.cc
    src/temporal_components/legacy/optic_relaxed_plan.cc
    src/temporal_components/legacy/temporal_landmark.cc
    src/temporal_components/legacy/deadline_heuristics.cc
    src/temporal_components/legacy/til_relaxed.cc
)
target_include_directories(pomcp_temporal_components PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/src/temporal_components")
target_include_directories(pomcp_temporal_components SYSTEM PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/third_party/boost")
target_compile_features(pomcp_temporal_components PUBLIC cxx_std_17)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(pomcp_temporal_components PRIVATE -ffp-contract=off)
endif()
target_link_libraries(pomcp_core PRIVATE pomcp_temporal_components)
target_include_directories(pomcp_core PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/include")
target_compile_features(pomcp_core PUBLIC cxx_std_17)
set_target_properties(pomcp_core PROPERTIES CXX_EXTENSIONS OFF)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(pomcp_core PRIVATE -ffp-contract=off -Wall -Wextra -Wpedantic)
endif()
add_executable(pomcp src/main.cc)
target_link_libraries(pomcp PRIVATE pomcp_core)
install(TARGETS pomcp pomcp_core pomcp_temporal_components RUNTIME DESTINATION bin ARCHIVE DESTINATION lib)
install(DIRECTORY include/pomcp DESTINATION include)
include(CTest)
if(BUILD_TESTING)
    add_executable(ptrpg_stn_test tests/test_ptrpg_stn.cc)
    target_link_libraries(ptrpg_stn_test PRIVATE pomcp_core)
    add_test(NAME ptrpg_stn COMMAND ptrpg_stn_test)
    set_tests_properties(ptrpg_stn PROPERTIES TIMEOUT 30)
    add_executable(counted_prior_test tests/test_counted_prior.cc)
    target_link_libraries(counted_prior_test PRIVATE pomcp_core)
    add_test(NAME counted_prior COMMAND counted_prior_test)
    set_tests_properties(counted_prior PROPERTIES TIMEOUT 15)
    add_executable(pomcp_test tests/test_core.cc)
    target_link_libraries(pomcp_test PRIVATE pomcp_core)
    add_test(NAME pomcp_core COMMAND pomcp_test)
    set_tests_properties(pomcp_core PROPERTIES TIMEOUT 10)
    add_executable(temporal_penalty_test tests/test_temporal_penalty.cc)
    target_link_libraries(temporal_penalty_test PRIVATE pomcp_core)
    add_test(NAME temporal_penalty COMMAND temporal_penalty_test)
    set_tests_properties(temporal_penalty PROPERTIES TIMEOUT 10)
    add_executable(automatic_process_test tests/test_automatic_process.cc)
    target_link_libraries(automatic_process_test PRIVATE pomcp_core)
    add_test(NAME automatic_process COMMAND automatic_process_test)
    set_tests_properties(automatic_process PROPERTIES TIMEOUT 10)
    add_executable(domain_env_test tests/test_domain_env.cc)
    target_link_libraries(domain_env_test PRIVATE pomcp_core)
    add_test(NAME domain_env COMMAND domain_env_test)
    set_tests_properties(domain_env PROPERTIES TIMEOUT 10)
    add_executable(tomato_rollout_test tests/test_tomato_rollout.cc)
    target_link_libraries(tomato_rollout_test PRIVATE pomcp_core)
    add_executable(temporal_belief_test tests/test_temporal_belief.cc)
    target_link_libraries(temporal_belief_test PRIVATE pomcp_core)
    add_test(NAME temporal_belief COMMAND temporal_belief_test)
    set_tests_properties(temporal_belief PROPERTIES TIMEOUT 10)
    add_executable(reachable_tomato_test tests/test_reachable_tomato.cc)
    target_link_libraries(reachable_tomato_test PRIVATE pomcp_core)
    add_executable(reachable_belief_test tests/test_reachable_belief.cc)
    target_link_libraries(reachable_belief_test PRIVATE pomcp_core)
    add_test(NAME reachable_belief COMMAND reachable_belief_test)
    set_tests_properties(reachable_belief PROPERTIES TIMEOUT 15)
    add_executable(stochastic_temporal_test tests/test_stochastic_temporal.cc)
    target_link_libraries(stochastic_temporal_test PRIVATE pomcp_core)
endif()
