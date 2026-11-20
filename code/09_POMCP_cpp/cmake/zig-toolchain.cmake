find_package(Python3 COMPONENTS Interpreter REQUIRED)
execute_process(COMMAND "${Python3_EXECUTABLE}" -c
    "import pathlib,ziglang; print(pathlib.Path(ziglang.__file__).with_name('zig'))"
    OUTPUT_VARIABLE zig_binary OUTPUT_STRIP_TRAILING_WHITESPACE RESULT_VARIABLE zig_status)
if(NOT zig_status EQUAL 0 OR NOT EXISTS "${zig_binary}")
    message(FATAL_ERROR "Install requirements-build.txt or select a system compiler")
endif()
set(CMAKE_CXX_COMPILER "${zig_binary}" CACHE FILEPATH "Zig driver")
set(CMAKE_CXX_COMPILER_ARG1 "c++" CACHE STRING "Zig subcommand")
set(CMAKE_AR "${zig_binary}" CACHE FILEPATH "Zig archiver" FORCE)
if(POMCP_PORTABLE)
    execute_process(COMMAND "${Python3_EXECUTABLE}" -c
        "import platform; print({'x86_64':'x86_64','aarch64':'aarch64'}.get(platform.machine(),''))"
        OUTPUT_VARIABLE portable_arch OUTPUT_STRIP_TRAILING_WHITESPACE)
    if(NOT portable_arch)
        message(FATAL_ERROR "Portable build supports Linux x86_64/aarch64")
    endif()
    set(CMAKE_CXX_FLAGS_INIT "-target ${portable_arch}-linux-musl")
endif()
set(CMAKE_USER_MAKE_RULES_OVERRIDE_CXX "${CMAKE_CURRENT_LIST_DIR}/zig-overrides.cmake")
set(ENV{ZIG_GLOBAL_CACHE_DIR} "${CMAKE_CURRENT_LIST_DIR}/../../../asset/cache/pomcp_cpp/zig-global")
set(ENV{ZIG_LOCAL_CACHE_DIR} "${CMAKE_CURRENT_LIST_DIR}/../../../asset/cache/pomcp_cpp/zig-local")
set(CMAKE_CXX_COMPILER_LAUNCHER "${CMAKE_COMMAND};-E;env;ZIG_GLOBAL_CACHE_DIR=$ENV{ZIG_GLOBAL_CACHE_DIR};ZIG_LOCAL_CACHE_DIR=$ENV{ZIG_LOCAL_CACHE_DIR}")
set(CMAKE_CXX_LINKER_LAUNCHER "${CMAKE_CXX_COMPILER_LAUNCHER}")
