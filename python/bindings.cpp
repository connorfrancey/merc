#include <MERC/merc.h>

#include <pybind11/pybind11.h>

namespace py = pybind11;

PYBIND11_MODULE(_merc, m)
{
    m.doc() = "Mirror's Edge Runtime Core (MERC) Python bindings";
    m.def("version", &merc::version, "Return the MERC version string");
}
