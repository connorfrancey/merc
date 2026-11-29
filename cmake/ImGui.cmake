# ======================================================================================================================
# ImGui Tooling (Dear ImGui, ImGuizmo, ImPlot, IconFontCppHeaders)
# ======================================================================================================================
include_guard(GLOBAL)

if(NOT MERC_ENABLE_IMGUI)
    return()
endif()

# ----------------------------------------------------------------------------------------------------------------------
# Dear ImGui
# ----------------------------------------------------------------------------------------------------------------------
CPMAddPackage(
    NAME imgui
    GITHUB_REPOSITORY ocornut/imgui
    GIT_TAG ${IMGUI_VERSION}
    DOWNLOAD_ONLY YES
)

if(imgui_ADDED AND NOT TARGET imgui::imgui)
    set(_imgui_sources
        "${imgui_SOURCE_DIR}/imgui.cpp"
        "${imgui_SOURCE_DIR}/imgui_draw.cpp"
        "${imgui_SOURCE_DIR}/imgui_tables.cpp"
        "${imgui_SOURCE_DIR}/imgui_widgets.cpp"
    )

    if(EXISTS "${imgui_SOURCE_DIR}/misc/cpp/imgui_stdlib.cpp")
        list(APPEND _imgui_sources "${imgui_SOURCE_DIR}/misc/cpp/imgui_stdlib.cpp")
    endif()

    if(MERC_IMGUI_BACKEND_WIN32 AND WIN32)
        list(APPEND _imgui_sources "${imgui_SOURCE_DIR}/backends/imgui_impl_win32.cpp")
    endif()

    if(MERC_IMGUI_BACKEND_DX9 AND WIN32)
        list(APPEND _imgui_sources "${imgui_SOURCE_DIR}/backends/imgui_impl_dx9.cpp")
    endif()

    if(MERC_IMGUI_BACKEND_DX11 AND WIN32)
        list(APPEND _imgui_sources "${imgui_SOURCE_DIR}/backends/imgui_impl_dx11.cpp")
    endif()

    add_library(merc_imgui STATIC ${_imgui_sources})
    add_library(imgui::imgui ALIAS merc_imgui)

    target_include_directories(merc_imgui SYSTEM PUBLIC
        "${imgui_SOURCE_DIR}"
        "${imgui_SOURCE_DIR}/backends"
        "${imgui_SOURCE_DIR}/misc/cpp"
    )

    target_compile_features(merc_imgui PUBLIC cxx_std_17)

    if(WIN32)
        if(MERC_IMGUI_BACKEND_DX9)
            target_link_libraries(merc_imgui PUBLIC d3d9)
        endif()
        if(MERC_IMGUI_BACKEND_DX11)
            target_link_libraries(merc_imgui PUBLIC d3d11)
        endif()
        if(MERC_IMGUI_BACKEND_WIN32)
            target_link_libraries(merc_imgui PUBLIC dwmapi)
        endif()
    endif()

    set_target_properties(merc_imgui PROPERTIES
        FOLDER "ThirdParty/ImGui"
        POSITION_INDEPENDENT_CODE ON
    )
endif()

# ----------------------------------------------------------------------------------------------------------------------
# ImGuizmo
# ----------------------------------------------------------------------------------------------------------------------
CPMAddPackage(
    NAME ImGuizmo
    GITHUB_REPOSITORY CedricGuillemet/ImGuizmo
    GIT_TAG ${IMGUIZMO_VERSION}
    DOWNLOAD_ONLY YES
)

