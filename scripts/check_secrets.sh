#!/bin/sh
set -eu
# Modest pattern-based gate; it is not proof that no secret exists.
# Only tracked files are scanned, and credential candidates are never printed.
if git grep --cached -qE -e '-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|AKIA[A-Z0-9]{16}' -- . ':!scripts/check_secrets.sh'; then
  echo 'Possible credential in tracked files. Inspect locally before continuing.' >&2
  exit 1
else
  case $? in
    1) exit 0 ;;
    *) exit 2 ;;
  esac
fi
