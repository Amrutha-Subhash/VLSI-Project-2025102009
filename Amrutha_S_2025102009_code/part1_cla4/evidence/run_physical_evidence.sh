#!/bin/sh
# Re-runs MAGIC DRC + flat extraction on COPIES of the final layouts and on the
# abandoned DFF draft, saving the complete MAGIC transcripts as evidence.
# Usage (from anywhere):  sh Part1_CLA4/evidence/run_physical_evidence.sh
set -e
EV="$(cd "$(dirname "$0")" && pwd)"
P1="$(dirname "$EV")"
TECH="$P1/MAGIC/SCN6M_DEEP.09.tech27"
W="$EV/work"; rm -rf "$W"; mkdir -p "$W" "$W/draft" "$EV/drc_logs" "$EV/extraction"
cp "$P1"/MAGIC/final/*.mag "$W"/
DRAFT="$P1/MAGIC/abandoned_dff_draft/DFF_layout_devices_v2.mag"
[ -f "$DRAFT" ] || DRAFT="$P1/MAGIC/DFF_layout_devices_v2.mag"   # location in the original working tree
cp "$DRAFT" "$W/draft/"
CELLS="INV NAND2 TG BLK_INV BLK_NAND2 BLK_XOR2 BLK_DFF BLK_PG BLK_CARRY BLK_SUM CLA4_CORE CLA4_TOP"
{
  echo 'puts "MAGIC version: [version]"'
  for c in $CELLS; do cat <<T
load $c
select top cell
expand
drc euclidean on
drc check
drc catchup
puts "=== $c (as built, with subcells) ==="
puts "DRC_HIER $c [drc list count total]"
puts "DRC_WHY_BEGIN $c"
puts "[drc listall why]"
puts "DRC_WHY_END $c"
flatten ${c}_flat
load ${c}_flat
select top cell
drc check
drc catchup
puts "DRC_FLAT $c [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice -o ${c}_flat.spice
puts "EXTRACTED $c -> ${c}_flat.spice"
T
  done
  echo 'quit -noprompt'
} > "$W/evidence.tcl"
( cd "$W" && magic -dnull -noconsole -T "$TECH" evidence.tcl ) > "$EV/drc_logs/magic_final_layouts.log" 2>&1
cat > "$W/draft/draft.tcl" <<T
load DFF_layout_devices_v2
select top cell
expand
drc euclidean on
drc check
drc catchup
puts "DRC_DRAFT DFF_layout_devices_v2 [drc list count total]"
puts "[drc listall why]"
quit -noprompt
T
( cd "$W/draft" && magic -dnull -noconsole -T "$TECH" draft.tcl ) > "$EV/drc_logs/magic_abandoned_dff_draft.log" 2>&1
for c in $CELLS; do cp "$W/${c}_flat.spice" "$EV/extraction/"; done
echo "Logs in $EV/drc_logs, extracted netlists in $EV/extraction"
