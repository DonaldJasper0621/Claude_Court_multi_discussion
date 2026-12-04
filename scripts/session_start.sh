#!/usr/bin/env bash
# Orientation for a new session: current phase, latest handoff, what changed since.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== Current phase"
grep -m1 -B0 -A0 'NOW' docs/PLAN.md || echo "(no phase marked NOW in docs/PLAN.md)"

latest=$(ls -1 docs/handoffs/*.md 2>/dev/null | sort | tail -n1 || true)
if [ -n "${latest}" ]; then
  echo
  echo "== Latest handoff: ${latest}"
  sed -n '1,8p' "${latest}"
  since=$(git log -1 --format=%H -- "${latest}")
  echo
  echo "== Commits since that handoff"
  git log --oneline "${since}..HEAD" | head -20 || true
fi

echo
echo "== Working tree"
git status --short | head -20
echo
echo "Read next: docs/PLAN.md, ${latest:-docs/handoffs/}, docs/DECISIONS.md"
