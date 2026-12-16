# Sourced by verify.sh and gen.sh (not run directly).
# Locate a .NET runtime for Dafny, and make sure the pinned Dafny
# toolchain is present, fetching it on first run.

export DOTNET_ROLL_FORWARD=LatestMajor

if ! command -v dotnet >/dev/null 2>&1; then
  for d in "${DOTNET_ROOT:-}" "$HOME/.dotnet" /usr/share/dotnet /usr/local/share/dotnet /opt/dotnet; do
    if [ -n "$d" ] && [ -f "$d/dotnet" ] && [ -x "$d/dotnet" ]; then
      export DOTNET_ROOT="$d"
      export PATH="$d:$PATH"
      break
    fi
  done
fi

if [ ! -x ./tools/dafny/dafny ]; then
  ./tools/fetch-dafny.sh
fi
