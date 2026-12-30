# Injected via -DCMAKE_PROJECT_NESRecompCycleGame_INCLUDE (not an edit to the
# read-only framework submodule). The standalone runner/cyc/project declares
# project(NESRecompCycleGame C); CXX then gets enabled late inside a shared-core
# subdirectory, leaving target_compile_features(... cxx_std_17) in the parent
# scope with an empty CXX compiler under GCC 15.2 / CMake 4.2. Enabling CXX here,
# immediately after project(), gives the parent scope a valid CXX compiler.
enable_language(CXX)
