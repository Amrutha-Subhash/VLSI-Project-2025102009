#!/usr/bin/env python3
"""Flat extraction of every layout (cross-check of build.py's hierarchical
extraction, which loses some capacitance between a parent's wiring and its
subcells).  Works on copies in flat_work/; writes extracted_flat/<name>_sub.spice
with the same subcircuit names and ports as extracted/, and re-checks DRC and
the device-level match on the flattened cell."""
import collections
import glob
import os
import re
import shutil
import subprocess

import designs
import lvs_check as L

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, 'flat_work')
OUT = os.path.join(HERE, 'extracted_flat')
TECH = os.path.join(HERE, '..', 'SCN6M_DEEP.09.tech27')
GND = {'gnd', 'Gnd', 'gnd!', 'Gnd!'}
VDD = {'vdd', 'Vdd', 'vdd!', 'Vdd!'}


def fF(v):
    """SPICE capacitance value -> femtofarads."""
    mult = {'f': 1.0, 'p': 1e3, 'a': 1e-3}
    return float(v[:-1]) * mult[v[-1]] if v[-1] in mult else float(v) * 1e15


def main():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(HERE, '*.mag')):
        shutil.copy(f, WORK)
    tcl = []
    for name in designs.ALL:
        tcl += ["load %s" % name, "select top cell", "expand",
                "flatten %s_flat" % name, "load %s_flat" % name, "select top cell",
                "drc euclidean on", "drc check", "drc catchup",
                'puts "FLATDRC %s [drc list count total]"' % name,
                "extract all", "ext2spice scale off", "ext2spice cthresh 0",
                "ext2spice rthresh infinite", "ext2spice subcircuit top off",
                "ext2spice -o %s_flat.raw.spice" % name]
    tcl.append("quit -noprompt")
    open(os.path.join(WORK, 'flat.tcl'), 'w').write("\n".join(tcl) + "\n")
    p = subprocess.run(['magic', '-dnull', '-noconsole', '-T', TECH, 'flat.tcl'],
                       cwd=WORK, capture_output=True, text=True, timeout=1800)
    drc = dict(re.findall(r'FLATDRC (\S+) (\d+)', p.stdout + p.stderr))
    summary = {}
    for name, fn in designs.ALL.items():
        d = fn()
        raw = open(os.path.join(WORK, name + '_flat.raw.spice')).read().replace('\n+', ' ')
        body, devs, ctot = [], [], 0.0
        norm = lambda n: 'VSS' if n in GND else 'VDD' if n in VDD else n
        for line in raw.splitlines():
            if line.startswith(('.', '*')) or not line.strip():
                continue
            line = line.replace('**FLOATING', '').rstrip()
            t = line.split()
            if t[0].startswith('M'):
                t[1:5] = [norm(x) for x in t[1:5]]
                t[5] = 'CMOSN' if t[5] == 'nfet' else 'CMOSP'
                w = round(float(re.search(r'w=([\d.]+)u', line).group(1)), 2)
                k = lambda n: {'VSS': '0', 'VDD': 'vdd'}.get(n, n)
                devs.append(('p' if t[5] == 'CMOSP' else 'n', w, k(t[2]), k(t[1]), k(t[3])))
            elif t[0].startswith('C'):
                t[1:3] = [norm(x) for x in t[1:3]]
                ctot += fF(t[3])
            body.append(" ".join(t))
        known = {'vdd', '0'}
        for _, _, conn in d.insts:
            known.update(conn.values())
        match = L.canon(L.schematic_devices(d), known) == L.canon(devs, known)
        with open(os.path.join(OUT, name + '_sub.spice'), 'w') as f:
            f.write("* %s : FLAT extraction from the MAGIC layout, as a subcircuit\n" % name)
            f.write(".subckt %s_EXT %s VDD VSS\n" % (name, " ".join(d.ports)))
            f.write("\n".join(body) + "\n.ends %s_EXT\n" % name)
        hier = open(os.path.join(HERE, 'extracted', name + '.spice')).read()
        chier = sum(fF(x) for x in re.findall(r'^C\S+ \S+ \S+ (\S+)', hier, re.M))
        summary[name] = dict(drc=int(drc.get(name, -1)), devices=len(devs), match=match,
                             c_flat=ctot, c_hier=chier,
                             ncap=sum(1 for b in body if b.startswith('C')))
        print("%-10s flat DRC %s | %3d devices, schematic %s | C flat %.1f fF, hierarchical %.1f fF (%+.1f %%)"
              % (name, drc.get(name, '?'), len(devs), 'MATCH' if match else 'MISMATCH',
                 ctot, chier, (ctot / chier - 1) * 100 if chier else 0))
    import json
    json.dump(summary, open(os.path.join(OUT, 'flat_summary.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
