#include <MERC/merc.h>

#include <gtest/gtest.h>

TEST(MercSmokeTest, VersionIsNonEmpty)
{
    EXPECT_FALSE(merc::version().empty());
    EXPECT_EQ(merc::version(), MERC_VERSION_STRING);
}
