# ======================================================================================================================
# Project Options
# ======================================================================================================================
include_guard(GLOBAL)

if(PROJECT_IS_TOP_LEVEL)
    set(MERC_IS_TOP_LEVEL ON)
else()
    set(MERC_IS_TOP_LEVEL OFF)
endif()

# Library & Artifact Options
option(MERC_BUILD_SHARED        "Build MERC as a shared library"                                OFF)
option(MERC_BUILD_TESTS         "Build unit tests"                                              ${MERC_IS_TOP_LEVEL})
option(MERC_BUILD_BENCHMARKS    "Build benchmarks"                                              OFF)
option(MERC_BUILD_DOCS          "Build documentation"                                           OFF)
option(MERC_DEV_TOOLS           "Build MERC developer tools"                                    ${MERC_IS_TOP_LEVEL})
option(MERC_INSTALL             "Generate install target and CMake package config"              ${MERC_IS_TOP_LEVEL})

# Runtime Feature Options
option(MERC_ENABLE_LOGGING      "Enable logging support (spdlog + fmt)"                         ON)
option(MERC_ENABLE_TRACY        "Enable Tracy profiling"                                        OFF)
option(MERC_ENABLE_MIMALLOC     "Enable mimalloc allocator integration"                         OFF)
option(MERC_ENABLE_IMGUI        "Enable ImGui developer interface"                              ON)
option(MERC_ENABLE_PYTHON       "Enable Python bindings (pybind11)"                             OFF)
option(MERC_ENABLE_ASSET_TOOLS  "Enable offline asset processing dependencies"                  OFF)
option(MERC_USE_ZLIB_NG         "Use zlib-ng for compression"                                   ON)

# Mirage / Unreal Engine 3 Integration
option(MERC_ENABLE_MIRAGE       "Enable MirageHook runtime hooking integration"                 ${WIN32})
option(MERC_ENABLE_UNREAL       "Enable UnrealLib integration"                                  ON)

# Toolchain & Diagnostics Options
option(MERC_CCACHE              "Compile through sccache/ccache if installed"                   ON)
option(MERC_WARNINGS_AS_ERRORS  "Treat compiler warnings as errors"                             OFF)
option(MERC_ENABLE_SANITIZERS   "Enable AddressSanitizer and UndefinedBehaviorSanitizer"        OFF)
option(MERC_ENABLE_LTO          "Enable Link-Time Optimization (IPO) in Release builds"         OFF)

# ImGui Backend Selection (used when MERC_ENABLE_IMGUI is ON)
option(MERC_IMGUI_BACKEND_DX9   "Build ImGui DirectX 9 backend (Mirror's Edge)"                 ${WIN32})
option(MERC_IMGUI_BACKEND_DX11  "Build ImGui DirectX 11 backend"                                OFF)
option(MERC_IMGUI_BACKEND_WIN32 "Build ImGui Win32 platform backend"                            ${WIN32})

function(merc_print_configuration_summary)
    message(STATUS "======================================================================")
    message(STATUS "  MERC ${PROJECT_VERSION} — ${PROJECT_DESCRIPTION}")
    message(STATUS "======================================================================")
    message(STATUS "  Build type         : ${CMAKE_BUILD_TYPE}")
    message(STATUS "  C++ compiler       : ${CMAKE_CXX_COMPILER_ID} ${CMAKE_CXX_COMPILER_VERSION}")
    message(STATUS "  Pointer size       : ${CMAKE_SIZEOF_VOID_P} bytes")
    message(STATUS "  Shared library     : ${MERC_BUILD_SHARED}")
    message(STATUS "  Tests              : ${MERC_BUILD_TESTS}")
    message(STATUS "  Benchmarks         : ${MERC_BUILD_BENCHMARKS}")
    message(STATUS "  Dev tools          : ${MERC_DEV_TOOLS}")
    message(STATUS "  Docs               : ${MERC_BUILD_DOCS}")
    message(STATUS "  Install rules      : ${MERC_INSTALL}")
    message(STATUS "  --------------------------------------------------------------------")
    message(STATUS "  Logging (spdlog)   : ${MERC_ENABLE_LOGGING}")
    message(STATUS "  Tracy profiler     : ${MERC_ENABLE_TRACY}")
    message(STATUS "  mimalloc           : ${MERC_ENABLE_MIMALLOC}")
    message(STATUS "  ImGui tooling      : ${MERC_ENABLE_IMGUI}")
    message(STATUS "  Python bindings    : ${MERC_ENABLE_PYTHON}")
    message(STATUS "  Asset tools        : ${MERC_ENABLE_ASSET_TOOLS}")
    message(STATUS "  zlib-ng            : ${MERC_USE_ZLIB_NG}")
    message(STATUS "  MirageHook         : ${MERC_ENABLE_MIRAGE}")
    message(STATUS "  UnrealLib          : ${MERC_ENABLE_UNREAL}")
    message(STATUS "  --------------------------------------------------------------------")
    message(STATUS "  ccache             : ${MERC_CCACHE}")
    message(STATUS "  Warnings as errors : ${MERC_WARNINGS_AS_ERRORS}")
    message(STATUS "  Sanitizers         : ${MERC_ENABLE_SANITIZERS}")
    message(STATUS "  LTO / IPO          : ${MERC_ENABLE_LTO}")
    message(STATUS "======================================================================")
endfunction()
