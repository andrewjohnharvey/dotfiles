#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m unittest discover -s tests -v
bash -n private_dot_local/bin/executable_huginn-mup
bash -n private_dot_local/bin/executable_mup
bash -n .chezmoitemplates/thor/bashrc
shellcheck private_dot_local/bin/executable_mup private_dot_local/bin/executable_huginn-mup
shellcheck tests/validate.sh tests/install-hooks.sh tests/hooks/*