if(ImGuizmo_ADDED AND NOT TARGET imguizmo::imguizmo)
    file(GLOB_RECURSE _imguizmo_main LIST_DIRECTORIES FALSE
        "${ImGuizmo_SOURCE_DIR}/ImGuizmo.cpp"
        "${ImGuizmo_SOURCE_DIR}/*/ImGuizmo.cpp"
    )
    list(LENGTH _imguizmo_main _imguizmo_found_count)
    if(_imguizmo_found_count GREATER 0)
        list(GET _imguizmo_main 0 _imguizmo_cpp)
        get_filename_component(_imguizmo_dir "${_imguizmo_cpp}" DIRECTORY)

        set(_imguizmo_sources "${_imguizmo_cpp}")
        foreach(_extra_src GraphEditor.cpp ImCurveEdit.cpp ImGradient.cpp ImSequencer.cpp ImViewGizmo.cpp)
            if(EXISTS "${_imguizmo_dir}/${_extra_src}")
                list(APPEND _imguizmo_sources "${_imguizmo_dir}/${_extra_src}")
            endif()
        endforeach()

        add_library(merc_imguizmo STATIC ${_imguizmo_sources})
        add_library(imguizmo::imguizmo ALIAS merc_imguizmo)

        target_include_directories(merc_imguizmo SYSTEM PUBLIC
            "${_imguizmo_dir}"
            "${ImGuizmo_SOURCE_DIR}"
        )
        target_link_libraries(merc_imguizmo PUBLIC imgui::imgui)
        set_target_properties(merc_imguizmo PROPERTIES
            FOLDER "ThirdParty/ImGui"
            POSITION_INDEPENDENT_CODE ON
        )
    else()
        message(WARNING "MERC: ImGuizmo was downloaded to ${ImGuizmo_SOURCE_DIR}, but ImGuizmo.cpp was not found.")
    endif()
endif()

# ----------------------------------------------------------------------------------------------------------------------
# ImPlot
# ----------------------------------------------------------------------------------------------------------------------
CPMAddPackage(
    NAME implot
    GITHUB_REPOSITORY epezent/implot
    GIT_TAG ${IMPLOT_VERSION}
    DOWNLOAD_ONLY YES
)

if(implot_ADDED AND NOT TARGET implot::implot)
    set(_implot_sources
        "${implot_SOURCE_DIR}/implot.cpp"
        "${implot_SOURCE_DIR}/implot_items.cpp"
    )

    add_library(merc_implot STATIC ${_implot_sources})
    add_library(implot::implot ALIAS merc_implot)

    target_include_directories(merc_implot SYSTEM PUBLIC "${implot_SOURCE_DIR}")
    target_link_libraries(merc_implot PUBLIC imgui::imgui)
    set_target_properties(merc_implot PROPERTIES
        FOLDER "ThirdParty/ImGui"
        POSITION_INDEPENDENT_CODE ON
    )
endif()

# ----------------------------------------------------------------------------------------------------------------------
# IconFontCppHeaders (header-only)
# ----------------------------------------------------------------------------------------------------------------------
CPMAddPackage(
    NAME IconFontCppHeaders
    GITHUB_REPOSITORY juliettef/IconFontCppHeaders
    GIT_TAG ${ICONFONTCPPHEADERS_TAG}
    DOWNLOAD_ONLY YES
)

if(IconFontCppHeaders_ADDED AND NOT TARGET iconfontcppheaders::iconfontcppheaders)
    add_library(merc_iconfontcppheaders INTERFACE)
    add_library(iconfontcppheaders::iconfontcppheaders ALIAS merc_iconfontcppheaders)
    target_include_directories(merc_iconfontcppheaders SYSTEM INTERFACE "${IconFontCppHeaders_SOURCE_DIR}")
endif()

# ----------------------------------------------------------------------------------------------------------------------
# ImRAD runtime header (imrad.h — MIT/unrestricted for generated UI code)
# ----------------------------------------------------------------------------------------------------------------------
CPMAddPackage(
    NAME imrad
    GITHUB_REPOSITORY tpecholt/imrad
    GIT_TAG ${IMRAD_VERSION}
    DOWNLOAD_ONLY YES
)

if(imrad_ADDED AND NOT TARGET imrad::imrad)
    set(_imrad_include_dir "")
    foreach(_candidate IN ITEMS
        "${imrad_SOURCE_DIR}/template"
        "${imrad_SOURCE_DIR}/include"
        "${imrad_SOURCE_DIR}"
    )
        if(EXISTS "${_candidate}/imrad.h")
            set(_imrad_include_dir "${_candidate}")
            break()
        endif()
    endforeach()

    if(_imrad_include_dir)
        add_library(merc_imrad INTERFACE)
        add_library(imrad::imrad ALIAS merc_imrad)
        target_include_directories(merc_imrad SYSTEM INTERFACE "${_imrad_include_dir}")
        target_compile_definitions(merc_imrad INTERFACE IMRAD_WITH_FMT)
        target_link_libraries(merc_imrad INTERFACE imgui::imgui fmt::fmt)
    else()
        message(WARNING "MERC: ImRAD was downloaded to ${imrad_SOURCE_DIR}, but imrad.h was not found.")
    endif()
endif()
