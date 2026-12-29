#!/bin/bash
# Uploads this project to a new GitHub repository (run on macOS: double-click).
cd "$(dirname "$0")" || exit 1
echo "=== Group 06 Cold Chain -> GitHub ==="

if ! xcode-select -p >/dev/null 2>&1; then
  echo "Git is not installed. A macOS window will offer to install it."
  echo "Click Install, wait until it finishes, then double-click this file again."
  xcode-select --install
  read -r -p "Press Enter to close..."; exit 1
fi

if [ -z "$(git config --global user.name)" ]; then
  read -r -p "Your name for commits (e.g. Umarxoja Botirxojayev): " NAME
  git config --global user.name "$NAME"
fi
if [ -z "$(git config --global user.email)" ]; then
  read -r -p "Email of your GitHub account: " EMAIL
  git config --global user.email "$EMAIL"
fi

if [ ! -d .git ]; then
  git init -q -b main
fi

git add -A
if git diff --cached --name-only | grep -E '(^|/)\.env$|\.db$|^\.venv/' ; then
  echo "STOP: secret or local files are staged (see above). Nothing was uploaded."
  read -r -p "Press Enter to close..."; exit 1
fi
if ! git diff --cached --quiet; then
  if git rev-parse --verify -q HEAD >/dev/null; then
    MSG="Update docs: team GitHub links and repository link"
  else
    MSG="Cold chain monitoring: MQTT over TLS, Flask dashboard, tests, Docker, Jenkins, RAG agent"
  fi
  git commit -q -m "$MSG"
fi
echo "Files in the commit: $(git ls-files | wc -l | tr -d ' ')"
git log --oneline -3

if ! git remote get-url origin >/dev/null 2>&1; then
  echo
  echo "1) A browser page will open: github.com/new"
  echo "   Repository name: group06-coldchain   Visibility: Public"
  echo "   Do NOT tick 'Add a README'. Click 'Create repository'."
  echo "2) Copy the HTTPS address it shows, e.g. https://github.com/USER/group06-coldchain.git"
  open "https://github.com/new"
  read -r -p "Paste the repository address here and press Enter: " URL
  git remote add origin "$URL"
fi

echo
echo "Uploading... If asked: Username = your GitHub login,"
echo "Password = a personal access token (github.com/settings/tokens), not your normal password."
if git push -u origin main; then
  echo; echo "Done: $(git remote get-url origin | sed 's/\.git$//')"
else
  echo; echo "Upload failed. Read the message above."
fi
read -r -p "Press Enter to close..."
