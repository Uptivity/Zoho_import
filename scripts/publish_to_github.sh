#!/usr/bin/env bash
set -euo pipefail

# Publish this repository to GitHub under Uptivity/Zoho_import
# Requirements:
# - env var GITHUB_TOKEN with 'repo' scope and org permission to create repos
# - curl, git
#
# Usage:
#   bash scripts/publish_to_github.sh [private|public]
#
VISIBILITY="${1:-private}"
OWNER="Uptivity"
REPO="Zoho_import"

if [[ -z "${GITHUB_TOKEN:-}" ]]; then
  echo "Error: GITHUB_TOKEN not set" >&2
  exit 1
fi

# Create the repo (no-op if it already exists)
echo "Creating repo ${OWNER}/${REPO} (${VISIBILITY})..."
HTTP_STATUS=$(curl -sS -o /tmp/gh_create_repo.json -w "%{http_code}" \
  -H "Authorization: token ${GITHUB_TOKEN}" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/orgs/${OWNER}/repos \
  -d "{\"name\":\"${REPO}\",\"private\":$([[ "${VISIBILITY}" == "private" ]] && echo true || echo false)}")

if [[ "${HTTP_STATUS}" == "201" ]]; then
  echo "Repository created."
elif [[ "${HTTP_STATUS}" == "422" ]]; then
  echo "Repository likely exists; continuing to push."
else
  echo "Warning: unexpected status ${HTTP_STATUS}; details:" >&2
  cat /tmp/gh_create_repo.json >&2 || true
fi

REMOTE_URL="https://github.com/${OWNER}/${REPO}.git"
if ! git remote | grep -q "origin"; then
  git remote add origin "${REMOTE_URL}" || true
else
  git remote set-url origin "${REMOTE_URL}" || true
fi

git branch -M main || true
echo "Pushing to ${REMOTE_URL}..."
git push -u origin main
echo "Done."

