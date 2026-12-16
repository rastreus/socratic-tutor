#!/usr/bin/env bash
# One-command verification of the whole socratic-tutor system:
#   1. the Dafny proofs (model/Tutor.dfy)
#   2. the Dafny scenario checks (Tutor.dfy's Main, executed)
#   3. the Dafny -> Python codegen, refreshed from the proved model
#   4. the Python validator's test suite
# Run from anywhere; exits non-zero if any layer fails.
# First run fetches the pinned Dafny toolchain (tools/fetch-dafny.sh)
# and needs a .NET runtime on PATH or in a standard location.
set -euo pipefail
cd "$(dirname "$0")"
. ./tools/env.sh

DAFNY=./tools/dafny/dafny

echo "== Dafny proofs =="
"$DAFNY" verify model/Tutor.dfy

echo "== Dafny scenario checks =="
# `dafny run` leaves build artifacts next to the model; clean them up.
trap 'rm -rf model/Tutor model/Tutor.cs model/Tutor.deps.json model/Tutor.dll model/Tutor.pdb model/Tutor.runtimeconfig.json model/Tutor.csproj model/obj model/bin' EXIT
"$DAFNY" run model/Tutor.dfy

echo "== Dafny -> Python codegen =="
# Regenerate tutor_check/_gen from the model so the differential tests
# run against code compiled from the current proved model.
./gen.sh

echo "== Python validator tests =="
if command -v uv >/dev/null 2>&1; then
  uv run --with pytest python -m pytest tests/ -q
elif [ -x "$HOME/.local/bin/uv" ]; then
  "$HOME/.local/bin/uv" run --with pytest python -m pytest tests/ -q
else
  python3 -m pytest tests/ -q
fi

echo "== all layers green =="
