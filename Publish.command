#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
command -v git >/dev/null || { echo "Install Git first."; exit 1; }
command -v gh >/dev/null || { echo "Install GitHub CLI from https://cli.github.com or run brew install gh, then retry."; exit 1; }
gh auth status --hostname github.com >/dev/null 2>&1 || gh auth login --hostname github.com --web --git-protocol https --scopes workflow
owner=$(gh api user --jq .login)
name="${1:-thaparsathi-ucs551}"
[[ "$name" =~ ^[a-zA-Z0-9_-]+$ ]] || exit 1
if [[ ! -d .git ]]; then
  if [[ ! -f ../source.bundle ]]; then echo 'Keep the extracted folder and source.bundle together.'; exit 1; fi
  git init -b main
  git fetch ../source.bundle main
  git reset --mixed FETCH_HEAD
fi
if ! git diff --quiet HEAD; then echo "Tracked files changed. Review and commit your changes before publishing."; exit 1; fi
if git remote get-url origin >/dev/null 2>&1; then
 echo "This folder already has a remote. Check git remote -v before pushing."; exit 1
fi
echo "Creating a private repository at https://github.com/$owner/$name using committed files only."
gh auth setup-git
gh repo create "$owner/$name" --private --source=. --remote=origin --push
echo "Select $owner/$name at https://vercel.com/new and import the repository root."
if command -v open >/dev/null; then open https://vercel.com/new; fi
