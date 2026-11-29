# ======================================================================================================================
# Third-party libraries and dependencies
# ======================================================================================================================
include_guard(GLOBAL)

message(STATUS "MERC: Configuring third-party dependencies...")
include(${CMAKE_CURRENT_LIST_DIR}/Versions.cmake)

if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/package-lock.cmake")
    CPMUsePackageLock("${CMAKE_CURRENT_SOURCE_DIR}/package-lock.cmake")
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Core dependencies
# ----------------------------------------------------------------------------------------------------------------------
CPMAddPackage(
    NAME fmt
    GITHUB_REPOSITORY fmtlib/fmt
    GIT_TAG ${FMT_VERSION}
    OPTIONS
        "FMT_DOC OFF"
        "FMT_TEST OFF"
        "FMT_INSTALL OFF"
)

if(MERC_ENABLE_LOGGING)
    CPMAddPackage(
        NAME spdlog
        GITHUB_REPOSITORY gabime/spdlog
        GIT_TAG ${SPDLOG_VERSION}
        OPTIONS
            "SPDLOG_FMT_EXTERNAL ON"
            "SPDLOG_BUILD_EXAMPLE OFF"
            "SPDLOG_BUILD_TESTS OFF"
            "SPDLOG_INSTALL OFF"
    )
endif()

CPMAddPackage(
    NAME glaze
    GITHUB_REPOSITORY stephenberry/glaze
    GIT_TAG ${GLAZE_VERSION}
    OPTIONS
        "glaze_DEVELOPER_MODE OFF"
        "glaze_BUILD_EXAMPLES OFF"
)

CPMAddPackage(
    NAME unordered_dense
    GITHUB_REPOSITORY martinus/unordered_dense
    GIT_TAG ${UNORDEREDDENSE_VERSION}
)

CPMAddPackage(
    NAME magic_enum
    GITHUB_REPOSITORY Neargye/magic_enum
    GIT_TAG ${MAGICENUM_VERSION}
    OPTIONS
        "MAGIC_ENUM_OPT_BUILD_EXAMPLES OFF"
        "MAGIC_ENUM_OPT_BUILD_TESTS OFF"
        "MAGIC_ENUM_OPT_INSTALL OFF"
)

if(MERC_ENABLE_TRACY)
    CPMAddPackage(
        NAME tracy
        GITHUB_REPOSITORY wolfpld/tracy
        GIT_TAG ${TRACY_VERSION}
        OPTIONS
            "TRACY_ENABLE ON"
            "TRACY_ON_DEMAND ON"
            "TRACY_STATIC ON"
    )
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Memory allocator
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_ENABLE_MIMALLOC)
    CPMAddPackage(
        NAME mimalloc
        GITHUB_REPOSITORY microsoft/mimalloc
        GIT_TAG ${MIMALLOC_VERSION}
        OPTIONS
            "MI_BUILD_SHARED OFF"
            "MI_BUILD_STATIC ON"
            "MI_BUILD_OBJECT OFF"
            "MI_BUILD_TESTS OFF"
            "MI_OVERRIDE OFF"
            "MI_INSTALL_TOPLEVEL OFF"
    )
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Microsoft DirectX utilities (DirectXMath is always enabled; Mesh/Tex under MERC_ENABLE_ASSET_TOOLS)
# ----------------------------------------------------------------------------------------------------------------------
CPMAddPackage(
    NAME DirectXMath
    GITHUB_REPOSITORY microsoft/DirectXMath
    GIT_TAG ${DIRECTXMATH_VERSION}
    OPTIONS
        "BUILD_TESTING OFF"
)
if(TARGET DirectXMath AND NOT TARGET Microsoft::DirectXMath)
    add_library(Microsoft::DirectXMath ALIAS DirectXMath)
endif()

