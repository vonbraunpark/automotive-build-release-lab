#!/usr/bin/env bash
set -euo pipefail
printf 'STABLE_GIT_COMMIT %s\n' "$(git rev-parse HEAD)"
