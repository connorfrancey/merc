# ======================================================================================================================
# Unit Tests (GoogleTest + CTest)
# ======================================================================================================================
include(GoogleTest)

add_executable(merc_tests
    test_smoke.cpp
)

merc_configure_target(merc_tests FOLDER "MERC/Tests")

target_link_libraries(merc_tests PRIVATE
    MERC::MERC
    MERC::compiler_options
    GTest::gtest
    GTest::gtest_main
    GTest::gmock
)

gtest_discover_tests(merc_tests
    DISCOVERY_TIMEOUT 30
)
