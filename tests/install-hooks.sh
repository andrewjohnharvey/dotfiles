#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
common=$(git rev-parse --path-format=absolute --git-common-dir)
hooks="$common/dotfiles-hooks"
alias_value=$(python3 -c 'import shlex, sys; print("!exec " + shlex.quote(sys.argv[1]))' "$hooks/local-check")
current=$(git config --get core.hooksPath || true)
existing=$(git config --get alias.local-check || true)
if [[ -n $current && $current != "$hooks" ]] || [[ -n $existing && $existing != "$alias_value" ]]; then
    echo 'Existing hook manager or local-check alias detected. No changes made.' >&2
    exit 1
fi
if [[ -z $current ]]; then
    for hook in "$common"/hooks/*; do
        if [[ -f $hook && -x $hook && $hook != *.sample ]]; then
            echo 'Existing Git hooks detected. No changes made.' >&2
            exit 1
        fi
    done
fi
umask 077
mkdir -p "$hooks/passed"
for name in pre-commit pre-push local-check; do
    install -m 700 "tests/hooks/$name" "$hooks/$name"
done
find "$hooks/passed" -type f -delete
git config --local alias.local-check "$alias_value"
git config --local core.hooksPath "$hooks"
