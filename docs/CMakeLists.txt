# ======================================================================================================================
# Documentation (geode-sdk/flash)
# ======================================================================================================================
find_program(MERC_FLASH_EXECUTABLE NAMES flash)

if(NOT MERC_FLASH_EXECUTABLE)
    message(WARNING
        "MERC_BUILD_DOCS is ON, but 'flash' (https://github.com/geode-sdk/flash) was not found in PATH.\n"
        "Install it with: cargo +nightly install --git https://github.com/geode-sdk/flash\n"
        "Or pass -DMERC_FLASH_EXECUTABLE=/path/to/flash"
    )
    return()
endif()

set(MERC_DOCS_OUTPUT_DIR "${CMAKE_BINARY_DIR}/docs/site" CACHE PATH "Output directory for Flash documentation")

add_custom_target(merc_docs
    COMMAND "${MERC_FLASH_EXECUTABLE}"
        -i "${CMAKE_SOURCE_DIR}"
        -o "${MERC_DOCS_OUTPUT_DIR}"
        --overwrite
    WORKING_DIRECTORY "${CMAKE_SOURCE_DIR}"
    COMMENT "Generating MERC documentation with Flash -> ${MERC_DOCS_OUTPUT_DIR}"
    VERBATIM
)

set_target_properties(merc_docs PROPERTIES FOLDER "MERC/Docs")
