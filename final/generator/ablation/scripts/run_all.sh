#!/usr/bin/env bash
# Runs each ablation one at a time (low RAM machine): generate -> score -> delete output.csv
set -u
export PYTHONIOENCODING=utf-8
HERE="C:/Users/Chee/AppData/Local/Temp/claude/54d471a26ce2280b/4d7005b7-aebd-4811-b4a9-be0b4937e12b/scratchpad/ablate"
REPO="C:/Users/Chee/Documents/umdac-datathon2026/final/generator"
SUB="$HERE/sub"
REP="$HERE/reports"
mkdir -p "$REP"
LOG="$HERE/progress.log"

score () {  # $1 = csv, $2 = name
  ( cd "$REPO" && python scorer/score.py --target "$1" --name "$2" --out-dir "$REP" > "$REP/$2.scorer.log" 2>&1 )
}

python "$HERE/make_ablation_copy.py" "$SUB" >> "$LOG" 2>&1 || { echo "PATCH FAILED" >> "$LOG"; exit 1; }

# 0) Fresh baseline from the patched copy with every switch off
echo "$(date +%T) start baseline" >> "$LOG"
( cd "$SUB" && ABLATE= python -c "import main; main.__main__()" > "$REP/abl_baseline.gen.log" 2>&1 )
sha256sum "$SUB/output.csv" >> "$LOG"
score "$SUB/output.csv" abl_baseline
echo "$(date +%T) done baseline" >> "$LOG"

# 1) Text ablation from the baseline output (no regeneration needed)
echo "$(date +%T) start text" >> "$LOG"
python "$HERE/shuffle_text.py" "$SUB/output.csv" "$HERE/text_shuffled.csv" >> "$LOG" 2>&1 \
  && score "$HERE/text_shuffled.csv" abl_text
rm -f "$HERE/text_shuffled.csv" "$SUB/output.csv"
echo "$(date +%T) done text" >> "$LOG"

# 2) Seed-noise run + rule ablations
for A in seed route_graph who_pays currency amount time hops swaps_mask covered duration mirror rounding fx fraud; do
  echo "$(date +%T) start $A" >> "$LOG"
  if [ "$A" = "seed" ]; then
    ( cd "$SUB" && SEED_OVERRIDE=777 ABLATE= python -c "import main; main.__main__()" > "$REP/abl_$A.gen.log" 2>&1 )
  else
    ( cd "$SUB" && ABLATE="$A" python -c "import main; main.__main__()" > "$REP/abl_$A.gen.log" 2>&1 )
  fi
  if [ -f "$SUB/output.csv" ]; then
    score "$SUB/output.csv" "abl_$A"
    rm -f "$SUB/output.csv"
    echo "$(date +%T) done $A" >> "$LOG"
  else
    echo "$(date +%T) GEN FAILED $A" >> "$LOG"
  fi
done
echo "$(date +%T) ALL DONE" >> "$LOG"
