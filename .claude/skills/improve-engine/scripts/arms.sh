#!/bin/bash
# Run one factor with a switch off and on, on the six cases and three companies outside them (Rule 5, check 8).
# usage: arms.sh "Factor 9" HOMM_SWITCH prefix [case keys or SYMBOL:MIC@DATE ...]
# Outputs land in the worktree's reports/harness as <prefix>_off_<case> and <prefix>_on_<case>.
# Run from a snapshot of the tree, under guarded_run.py. A pause and restart replays what the step cache holds.
STEP="$1"; ENV_NAME="$2"; PREFIX="$3"; shift 3
PY=/Volumes/ATM_project/AI_Stock_Analyst/repo/.venv/bin/python
CASES=("$@")
[ ${#CASES[@]} -eq 0 ] && CASES=(LMT CCJ M8G SAX OTLY ATEC LVS:XNYS@2021-06-30 CNP:XNYS@2021-06-30 PSA:XNYS@2021-06-30)
for c in "${CASES[@]}"; do
  case "$c" in
    *@*) key=$(echo "${c%%:*}" | tr '[:upper:]' '[:lower:]'); args=(--company "$c") ;;
    *)   key=$(echo "$c" | tr '[:upper:]' '[:lower:]'); args=(--only "$c") ;;
  esac
  for arm in off on; do
    [ "$arm" = on ] && val=1 || val=0
    env "$ENV_NAME=$val" PYTHONPATH=. "$PY" scripts/run_step.py --step "$STEP" --variant "${PREFIX}_${arm}_${key}" "${args[@]}" 2>&1 | grep -E "^===|^    |^wrote|Traceback|Error" | cut -c1-260
  done
done
echo "arms finished: $PREFIX"
