#!/usr/bin/env sh
# DRAGON bootstrap installer (Linux/macOS). Dry-run by default; pass --write to apply.
set -eu
ROOT="$(cd "$(dirname "$0")" && pwd)"
BIN_DIR="${DRAGON_BIN_DIR:-$HOME/.dragon/bin}"
PLATFORMS="${DRAGON_PLATFORMS:-auto}"
PROJECT=""
WRITE=0
UNINSTALL=0
for arg in "$@"; do
  case "$arg" in
    --write) WRITE=1 ;;
    --dry-run) WRITE=0 ;;
    --uninstall) UNINSTALL=1 ;;
    --project=*) PROJECT="${arg#--project=}" ;;
    --platforms=*) PLATFORMS="${arg#--platforms=}" ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done
[ -f "$ROOT/dragon_cli/cli.py" ] || { echo "DRAGON package not found under $ROOT" >&2; exit 2; }
PYTHON="${DRAGON_PYTHON:-$(command -v python3 || true)}"
[ -n "$PYTHON" ] || { echo "Python 3.10+ required. Set DRAGON_PYTHON." >&2; exit 2; }
VER="$("$PYTHON" -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
case "$VER" in 3.1[0-9]|3.[2-9][0-9]) : ;; *) echo "Python 3.10+ required, found $VER" >&2; exit 2 ;; esac
LAUNCHER="$BIN_DIR/dragon"
echo "root:      $ROOT"
echo "python:    $PYTHON ($VER)"
echo "launcher:  $LAUNCHER"
if [ "$UNINSTALL" = 1 ]; then
  if [ -f "$LAUNCHER" ] && grep -q "DRAGON managed launcher" "$LAUNCHER"; then
    if [ "$WRITE" = 1 ]; then rm -f "$LAUNCHER"; echo "removed $LAUNCHER"; else echo "would remove $LAUNCHER"; fi
  fi
  exit 0
fi
if [ "$WRITE" = 0 ]; then
  echo "DRY_RUN: pass --write to create the launcher."
  exit 0
fi
mkdir -p "$BIN_DIR"
tmp="$LAUNCHER.tmp.$$"
{
  echo '#!/usr/bin/env sh'
  echo '# DRAGON managed launcher'
  echo "DRAGON_ROOT='$ROOT'"
  echo "export DRAGON_ROOT"
  echo "PYTHONPATH=\"\$DRAGON_ROOT\${PYTHONPATH:+:\$PYTHONPATH}\""
  echo "export PYTHONPATH"
  echo "exec '$PYTHON' -m dragon_cli \"\$@\""
} > "$tmp"
chmod 755 "$tmp"
mv "$tmp" "$LAUNCHER"
echo "installed $LAUNCHER"
if [ -n "$PROJECT" ]; then
  exec "$PYTHON" -m dragon_cli install --project "$PROJECT" --platform "$PLATFORMS" --write
fi
echo "Add $BIN_DIR to PATH, or run: $LAUNCHER doctor"