if(MERC_ENABLE_ASSET_TOOLS)
    CPMAddPackage(
        NAME DirectXMesh
        GITHUB_REPOSITORY microsoft/DirectXMesh
        GIT_TAG ${DIRECTXMESH_VERSION}
        OPTIONS
            "BUILD_TESTING OFF"
            "BUILD_TOOLS OFF"
            "BUILD_DX11 OFF"
            "BUILD_DX12 OFF"
    )
    if(TARGET DirectXMesh AND NOT TARGET Microsoft::DirectXMesh)
        add_library(Microsoft::DirectXMesh ALIAS DirectXMesh)
    endif()

    CPMAddPackage(
        NAME DirectXTex
        GITHUB_REPOSITORY microsoft/DirectXTex
        GIT_TAG ${DIRECTXTEX_VERSION}
        OPTIONS
            "BUILD_TESTING OFF"
            "BUILD_TOOLS OFF"
            "BUILD_DX11 OFF"
            "BUILD_DX12 OFF"
            "ENABLE_OPENEXR_SUPPORT OFF"
    )
    if(TARGET DirectXTex AND NOT TARGET Microsoft::DirectXTex)
        add_library(Microsoft::DirectXTex ALIAS DirectXTex)
    endif()

    CPMAddPackage(
        NAME meshoptimizer
        GITHUB_REPOSITORY zeux/meshoptimizer
        GIT_TAG ${MESHOPTIMIZER_VERSION}
        OPTIONS
            "MESHOPT_BUILD_DEMO OFF"
            "MESHOPT_BUILD_TOOLS OFF"
            "MESHOPT_BUILD_SHARED_LIBS OFF"
    )
    if(TARGET meshoptimizer AND NOT TARGET meshoptimizer::meshoptimizer)
        add_library(meshoptimizer::meshoptimizer ALIAS meshoptimizer)
    endif()

    CPMAddPackage(
        NAME stb
        GITHUB_REPOSITORY nothings/stb
        GIT_TAG ${STB_TAG}
        DOWNLOAD_ONLY YES
    )
    if(stb_ADDED AND NOT TARGET stb::stb)
        add_library(merc_stb INTERFACE)
        target_include_directories(merc_stb SYSTEM INTERFACE "${stb_SOURCE_DIR}")
        add_library(stb::stb ALIAS merc_stb)
    endif()
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Compression (zlib-ng or system ZLIB)
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_USE_ZLIB_NG)
    # Register under CPM NAME "zlib" so downstream packages (e.g. UnrealLib)
    # reuse zlib-ng instead of adding a conflicting standard zlib target.
    CPMAddPackage(
        NAME zlib
        GITHUB_REPOSITORY zlib-ng/zlib-ng
        GIT_TAG ${ZLIBNG_VERSION}
        OPTIONS
            "ZLIB_COMPAT ON"
            "ZLIB_ENABLE_TESTS OFF"
            "ZLIBNG_ENABLE_TESTS OFF"
            "WITH_GTEST OFF"
            "BUILD_SHARED_LIBS OFF"
            "SKIP_INSTALL_ALL ON"
    )

    set(_merc_zlib_target "")
    foreach(_candidate IN ITEMS zlib zlibstatic zlib-ng)
        if(TARGET ${_candidate})
            get_target_property(_aliased ${_candidate} ALIASED_TARGET)
            if(_aliased)
                set(_merc_zlib_target "${_aliased}")
            else()
                set(_merc_zlib_target "${_candidate}")
            endif()
            break()
        endif()
    endforeach()

    if(_merc_zlib_target)
        if(NOT TARGET ZLIB::ZLIB)
            add_library(ZLIB::ZLIB ALIAS ${_merc_zlib_target})
        endif()
        if(NOT TARGET ZLIB::ZLIBSTATIC)
            add_library(ZLIB::ZLIBSTATIC ALIAS ${_merc_zlib_target})
        endif()
    endif()
else()
    find_package(ZLIB REQUIRED)
endif()

# ----------------------------------------------------------------------------------------------------------------------
# ImGui tooling
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_ENABLE_IMGUI)
    include(${CMAKE_CURRENT_LIST_DIR}/ImGui.cmake)
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Python integration
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_ENABLE_PYTHON)
    CPMAddPackage(
        NAME pybind11
        GITHUB_REPOSITORY pybind/pybind11
        GIT_TAG ${PYBIND11_VERSION}
        OPTIONS
            "PYBIND11_TEST OFF"
            "PYBIND11_INSTALL OFF"
    )
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Mirage / Unreal integration
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_ENABLE_MIRAGE)
    CPMAddPackage(
        NAME MirageHook
        GITHUB_REPOSITORY connorfrancey/MirageHook
        GIT_TAG ${MIRAGEHOOK_TAG}
    )
endif()

if(MERC_ENABLE_UNREAL)
    CPMAddPackage(
        NAME UnrealLib
        GITHUB_REPOSITORY connorfrancey/UnrealLib
        GIT_TAG ${UNREALLIB_TAG}
    )
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Testing and benchmarking
# ----------------------------------------------------------------------------------------------------------------------
if(MERC_BUILD_TESTS)
    CPMAddPackage(
        NAME googletest
        GITHUB_REPOSITORY google/googletest
        GIT_TAG ${GOOGLETEST_VERSION}
        OPTIONS
            "INSTALL_GTEST OFF"
            "gtest_force_shared_crt ON"
    )
endif()

