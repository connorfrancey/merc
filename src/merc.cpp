#include <MERC/merc.h>

namespace merc
{

std::string_view version() noexcept
{
    return MERC_VERSION_STRING;
}

} // namespace merc
