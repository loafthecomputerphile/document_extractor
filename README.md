# pywebview quick start

A minimal desktop starter: `uv`-managed Python backend in a pywebview window, a Preact + shadcn + Tailwind frontend, and a PyCrucible bundle command that actually ships the built UI.

## Requirements

- Python 3.11+ and [uv](https://docs.astral.sh/uv/)
- Node 20.19+ and npm
- Windows: Edge WebView2 Runtime (installed on most Windows 11 machines)

## Quick start

```bat
setup.bat
dev.bat
```

`setup.bat` creates `.venv` + `uv.lock`, installs the frontend dependencies, adds the shadcn components, and builds the UI once. `dev.bat` starts Vite in a second window and opens the pywebview host against it.

Click **Ping** (expect `pong`) and **Increment**, then visit `#/about` to see the component demo.

## Adding a Python module

Edit `requirements.txt`, then run:

```bat
deps.bat
```

That folds the file into `pyproject.toml` and `uv.lock` with `uv add -r`. `uv add <package>` does the same thing directly. Both are in PyCrucible's include list, so the bundle uses identical versions.

## Building the desktop app

```bat
build.bat
```

This rebuilds the UI and produces `app\launcher.exe`. **PyCrucible does not build the frontend** — always use `build.bat` after changing `web/src`.

## Layout

```
main.py                thin entrypoint, __file__-based paths
src/quickstart/        backend + js_api bridge
web/src/               Preact app, signals state, wouter hash routes
web/dist/              built UI (served by pywebview's local HTTP server)
pyproject.toml         uv project + PyCrucible include/exclude config
requirements.txt       editable list of Python modules
```

## Notes

- In built-app mode pywebview serves `web/dist/index.html` through its built-in Bottle server; `base: "./"` in Vite and the `.js` MIME registration in `app.py` are required for that to work on Windows. `dev.bat` points pywebview at the Vite dev server instead, so pywebview does no serving in dev mode.
- PyCrucible is a source bundler, not a freezer. The default bundle embeds a `uv` executable, so the target machine does not need `uv` on PATH; it still needs network or a warm uv cache, the WebView2 Runtime, and write access beside the executable for `pycrucible_payload`. (`--no-uv-embed` would drop the bundled uv.)
- `pyproject.toml` is auto-copied by PyCrucible as the detected manifest; adding it to `include` causes a duplicate-file error.
- PyCrucible + pywebview is not an officially tested combination. Test the launcher from a directory other than this one (`build.bat` output should work from anywhere).
