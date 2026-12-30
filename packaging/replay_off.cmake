# Replay capture off by default in the staged mod package. Stops the build if the engine changed the file.
if(NOT EXISTS "${MANIFEST}")
    return()   # a headless build stages no mods
endif()
file(READ "${MANIFEST}" text)
string(REPLACE "default_enabled = true" "default_enabled = false" text "${text}")
if(NOT text MATCHES "default_enabled = false")
    message(FATAL_ERROR "replay_off: no default_enabled in ${MANIFEST}")
endif()
file(WRITE "${MANIFEST}" "${text}")
