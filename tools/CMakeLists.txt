# ======================================================================================================================
# Developer Tools
# ======================================================================================================================
add_executable(merc_tool
    merc_tool_main.cpp
)

merc_configure_target(merc_tool FOLDER "MERC/Tools")

target_link_libraries(merc_tool PRIVATE
    MERC::MERC
    MERC::compiler_options
)
