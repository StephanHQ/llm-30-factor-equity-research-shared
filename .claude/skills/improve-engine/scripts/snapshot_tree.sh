#!/bin/bash
# A copy of the working tree for a measurement, so that later edits cannot change what a running arm imports.
# usage: snapshot_tree.sh <name>  -> /Volumes/ATM_project/AI_Stock_Analyst/wt_<name> at HEAD plus the uncommitted changes.
set -e
R=/Volumes/ATM_project/AI_Stock_Analyst/repo
W=/Volumes/ATM_project/AI_Stock_Analyst/wt_$1
cd "$R"
git worktree add --detach "$W" HEAD >/dev/null 2>&1
git diff HEAD --binary | git -C "$W" apply --allow-empty
git ls-files --others --exclude-standard -- src scripts tests | while read -r f; do mkdir -p "$W/$(dirname "$f")"; cp "$f" "$W/$f"; done
ln -sfn "$R/_cache" "$W/_cache"
ln -sfn "$R/.env" "$W/.env"
mkdir -p "$R/reports/harness" "$W/reports"
rm -rf "$W/reports/harness"
ln -sfn "$R/reports/harness" "$W/reports/harness"
echo "$W at $(git -C "$W" log -1 --format=%h) plus $(git diff HEAD --name-only | wc -l | tr -d ' ') changed files"
