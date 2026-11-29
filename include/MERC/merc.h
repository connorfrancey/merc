#pragma once

#include <MERC/export.h>
#include <MERC/version.h>

#include <string_view>

namespace merc
{

MERC_API std::string_view version() noexcept;

} // namespace merc
