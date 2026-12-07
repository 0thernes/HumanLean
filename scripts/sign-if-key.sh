#!/bin/sh
# Signs the current commit only when a GPG or SSH signing key is already configured.
# Does not generate a key.
set -eu
if git config --get user.signingkey >/dev/null 2>&1 || [ -n "${GIT_SSH_COMMAND:-}" ]; then
  git commit --amend --no-edit -S
else
  echo "No signing key is configured. Commit signing is requires-Alex."
  exit 2
fi
