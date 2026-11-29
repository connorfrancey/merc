# ======================================================================================================================
# Compiler Cache (sccache / ccache)
# ======================================================================================================================
include_guard(GLOBAL)

if(MERC_CCACHE)
    find_program(MERC_CCACHE_PROGRAM NAMES sccache ccache)
    if(MERC_CCACHE_PROGRAM)
        message(STATUS "MERC: Using compiler cache: ${MERC_CCACHE_PROGRAM}")
        set(CMAKE_C_COMPILER_LAUNCHER "${MERC_CCACHE_PROGRAM}")
        set(CMAKE_CXX_COMPILER_LAUNCHER "${MERC_CCACHE_PROGRAM}")

        if(MSVC)
            # sccache/ccache require /Z7 (embedded debug info) instead of /Zi (shared PDB lock)
            set(CMAKE_MSVC_DEBUG_INFORMATION_FORMAT "$<$<CONFIG:Debug,RelWithDebInfo>:Embedded>")
            string(REPLACE "/Zi" "/Z7" CMAKE_C_FLAGS_DEBUG "${CMAKE_C_FLAGS_DEBUG}")
            string(REPLACE "/Zi" "/Z7" CMAKE_CXX_FLAGS_DEBUG "${CMAKE_CXX_FLAGS_DEBUG}")
            string(REPLACE "/Zi" "/Z7" CMAKE_C_FLAGS_RELWITHDEBINFO "${CMAKE_C_FLAGS_RELWITHDEBINFO}")
            string(REPLACE "/Zi" "/Z7" CMAKE_CXX_FLAGS_RELWITHDEBINFO "${CMAKE_CXX_FLAGS_RELWITHDEBINFO}")
        endif()
    else()
        message(STATUS "MERC: MERC_CCACHE is ON, but neither sccache nor ccache was found in PATH; skipping.")
    endif()
endif()
