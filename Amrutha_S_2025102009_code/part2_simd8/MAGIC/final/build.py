#!/usr/bin/env python3
"""Place, route, DRC and extract the blocks in designs.py with Magic.

usage: build.py [DESIGN ...]      (default: all)
Outputs per design:  <name>.mag, <name>.ext, extracted/<name>.spice
"""
import json
import os
import re
import sys

import cells
import designs
from build_cells import run_magic, DRC_TCL, HERE
from layout import Routed

EXT = os.path.join(HERE, 'extracted')


def postprocess(name, ports):
    """Turn Magic's flat netlist into ngspice-ready form: project model
    names, ground = 0, lower-case vdd.  Written flat (all labelled nets
    visible) and as a .subckt for reuse."""
    raw = open(os.path.join(HERE, name + '.raw.spice')).read()
    body = []
    for line in raw.splitlines():
        if line.startswith(('.global', '.subckt', '.ends', '.end', '.option')):
            continue
        line = line.replace('**FLOATING', '').rstrip()
        line = re.sub(r'\bnfet\b', 'CMOSN', line)
        line = re.sub(r'\bpfet\b', 'CMOSP', line)
        body.append(line)
    text = "\n".join(body)
    text = re.sub(r'(?<![\w/#])(vdd!?|Vdd!?)(?![\w/#])', 'vdd', text)
    flat = re.sub(r'(?<![\w/#])(gnd!?|Gnd!?)(?![\w/#])', '0', text)
    os.makedirs(EXT, exist_ok=True)
    with open(os.path.join(EXT, name + '.spice'), 'w') as f:
        f.write("* %s : extracted from MAGIC layout (flat, with parasitic C)\n" % name)
        f.write(flat + "\n")
    sub = re.sub(r'(?<![\w/#])(gnd!?|Gnd!?)(?![\w/#])', 'VSS', text)
    sub = re.sub(r'(?<![\w/#])vdd(?![\w/#])', 'VDD', sub)
    with open(os.path.join(EXT, name + '_sub.spice'), 'w') as f:
        f.write("* %s : extracted from MAGIC layout, as a subcircuit\n" % name)
        f.write(".subckt %s_EXT %s VDD VSS\n" % (name, " ".join(ports)))
        f.write(sub + "\n.ends %s_EXT\n" % name)
    nm = len(re.findall(r'^M', flat, re.M))
    nc = len(re.findall(r'^C', flat, re.M))
    return nm, nc


def build(name):
    d = designs.ALL[name]()
    R = Routed(d)
    lines = R.tcl() + (DRC_TCL % name).splitlines()
    lines += ["extract all", "ext2spice scale off", "ext2spice cthresh 0",
              "ext2spice rthresh infinite", "ext2spice subcircuit top off",
              "ext2spice -o %s.raw.spice" % name]
    out = run_magic(lines, name)
    st = R.stats()
    drc = [l for l in out.splitlines() if 'DRC' in l and 'styles' not in l]
    st['drc'] = drc
    nm, nc = postprocess(name, d.ports)
    st['ext_transistors'], st['ext_caps'] = nm, nc
    print("%-10s rows=%d  %dx%d lambda (%.1f x %.1f um)  T=%d ext_T=%d caps=%d"
          % (name, st['rows'], st['width'], st['height'], st['width_um'],
             st['height_um'], st['transistors'], nm, nc))
    for l in drc:
        print("    ", l[:230])
    for l in out.splitlines():
        if re.search(r'rror|annot|ouldn', l) and 'DRC' not in l:
            print("    !", l[:200])
    return st


if __name__ == '__main__':
    names = sys.argv[1:] or list(designs.ALL)
    allst = {}
    p = os.path.join(HERE, 'layout_stats.json')
    if os.path.exists(p):
        allst = json.load(open(p))
    for n in names:
        allst[n] = build(n)
    json.dump(allst, open(p, 'w'), indent=1)
