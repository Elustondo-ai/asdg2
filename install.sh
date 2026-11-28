#!/bin/sh
# Install the asdg command for this developer from this asdg2 checkout. Safe to run again.
# Finds Python 3.9+ (3.11+ preferred) and Git, then hands over to asdg2/tools/install_command.py.
set -eu
cd "$(dirname "$0")"

platform_help() {
  case "$(uname -s)" in
    Darwin) echo "  macOS: brew install $1   (or install it from $2)" ;;
    Linux)  echo "  Debian or Ubuntu: sudo apt install $3"
            echo "  Fedora: sudo dnf install $3      Arch: sudo pacman -S $3" ;;
    *)      echo "  ASDG supports macOS and Linux; on Windows, run it inside WSL." ;;
  esac
}

if ! command -v git >/dev/null 2>&1; then
  echo "ASDG needs Git, which was not found. Install it, then run ./install.sh again:"
  platform_help git "https://git-scm.com/download/mac" git
  exit 1
fi

found="" fallback=""
for candidate in python3 python3.13 python3.12 python3.11 python3.10 python3.9; do
  path=$(command -v "$candidate" 2>/dev/null) || continue
  if "$path" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then found=$path; break; fi
  if [ -z "$fallback" ] && "$path" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then fallback=$path; fi
done
[ -n "$found" ] || found=$fallback
if [ -z "$found" ]; then
  echo "ASDG needs Python 3.9 or newer (3.11 or newer recommended). Install it, then run ./install.sh again:"
  platform_help python@3.12 "https://www.python.org/downloads/macos/" python3
  exit 1
fi

exec "$found" -B asdg2/tools/install_command.py --python "$found" "$@"
