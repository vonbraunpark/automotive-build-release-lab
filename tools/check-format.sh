#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
find lib service tests -type f \( -name '*.h' -o -name '*.cpp' \) -print0 | xargs -0 clang-format --dry-run --Werror
