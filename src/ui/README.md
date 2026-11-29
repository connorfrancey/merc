# MERC ImGui UI (ImRAD)

UI windows and developer overlays in `src/ui/` are designed with **[ImRAD](https://github.com/tpecholt/imrad)**.

- **Runtime helper:** `imrad.h` is provided automatically via CPM (`imrad::imrad`) and compiled once in `src/ui/imrad_impl.cpp` (`IMRAD_H_IMPLEMENTATION` + `IMRAD_WITH_FMT`).
- **Bi-directional workflow:** Open any generated `.h`/`.cpp` pair in ImRAD to visually edit layout, bindings, and styles without losing custom C++ event handlers.
- **Launch designer:**
  ```powershell
  uv run merc ui
  ```
