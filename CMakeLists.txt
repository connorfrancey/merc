cmake_minimum_required(VERSION 4.3)

project(MERC
    VERSION 0.1.0
    DESCRIPTION "Mirror's Edge Runtime Core"
    HOMEPAGE_URL "https://github.com/connorfrancey/merc"
    LANGUAGES C CXX
)

# ----------------------------------------------------------------------------------------------------------------------
# Global Project Configuration
# ----------------------------------------------------------------------------------------------------------------------
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# Default to Release for single-config generators if no build type was provided
if(NOT CMAKE_CONFIGURATION_TYPES AND NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE "Release" CACHE STRING "Build type (Debug, Release, RelWithDebInfo, MinSizeRel)" FORCE)
endif()

include(cmake/Options.cmake)
include(cmake/Cache.cmake)
include(cmake/CompilerOptions.cmake)

# ----------------------------------------------------------------------------------------------------------------------
# CPM & Third-Party Dependencies
# ----------------------------------------------------------------------------------------------------------------------
include(cmake/CPM.cmake)
include(cmake/Dependencies.cmake)

# ----------------------------------------------------------------------------------------------------------------------
# Generated Version Header
# ----------------------------------------------------------------------------------------------------------------------
set(MERC_GENERATED_INCLUDE_DIR "${CMAKE_CURRENT_BINARY_DIR}/generated/include")
configure_file(
    "${CMAKE_CURRENT_SOURCE_DIR}/include/MERC/version.h.in"
    "${MERC_GENERATED_INCLUDE_DIR}/MERC/version.h"
    @ONLY
)

# ----------------------------------------------------------------------------------------------------------------------
# Core Library Target (MERC / MERC::MERC)
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_BUILD_SHARED)
    set(MERC_LIB_TYPE SHARED)
else()
    set(MERC_LIB_TYPE STATIC)
endif()

set(MERC_PUBLIC_HEADERS
    include/MERC/export.h
    include/MERC/merc.h
)

set(MERC_SOURCES
    src/merc.cpp
)

if(MERC_ENABLE_IMGUI)
    list(APPEND MERC_SOURCES
        src/ui/imrad_impl.cpp
    )
endif()

add_library(MERC ${MERC_LIB_TYPE}
    ${MERC_SOURCES}
    ${MERC_PUBLIC_HEADERS}
)
add_library(MERC::MERC ALIAS MERC)

merc_configure_target(MERC FOLDER "MERC")

target_compile_features(MERC PUBLIC cxx_std_20)

if(MERC_BUILD_SHARED)
    target_compile_definitions(MERC
        PRIVATE MERC_EXPORTS
        PUBLIC  MERC_SHARED
    )
endif()

target_include_directories(MERC
    PUBLIC
        $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
        $<BUILD_INTERFACE:${MERC_GENERATED_INCLUDE_DIR}>
        $<INSTALL_INTERFACE:include>
    PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/src
)

target_link_libraries(MERC
    PRIVATE
        $<BUILD_INTERFACE:MERC::compiler_options>
)

# Link all enabled CPM third-party dependencies (including RapidHash)
merc_link_dependencies(MERC)

# Platform system libraries
if(WIN32)
    target_link_libraries(MERC PRIVATE
        dbghelp
        shlwapi
        version
    )
elseif(UNIX AND NOT APPLE)
    target_link_libraries(MERC PRIVATE
        dl
        pthread
    )
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Subcomponents (Tests, Benchmarks, Developer Tools, Python Bindings, Docs)
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_BUILD_TESTS)
    include(CTest)
    enable_testing()
    add_subdirectory(tests)
endif()

if(MERC_BUILD_BENCHMARKS)
    add_subdirectory(bench)
endif()

if(MERC_DEV_TOOLS)
    add_subdirectory(tools)
endif()

if(MERC_ENABLE_PYTHON)
    add_subdirectory(python)
endif()

if(MERC_BUILD_DOCS)
    add_subdirectory(docs)
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Install & Package Export
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_INSTALL)
    include(cmake/Install.cmake)
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Summary
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_IS_TOP_LEVEL)
    merc_print_configuration_summary()
endif()
