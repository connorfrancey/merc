# ======================================================================================================================
# Install & CMake Package Export Rules
# ======================================================================================================================
include_guard(GLOBAL)

include(GNUInstallDirs)
include(CMakePackageConfigHelpers)

set(MERC_INSTALL_CMAKEDIR "${CMAKE_INSTALL_LIBDIR}/cmake/MERC")

install(TARGETS MERC
    EXPORT MERCTargets
    RUNTIME DESTINATION "${CMAKE_INSTALL_BINDIR}"
    LIBRARY DESTINATION "${CMAKE_INSTALL_LIBDIR}"
    ARCHIVE DESTINATION "${CMAKE_INSTALL_LIBDIR}"
    INCLUDES DESTINATION "${CMAKE_INSTALL_INCLUDEDIR}"
)

install(DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}/include/MERC"
    DESTINATION "${CMAKE_INSTALL_INCLUDEDIR}"
    FILES_MATCHING PATTERN "*.h" PATTERN "*.hpp"
)

install(FILES "${MERC_GENERATED_INCLUDE_DIR}/MERC/version.h"
    DESTINATION "${CMAKE_INSTALL_INCLUDEDIR}/MERC"
)

install(EXPORT MERCTargets
    FILE MERCTargets.cmake
    NAMESPACE MERC::
    DESTINATION "${MERC_INSTALL_CMAKEDIR}"
)

configure_package_config_file(
    "${CMAKE_CURRENT_SOURCE_DIR}/cmake/MERCConfig.cmake.in"
    "${CMAKE_CURRENT_BINARY_DIR}/MERCConfig.cmake"
    INSTALL_DESTINATION "${MERC_INSTALL_CMAKEDIR}"
    NO_SET_AND_CHECK_MACRO
    NO_CHECK_REQUIRED_COMPONENTS_MACRO
)

write_basic_package_version_file(
    "${CMAKE_CURRENT_BINARY_DIR}/MERCConfigVersion.cmake"
    VERSION "${PROJECT_VERSION}"
    COMPATIBILITY SameMajorVersion
)

install(FILES
    "${CMAKE_CURRENT_BINARY_DIR}/MERCConfig.cmake"
    "${CMAKE_CURRENT_BINARY_DIR}/MERCConfigVersion.cmake"
    DESTINATION "${MERC_INSTALL_CMAKEDIR}"
)