if(MERC_BUILD_BENCHMARKS)
    CPMAddPackage(
        NAME benchmark
        GITHUB_REPOSITORY google/benchmark
        GIT_TAG ${GOOGLEBENCH_VERSION}
        OPTIONS
            "BENCHMARK_ENABLE_TESTING OFF"
            "BENCHMARK_ENABLE_GTEST_TESTS OFF"
            "BENCHMARK_ENABLE_INSTALL OFF"
            "BENCHMARK_DOWNLOAD_DEPENDENCIES OFF"
    )
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Helper to link enabled third-party dependencies onto the MERC library target
# ----------------------------------------------------------------------------------------------------------------------
function(merc_link_dependencies target)
    # Core libraries (wrapped in BUILD_INTERFACE so install(EXPORT) does not require CPM sub-targets to be exported)
    target_link_libraries(${target} PRIVATE
        $<BUILD_INTERFACE:fmt::fmt>
        $<BUILD_INTERFACE:glaze::glaze>
        $<BUILD_INTERFACE:unordered_dense::unordered_dense>
        $<BUILD_INTERFACE:magic_enum::magic_enum>
        $<BUILD_INTERFACE:Microsoft::DirectXMath>
    )

    # rapidhash (uses cmake/RapidHash.cmake)
    include(${CMAKE_CURRENT_FUNCTION_LIST_DIR}/RapidHash.cmake)

    # Logging
    if(MERC_ENABLE_LOGGING)
        target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:spdlog::spdlog>)
        target_compile_definitions(${target} PUBLIC MERC_ENABLE_LOGGING=1)
    endif()

    # Profiling
    if(MERC_ENABLE_TRACY)
        target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:Tracy::TracyClient>)
        target_compile_definitions(${target} PUBLIC MERC_ENABLE_TRACY=1 TRACY_ENABLE)
    endif()

    # Allocator
    if(MERC_ENABLE_MIMALLOC)
        if(TARGET mimalloc-static)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:mimalloc-static>)
        elseif(TARGET mimalloc)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:mimalloc>)
        endif()
        target_compile_definitions(${target} PUBLIC MERC_ENABLE_MIMALLOC=1)
    endif()

    # Compression
    if(MERC_USE_ZLIB_NG)
        if(TARGET ZLIB::ZLIB)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:ZLIB::ZLIB>)
        elseif(TARGET zlibstatic)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:zlibstatic>)
        elseif(TARGET zlib)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:zlib>)
        endif()
        target_compile_definitions(${target} PUBLIC MERC_USE_ZLIB_NG=1)
    else()
        target_link_libraries(${target} PRIVATE ZLIB::ZLIB)
    endif()

    # Asset tools
    if(MERC_ENABLE_ASSET_TOOLS)
        target_link_libraries(${target} PRIVATE
            $<BUILD_INTERFACE:Microsoft::DirectXMesh>
            $<BUILD_INTERFACE:Microsoft::DirectXTex>
            $<BUILD_INTERFACE:meshoptimizer::meshoptimizer>
            $<BUILD_INTERFACE:stb::stb>
        )
        target_compile_definitions(${target} PUBLIC MERC_ENABLE_ASSET_TOOLS=1)
    endif()

    # ImGui tooling
    if(MERC_ENABLE_IMGUI)
        target_link_libraries(${target} PRIVATE
            $<BUILD_INTERFACE:imgui::imgui>
            $<BUILD_INTERFACE:imguizmo::imguizmo>
            $<BUILD_INTERFACE:implot::implot>
            $<BUILD_INTERFACE:iconfontcppheaders::iconfontcppheaders>
        )
        if(TARGET imrad::imrad)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:imrad::imrad>)
        endif()
        target_compile_definitions(${target} PUBLIC MERC_ENABLE_IMGUI=1)
    endif()

    # MirageHook
    if(MERC_ENABLE_MIRAGE)
        if(TARGET MirageHook::MirageHook)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:MirageHook::MirageHook>)
        elseif(TARGET MirageHook)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:MirageHook>)
        else()
            message(WARNING "MERC: MirageHook was added but no known target (MirageHook::MirageHook or MirageHook) was found.")
        endif()
        target_compile_definitions(${target} PUBLIC MERC_ENABLE_MIRAGE=1)
    endif()

    # UnrealLib
    if(MERC_ENABLE_UNREAL)
        if(TARGET UnrealLib::UnrealLib)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:UnrealLib::UnrealLib>)
        elseif(TARGET UnrealLib)
            target_link_libraries(${target} PRIVATE $<BUILD_INTERFACE:UnrealLib>)
        else()
            message(WARNING "MERC: UnrealLib was added but no known target (UnrealLib::UnrealLib or UnrealLib) was found.")
        endif()
        target_compile_definitions(${target} PUBLIC MERC_ENABLE_UNREAL=1)
    endif()
endfunction() 
