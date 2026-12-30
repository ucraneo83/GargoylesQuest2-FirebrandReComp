cmake_minimum_required(VERSION 3.20)
project(GargoylesQuest2Recomp C CXX)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)

# nesrecomp/ and recomp-ui/ are git submodules (see .gitmodules); the pinned
# commits are the gitlinks recorded in this repo (also in framework_pins.txt).
# Clone with --recursive, or run `git submodule update --init --recursive`.
set(NESRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/nesrecomp" CACHE PATH "NESRecomp engine checkout")

# The engine generates the game C into the build tree at configure time.
# The ROM is player-supplied and NEVER distributed or committed.
set(NESRECOMP_ROM "" CACHE FILEPATH "ROM image to recompile (player-supplied, not distributed)")
set(NESRECOMP_CYCLE_SEEDS "${CMAKE_CURRENT_SOURCE_DIR}/cyc_seeds.txt" CACHE FILEPATH "Cycle coverage seeds")
set(NESRECOMP_HOST_COMPILER "" CACHE FILEPATH "Optional prebuilt host NESRecomp compiler")

if(NOT EXISTS "${NESRECOMP_ROM}")
    message(FATAL_ERROR "Set NESRECOMP_ROM to the original Gargoyle's Quest II (USA) ROM image (SHA-1 d8c3c56d...). It is player-supplied and not included.")
endif()

include("${NESRECOMP_ROOT}/runner/cyc/project.cmake")

option(NESRECOMP_HEADLESS "Test build without window and sound" OFF)
set(gq2_options "")
if(NESRECOMP_HEADLESS)
    list(APPEND gq2_options HEADLESS)
endif()
# recomp-ui brings its flash guard with it; a build without recomp-ui needs the one file.
set(gq2_flash "")
if(NESRECOMP_HEADLESS)
    set(gq2_flash "${CMAKE_CURRENT_SOURCE_DIR}/recomp-ui/src/common/recomp_flash_guard.c")
endif()

nesrecomp_add_cycle_game(GargoylesQuest2Recomp
    ROM "${NESRECOMP_ROM}"
    GAME_CONFIG "${CMAKE_CURRENT_SOURCE_DIR}/game.toml"
    RECOMPILER "${NESRECOMP_HOST_COMPILER}"
    SEED_FILE "${NESRECOMP_CYCLE_SEEDS}"
    HOST_EXTRAS "${CMAKE_CURRENT_SOURCE_DIR}/src/gq2_extras.c" ${gq2_flash}   # God mode, reduced flashing
    PLAYERS 1 ${gq2_options})

# What we hand out: no code generated from the ROM in the program.
# The engine still reads the ROM at configure time for its identity (CRC32, SHA-256); its generated files are left out.
option(GQ2_NO_GAME_CODE "Leave out the generated code; run on the cycle interpreter" OFF)
if(GQ2_NO_GAME_CODE)
    get_target_property(gq2_sources GargoylesQuest2Recomp SOURCES)
    list(LENGTH gq2_sources gq2_before)
    list(FILTER gq2_sources EXCLUDE REGEX "/cycle-GargoylesQuest2Recomp/.*/generated/")
    list(LENGTH gq2_sources gq2_after)
    if(NOT gq2_after LESS gq2_before)
        message(FATAL_ERROR "GQ2_NO_GAME_CODE: no generated source found to leave out; the engine changed its layout")
    endif()
    list(APPEND gq2_sources "${CMAKE_CURRENT_SOURCE_DIR}/src/gq2_program.c")
    set_target_properties(GargoylesQuest2Recomp PROPERTIES SOURCES "${gq2_sources}")
    message(STATUS "GargoylesQuest2Recomp: generated code left out (interpreter only)")
endif()

# recomp-ui 9814d6c, SDL2 only: one use of a removed local ("test_hidden") was left in launcher_platform_open.
# Drop this when the pinned recomp-ui compiles without it.
set(gq2_ui_sdl2 "${CMAKE_CURRENT_SOURCE_DIR}/recomp-ui/src/common/launcher_platform_sdl2.c")
if(EXISTS "${gq2_ui_sdl2}")
    set_property(SOURCE "${gq2_ui_sdl2}" APPEND PROPERTY COMPILE_DEFINITIONS "test_hidden=launcher_test_hidden()")
endif()

target_include_directories(GargoylesQuest2Recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/recomp-ui/src")

# The engine stages "Replay capture" (Mods page) switched on. Its files hold everything pressed for up to an hour and may
# hold local paths, so here the player switches it on when a bug report needs it. The engine defines its staging function
# during nesrecomp_add_cycle_game, so it cannot be replaced beforehand: the staged file is corrected at every build.
add_custom_target(gq2_replay_off
    COMMAND ${CMAKE_COMMAND} "-DMANIFEST=$<TARGET_FILE_DIR:GargoylesQuest2Recomp>/mods/packages/nesrecomp.developer.replay/1.0.0/manifest.toml"
        -P "${CMAKE_CURRENT_SOURCE_DIR}/packaging/replay_off.cmake" VERBATIM)
add_dependencies(GargoylesQuest2Recomp gq2_replay_off)
