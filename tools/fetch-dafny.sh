#!/usr/bin/env bash
# Fetch the pinned Dafny toolchain into tools/dafny/ (gitignored).
# Dafny is the one external dependency of the proof layer; the release
# is pinned so a green run means the same thing on every machine.
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION=4.11.0

if [ -x tools/dafny/dafny ]; then
  echo "Dafny already present in tools/dafny — nothing to fetch."
  exit 0
fi

os="$(uname -s)"
arch="$(uname -m)"
case "$os/$arch" in
  Linux/x86_64)  asset="dafny-${VERSION}-x64-ubuntu-22.04.zip" ;;
  Darwin/arm64)  asset="dafny-${VERSION}-arm64-macos-13.zip" ;;
  Darwin/x86_64) asset="dafny-${VERSION}-x64-macos-13.zip" ;;
  *)
    echo "No prebuilt Dafny ${VERSION} asset is published for $os/$arch." >&2
    echo "Install Dafny ${VERSION} yourself (https://github.com/dafny-lang/dafny/releases/tag/v${VERSION})" >&2
    echo "and place or symlink it at tools/dafny so tools/dafny/dafny runs." >&2
    exit 1
    ;;
esac

command -v curl >/dev/null 2>&1 || { echo "curl is required to fetch Dafny." >&2; exit 1; }
command -v unzip >/dev/null 2>&1 || { echo "unzip is required to fetch Dafny." >&2; exit 1; }

url="https://github.com/dafny-lang/dafny/releases/download/v${VERSION}/${asset}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

echo "Fetching Dafny ${VERSION} (${asset})..."
curl -fsSL "$url" -o "$tmp/dafny.zip"
unzip -q "$tmp/dafny.zip" -d "$tmp/unzipped"
mkdir -p tools/dafny
cp -r "$tmp/unzipped/dafny/." tools/dafny/
chmod +x tools/dafny/dafny
echo "Dafny ${VERSION} installed at tools/dafny."
