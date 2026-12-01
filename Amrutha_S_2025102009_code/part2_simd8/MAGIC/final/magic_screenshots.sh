#!/bin/sh
# Real MAGIC renderings of every layout: each cell is opened in a MAGIC window
# (needs a display) and the window view is exported with MAGIC's own "plot svg".
cd "$(dirname "$0")"
mkdir -p screenshots
for c in ${@:-BLK_CGATE SIMD8_CORE BASE8_CORE}; do
  case $c in
    INV|NAND2|TG) out=cell_$c; dens=110; geom=700x1000;;
    SIMD8_CORE|BASE8_CORE) out=layout_$c; dens=300; geom=1850x900;;
    BLK_CGATE) out=layout_$c; dens=150; geom=900x1000;;
    CLA4_CORE) out=layout_$c; dens=300; geom=1850x560;;
    BLK_INV|BLK_NAND2) out=layout_$c; dens=110; geom=700x1000;;
    BLK_XOR2) out=layout_$c; dens=150; geom=1000x900;;
    *) out=layout_$c; dens=250; geom=1850x520;;
  esac
  # MAGIC's SVG export drops the paint of these two cells when labels are drawn
  case $c in BLK_XOR2|BLK_DFF|BLK_CGATE) lab="see no labels";; *) lab="";; esac
  cat > tcl/shot_$c.tcl <<TCL
wm geometry . $geom+0+0
update
after 700
update
load $c
select top cell
expand
select clear
$lab
view
update
after 1500
update
view
update
after 1500
update
plot svg screenshots/$c.svg
quit -noprompt
TCL
  for try in 1 2 3; do
    timeout 120 magic -d XR -noconsole -T ../SCN6M_DEEP.09.tech27 tcl/shot_$c.tcl > /dev/null 2>&1
    magick -density $dens screenshots/$c.svg -background white -flatten -shave 4x4 -fuzz 4% -trim +repage -bordercolor '#c8c8c8' -border 14 screenshots/$out.png
    mean=$(magick screenshots/$out.png -format "%[fx:int(100*mean)]" info:)
    [ "$mean" -gt 45 ] && break
  done
  echo "$c -> screenshots/$out.png (brightness $mean, try $try)"
done
