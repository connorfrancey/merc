# =============================================================================
# Core dependencies
# =============================================================================

set(SPDLOG_VERSION v1.17.0)          # Logging
set(FMT_VERSION 12.2.1)              # Formatting

set(GLAZE_VERSION v9.1.0)            # Fast JSON/serialization
set(UNORDEREDDENSE_VERSION v5.3.3)   # Fast hash maps and sets
set(MAGICENUM_VERSION v0.10.0)       # Enum reflection
set(RAPIDHASH_VERSION rapidhash_v3)  # Fast 64-bit hashing

set(TRACY_VERSION v0.15.0)           # Profiling


# =============================================================================
# Memory
# =============================================================================

set(MIMALLOC_VERSION v3.7.1)         # Optional allocator


# =============================================================================
# Microsoft DirectX utilities
# =============================================================================

set(DIRECTXMATH_VERSION jun2026)     # SIMD math
set(DIRECTXMESH_VERSION may2026)     # Mesh processing
set(DIRECTXTEX_VERSION may2026)      # Texture processing


# =============================================================================
# Asset processing
# =============================================================================

set(MESHOPTIMIZER_VERSION v1.3)      # Mesh optimization
set(STB_TAG 6b5799bae8a1fe3792691ef4b72ae26434c3e799) # Image utilities


# =============================================================================
# Compression
# =============================================================================

set(ZLIBNG_VERSION 2.3.3)            # zlib-compatible compression


# =============================================================================
# ImGui tooling
# =============================================================================

set(IMGUI_VERSION v1.93.1)           # Immediate-mode GUI
set(IMGUIZMO_VERSION 1.10)           # Gizmos
set(IMPLOT_VERSION v1.1)             # Plotting
set(ICONFONTCPPHEADERS_TAG 210b5a399a64270674560d633638952d1e8d804d)
set(IMRAD_VERSION master)            # ImRAD visual UI designer runtime header (imrad.h)


# =============================================================================
# Python integration
# =============================================================================

set(PYBIND11_VERSION v3.1.0)         # Python bindings


# =============================================================================
# Mirage / Unreal integration
# =============================================================================

set(MIRAGEHOOK_TAG 622af23ac800d949ee09d65d36dbed92e84f2e8d)
set(UNREALLIB_TAG cadd433d8bf14bfd76c8ba8015f6cd19221b0abc)


# =============================================================================
# Testing and benchmarking
# =============================================================================

set(GOOGLETEST_VERSION v1.18.0)
set(GOOGLEBENCH_VERSION v1.10.0)
