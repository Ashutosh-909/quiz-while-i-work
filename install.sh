#!/usr/bin/env sh
# Bootstrap installer for quiz-while-i-work (no clone needed).
#
# Downloads install.py to a temp file and runs it against the current directory.
# All arguments are forwarded to install.py.
#
# One-liner from your repo root:
#   curl -fsSL https://raw.githubusercontent.com/Ashutosh-909/quiz-while-i-work/main/install.sh | sh
#
# With arguments (note the -s -- separator when piping):
#   curl -fsSL .../install.sh | sh -s -- --platform vscode

set -eu

REPO_RAW="https://raw.githubusercontent.com/Ashutosh-909/quiz-while-i-work/main"
INSTALLER_URL="$REPO_RAW/install.py"

if command -v python3 >/dev/null 2>&1; then
    PY=python3
elif command -v python >/dev/null 2>&1; then
    PY=python
else
    echo "ERROR: Python 3.8+ is required but was not found on PATH." >&2
    exit 1
fi

TMP="$(mktemp -t qwiw-install.XXXXXX.py 2>/dev/null || mktemp)"
trap 'rm -f "$TMP"' EXIT

echo "Downloading installer..."
if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$INSTALLER_URL" -o "$TMP"
elif command -v wget >/dev/null 2>&1; then
    wget -qO "$TMP" "$INSTALLER_URL"
else
    echo "ERROR: need curl or wget to download the installer." >&2
    exit 1
fi

# When run standalone the installer fetches the skill from its SKILL_URL.
exec "$PY" "$TMP" "$@"
