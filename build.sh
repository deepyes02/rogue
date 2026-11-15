#!/usr/bin/env bash
#
# build.sh — compile Rogue into a single binary, version it, and install it
# into the user's bin directory so `rogue` runs from anywhere.
#
# Usage:
#   ./build.sh                          # use version from pyproject.toml
#   ROGUE_VERSION=1.0.1 ./build.sh      # override the version
#   ROGUE_BIN_DIR=~/bin ./build.sh      # override the install directory
#
# Outputs:
#   build/rogue-<version>.zip           # versioned artifact (binary inside)
#   $ROGUE_BIN_DIR/rogue                # installed executable (replaced each run)
#
set -euo pipefail

# Resolve the home directory even if HOME is unset (e.g. non-interactive
# shells). Bash falls back to the passwd database for bare `~` when HOME is
# empty, so this keeps `$HOME/...` paths working everywhere.
if [[ -z "${HOME:-}" ]]; then
    HOME="$(cd ~ && pwd)"
fi

# Resolve the project root (directory containing this script), regardless of
# where the script is invoked from.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
APP_NAME="rogue"
ENTRY_POINT="main.py"

# Version: allow explicit override, otherwise read from pyproject.toml.
if [[ -n "${ROGUE_VERSION:-}" ]]; then
    VERSION="$ROGUE_VERSION"
else
    VERSION="$(sed -n 's/^version[[:space:]]*=[[:space:]]*"\([^"]*\)"/\1/p' pyproject.toml | head -n 1)"
    if [[ -z "$VERSION" ]]; then
        echo "Error: could not determine version from pyproject.toml" >&2
        echo "       Set ROGUE_VERSION=... and retry." >&2
        exit 1
    fi
fi

# Install location for the compiled binary (added to PATH in ~/.zshrc).
BIN_DIR="${ROGUE_BIN_DIR:-$HOME/Desktop/bin}"

# ---------------------------------------------------------------------------
# Locate `uv` (used to sync dependencies into the project venv)
# ---------------------------------------------------------------------------
resolve_uv() {
    if [[ -n "${UV:-}" && -x "${UV:-}" ]]; then
        echo "$UV"
        return 0
    fi
    for candidate in \
        "$(command -v uv 2>/dev/null)" \
        "/opt/homebrew/bin/uv" \
        "$HOME/.local/bin/uv" \
        "$HOME/.cargo/bin/uv"; do
        if [[ -n "$candidate" && -x "$candidate" ]]; then
            echo "$candidate"
            return 0
        fi
    done
    return 1
}

if ! UV="$(resolve_uv)"; then
    echo "Error: uv not found on PATH or in common locations." >&2
    echo "       Install it from https://docs.astral.sh/uv/" >&2
    exit 1
fi

# ---------------------------------------------------------------------------
# Locate the project virtualenv Python and ensure system tools are on PATH.
#
# `uv run` replaces PATH with only the venv bin dir, which breaks PyInstaller's
# need to shell out to macOS tools (`arch`, `otool`, `codesign`, ...). So we
# invoke PyInstaller via the venv Python directly and prepend the system bin
# directories ourselves.
# ---------------------------------------------------------------------------
VENV_PYTHON="$SCRIPT_DIR/.venv/bin/python"
if [[ ! -x "$VENV_PYTHON" ]]; then
    echo "Error: virtualenv Python not found at $VENV_PYTHON" >&2
    echo "       Run: uv sync" >&2
    exit 1
fi

export PATH="/usr/bin:/bin:/usr/sbin:/sbin:$SCRIPT_DIR/.venv/bin:${PATH:-}"

echo "======================================================================"
echo "  Building $APP_NAME v$VERSION"
echo "  uv:        $UV"
echo "  python:    $VENV_PYTHON"
echo "  entry:     $ENTRY_POINT"
echo "  install:   $BIN_DIR"
echo "======================================================================"

# ---------------------------------------------------------------------------
# 1. Sync dependencies so PyInstaller is present in the venv
# ---------------------------------------------------------------------------
echo ""
echo "[1/4] Syncing dependencies ..."
"$UV" sync --quiet

# ---------------------------------------------------------------------------
# 2. Compile to a single-file binary (PyInstaller -> dist/rogue)
# ---------------------------------------------------------------------------
echo ""
echo "[2/4] Compiling $APP_NAME ..."
"$VENV_PYTHON" -m PyInstaller \
    --onefile \
    --name "$APP_NAME" \
    --clean \
    --noconfirm \
    "$ENTRY_POINT"

# ---------------------------------------------------------------------------
# 3. Stage a versioned archive into ./build
# ---------------------------------------------------------------------------
echo ""
echo "[3/4] Staging build/$APP_NAME-$VERSION.zip ..."
mkdir -p "$SCRIPT_DIR/build"
(
    cd "$SCRIPT_DIR/dist"
    zip -q -9 "$SCRIPT_DIR/build/$APP_NAME-$VERSION.zip" "$APP_NAME"
)

# ---------------------------------------------------------------------------
# 4. Extract the binary into the bin dir (replace any previous version)
# ---------------------------------------------------------------------------
echo ""
echo "[4/4] Installing $APP_NAME -> $BIN_DIR/$APP_NAME ..."
mkdir -p "$BIN_DIR"
unzip -o -q "$SCRIPT_DIR/build/$APP_NAME-$VERSION.zip" -d "$BIN_DIR"
chmod +x "$BIN_DIR/$APP_NAME"

echo ""
echo "======================================================================"
echo "  Done."
echo "  Artifact: $SCRIPT_DIR/build/$APP_NAME-$VERSION.zip"
echo "  Binary:   $BIN_DIR/$APP_NAME"
echo "  Run it:   $APP_NAME   (from any directory)"
echo "======================================================================"
