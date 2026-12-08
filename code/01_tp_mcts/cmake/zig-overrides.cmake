# Zig's bundled linker does not accept Linux-GNU.cmake's -Wl,-v ABI probe.
set(CMAKE_CXX_VERBOSE_LINK_FLAG "")
