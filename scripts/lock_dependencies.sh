#!/usr/bin/env bash
# Regenerate requirements.lock and requirements-dev.lock from the hand-edited
# requirements.txt and requirements-dev.txt.
#
#   scripts/lock_dependencies.sh            pin every package to the version
#                                           installed in .venv -- what the
#                                           suite last passed with
#   scripts/lock_dependencies.sh --upgrade  resolve the newest versions the
#                                           .txt bounds allow; then install the
#                                           new lock and run the suite before
#                                           committing it
#
# Each lock is universal (one file for Linux and macOS, with environment
# markers), hashed (install with --require-hashes), and resolved for the
# Python minor version in .python-version. Needs network: hashes are read from
# the package index.
set -euo pipefail
cd "$(dirname "$0")/.."

PY="${PYTHON:-.venv/bin/python}"
UV="${UV:-.venv/bin/uv}"
PYVER="$(tr -d '[:space:]' < .python-version)"

args=(--universal --python-version "$PYVER" --generate-hashes --quiet
      --custom-compile-command "scripts/lock_dependencies.sh")
mode="upgraded to the newest versions the bounds allow"
if [[ "${1:-}" != "--upgrade" ]]; then
  constraints="$(mktemp)"
  trap 'rm -f "$constraints"' EXIT
  "$PY" -m pip freeze --exclude-editable > "$constraints"
  args+=(--constraint "$constraints")
  mode="pinned to the versions installed in .venv"
fi

for name in requirements requirements-dev; do
  "$UV" pip compile "$name.txt" "${args[@]}" --output-file "$name.lock"
  # The constraints file is a temp path; its "-c /tmp/..." provenance notes
  # would make every regeneration differ though no version did.
  grep -v '^    #   -c ' "$name.lock" > "$name.lock.tmp" && mv "$name.lock.tmp" "$name.lock"
done
echo "wrote requirements.lock and requirements-dev.lock (Python $PYVER, $mode)"
