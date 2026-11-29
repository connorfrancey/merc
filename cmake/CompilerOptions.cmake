# ======================================================================================================================
# Compiler Options, Warnings, Sanitizers, and LTO
# ======================================================================================================================
include_guard(GLOBAL)

include(CheckIPOSupported)

set_property(GLOBAL PROPERTY USE_FOLDERS ON)

# Shared interface target for internal MERC targets (never exported to consumers)
add_library(merc_compiler_options INTERFACE)
add_library(MERC::compiler_options ALIAS merc_compiler_options)

target_compile_features(merc_compiler_options INTERFACE cxx_std_20)

if(MSVC)
    target_compile_options(merc_compiler_options INTERFACE
        /utf-8                  # Source and execution charset UTF-8
        /permissive-            # Strict standards conformance
        /Zc:__cplusplus         # Report accurate __cplusplus macro
        /Zc:preprocessor        # Standards-conforming preprocessor
        /Zc:inline              # Remove unreferenced COMDAT functions/data
        /EHsc                   # Standard C++ exception handling
        /W4                     # High warning level
        /w14242                 # Conversion possible loss of data
        /w14254                 # Operator conversion possible loss of data
        /w14263                 # Member function does not override base class virtual
        /w14265                 # Class has virtual functions, but destructor is not virtual
        /w14287                 # Unsigned/negative constant mismatch
        /w14296                 # Expression is always true/false
        /w14311                 # Pointer truncation
        /w14545                 # Expression before comma evaluates to a function missing argument list
        /w14546                 # Function call before comma missing argument list
        /w14547                 # Operator before comma has no effect
        /w14549                 # Operator before comma has no effect
        /w14555                 # Expression has no effect
        /w14640                 # Enable warning on thread-unsafe static member initialization
        /w14826                 # Conversion is sign-extended
        /w14905                 # Wide string literal cast to LPSTR
        /w14906                 # String literal cast to LPWSTR
        /w14928                 # Illegal copy-initialization
    )

    target_compile_definitions(merc_compiler_options INTERFACE
        NOMINMAX
        WIN32_LEAN_AND_MEAN
        _CRT_SECURE_NO_WARNINGS
    )

    if(MERC_WARNINGS_AS_ERRORS)
        target_compile_options(merc_compiler_options INTERFACE /WX)
    endif()

    # /MP conflicts with sccache/ccache and is redundant under Ninja
    if(NOT MERC_CCACHE_PROGRAM AND NOT CMAKE_GENERATOR MATCHES "Ninja")
        target_compile_options(merc_compiler_options INTERFACE /MP)
    endif()

    if(MERC_ENABLE_SANITIZERS)
        target_compile_options(merc_compiler_options INTERFACE /fsanitize=address)
        target_link_options(merc_compiler_options INTERFACE /INCREMENTAL:NO)
    endif()
else()
    target_compile_options(merc_compiler_options INTERFACE
        -Wall
        -Wextra
        -Wpedantic
        -Wshadow
        -Wnon-virtual-dtor
        -Wcast-align
        -Wunused
        -Woverloaded-virtual
        -Wconversion
        -Wsign-conversion
        -Wnull-dereference
        -Wdouble-promotion
        -Wformat=2
    )

    if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
        target_compile_options(merc_compiler_options INTERFACE
            -Wmisleading-indentation
            -Wduplicated-cond
            -Wduplicated-branches
            -Wlogical-op
            -Wuseless-cast
        )
    endif()

    if(MERC_WARNINGS_AS_ERRORS)
        target_compile_options(merc_compiler_options INTERFACE -Werror)
    endif()

    if(MERC_ENABLE_SANITIZERS)
        target_compile_options(merc_compiler_options INTERFACE
            -fsanitize=address,undefined
            -fno-omit-frame-pointer
        )
        target_link_options(merc_compiler_options INTERFACE
            -fsanitize=address,undefined
        )
    endif()
endif()

# Helper to apply LTO / visibility / folder properties to a MERC target
function(merc_configure_target target)
    cmake_parse_arguments(ARG "" "FOLDER" "" ${ARGN})

    set_target_properties(${target} PROPERTIES
        CXX_STANDARD 20
        CXX_STANDARD_REQUIRED ON
        CXX_EXTENSIONS OFF
        CXX_VISIBILITY_PRESET hidden
        VISIBILITY_INLINES_HIDDEN ON
    )

    if(ARG_FOLDER)
        set_target_properties(${target} PROPERTIES FOLDER "${ARG_FOLDER}")
    endif()

    if(MERC_ENABLE_LTO)
        check_ipo_supported(RESULT _ipo_supported OUTPUT _ipo_error LANGUAGES CXX)
        if(_ipo_supported)
            set_target_properties(${target} PROPERTIES
                INTERPROCEDURAL_OPTIMIZATION_RELEASE ON
                INTERPROCEDURAL_OPTIMIZATION_RELWITHDEBINFO ON
                INTERPROCEDURAL_OPTIMIZATION_MINSIZEREL ON
            )
        else()
            message(WARNING "MERC_ENABLE_LTO is ON, but IPO is not supported: ${_ipo_error}")
        endif()
    endif()
endfunction()
