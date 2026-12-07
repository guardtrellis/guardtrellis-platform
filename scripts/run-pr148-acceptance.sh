#!/usr/bin/env bash
# Run this catalogue against a PR revision in a dedicated, reusable test checkout.
set -euo pipefail

catalogue=$(cd "$(dirname "$0")/.." && pwd)
checkout=${1:?Usage: run-pr148-acceptance.sh TEST_CHECKOUT [PRODUCT_REPOSITORY [REF]]}
source_repo=${2:-https://github.com/guardtrellis/guardtrellis.git}
ref=${3:-refs/pull/148/head}
if [[ -d "$source_repo" ]]; then
  source_repo=$(cd "$source_repo" && pwd)
fi
runner=$(git -C "$catalogue" rev-parse HEAD)
if [[ ! -e "$checkout" ]]; then
  mkdir "$checkout"
  git init -q "$checkout"
  git -C "$checkout" config --local guardtrellis.acceptanceCheckout pr148
  printf '/acceptance-reports/\n' >> "$checkout/.git/info/exclude"
fi
cd "$checkout"
if [[ ! -d .git || "$(git config --local --get guardtrellis.acceptanceCheckout || :)" != pr148 ]]; then
  echo "Choose a new directory or a checkout previously created by this command." >&2
  exit 2
fi
# mkdir is atomic even if two processes start against the same checkout.
if ! mkdir .git/acceptance-running; then
  echo "This checkout is in use. After an interrupted run, check for another process before removing .git/acceptance-running." >&2
  exit 2
fi
trap 'rmdir .git/acceptance-running' EXIT
if [[ -n "$(git status --porcelain)" ]]; then
  echo "The test checkout has local changes. Choose a new directory or preserve your changes first." >&2
  exit 2
fi

git fetch -q --no-tags --update-shallow "$source_repo" "$ref"
candidate=$(git rev-parse 'FETCH_HEAD^{commit}')
git switch -q --detach "$candidate"
git fetch -q --no-tags --update-shallow "$catalogue" "$runner"
paths=('scripts/acceptance*.py' 'tests/platform/test_acceptance*.py'
       'sdk/tests/contracts/test_acceptance*.py' tests/acceptance
       docs/spec/acceptance.md docs/acceptance-traceability.md)
git restore --source="$runner" --staged --worktree -- "${paths[@]}"
if ! git diff --cached --quiet --diff-filter=MD; then
  echo "Catalogue files overlap changed product files. Review the staged diff in this test checkout." >&2
  exit 2
fi
git -c commit.gpgsign=false -c user.name='GuardTrellis Acceptance' \
  -c user.email='acceptance@example.invalid' commit -q --allow-empty \
  -m "Run catalogue $runner against product $candidate"

printf 'Product %s\nCatalogue %s\n' "$candidate" "$runner"
export GT_TOOLS_DIR="${GT_TOOLS_DIR:-$PWD/acceptance-reports/workflow-tools}"
python3 scripts/acceptance.py
