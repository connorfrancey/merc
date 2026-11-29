# ======================================================================================================================
# Python Bindings (pybind11)
# ======================================================================================================================
pybind11_add_module(_merc MODULE
    bindings.cpp
)

merc_configure_target(_merc FOLDER "MERC/Python")

target_link_libraries(_merc PRIVATE
    MERC::MERC
    MERC::compiler_options
)
