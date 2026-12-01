#!/usr/bin/env python3
"""Generate the leaf cells, then DRC and extract each one with Magic."""
import os
import subprocess
import sys

import cells

HERE = os.path.dirname(os.path.abspath(__file__))
TECH = os.path.join(HERE, '..', 'SCN6M_DEEP.09.tech27')

DRC_TCL = """
select top cell
drc euclidean on
drc check
drc catchup
set n [drc list count total]
puts "DRCCOUNT %s $n"
foreach {msg boxes} [drc listall why] {
    puts "DRCWHY [llength $boxes] :: $msg :: [lrange $boxes 0 2]"
}
"""


def run_magic(lines, tag):
    script = os.path.join(HERE, 'tcl', tag + '.tcl')
    os.makedirs(os.path.dirname(script), exist_ok=True)
    with open(script, 'w') as f:
        f.write("\n".join(lines) + "\nquit -noprompt\n")
    p = subprocess.run(['magic', '-dnull', '-noconsole', '-T', TECH, script],
                       cwd=HERE, capture_output=True, text=True, timeout=600)
    return p.stdout + p.stderr


def main():
    names = sys.argv[1:] or list(cells.LEAF)
    for n in names:
        c = cells.LEAF[n]()
        lines = cells.cell_tcl(c) + (DRC_TCL % n).splitlines()
        lines += ["extract all", "ext2spice lvs", "ext2spice -o %s.ext.spice" % n]
        out = run_magic(lines, 'cell_' + n)
        print("=====", n, "width", c.width, "pins", c.pins)
        for l in out.splitlines():
            if 'DRC' in l or 'rror' in l or 'arning' in l:
                print("  ", l)


if __name__ == '__main__':
    main()
