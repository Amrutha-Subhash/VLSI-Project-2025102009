#!/usr/bin/env python3
"""Layout-versus-schematic check without netgen.

Every multi-pin net is labelled in the layout with its schematic name, so the
extracted devices can be compared directly: each transistor is reduced to
(type, W, gate net, {source, drain}) and the two multisets must be equal.
The only unnamed nodes are the series node inside each NAND2, which is
canonicalised from the two transistors that share it.
"""
import collections
import os
import re
import sys

import cells
import designs

HERE = os.path.dirname(os.path.abspath(__file__))


def schematic_devices(d):
    devs = []
    for cell, inst, conn in d.insts:
        for line in cells.LEAF_SPICE[cell][1]:
            t = line.split()
            m = dict(conn, VDD='vdd', VSS='0')
            dr, g, s = [m.get(x, inst + '/' + x) for x in t[1:4]]
            w = round(float(t[6].split('=')[1].rstrip('u')), 2)
            devs.append(('p' if t[5] == 'CMOSP' else 'n', w, g, dr, s))
    return devs


def extracted_devices(name):
    txt = open(os.path.join(HERE, 'extracted', name + '.spice')).read()
    txt = txt.replace('\n+', ' ')
    devs = []
    for line in txt.splitlines():
        if not line.startswith('M'):
            continue
        t = line.split()
        w = round(float(re.search(r'w=([\d.]+)u', line).group(1)), 2)
        devs.append(('p' if t[5] == 'CMOSP' else 'n', w, t[2], t[1], t[3]))
    return devs


def canon(devs, known):
    """Rename nets not in `known` by the sorted gates of devices touching them."""
    touch = collections.defaultdict(list)
    for typ, w, g, a, b in devs:
        for n in (a, b):
            if n not in known:
                touch[n].append(g)
    ren = {n: 'int(' + ','.join(sorted(gs)) + ')' for n, gs in touch.items()}
    out = collections.Counter()
    for typ, w, g, a, b in devs:
        a, b = ren.get(a, a), ren.get(b, b)
        out[(typ, w, g) + tuple(sorted((a, b)))] += 1
    return out


def check(name):
    d = designs.ALL[name]()
    sch = schematic_devices(d)
    ext = extracted_devices(name)
    known = {'vdd', '0'}
    for _, _, conn in d.insts:
        known.update(conn.values())
    cs, ce = canon(sch, known), canon(ext, known)
    ok = cs == ce
    print("%-10s schematic %3d devices, layout %3d devices : %s"
          % (name, len(sch), len(ext), "MATCH" if ok else "MISMATCH"))
    if not ok:
        for k in list((cs - ce).items())[:6]:
            print("   only in schematic:", k)
        for k in list((ce - cs).items())[:6]:
            print("   only in layout:   ", k)
    return ok


if __name__ == '__main__':
    names = sys.argv[1:] or list(designs.ALL)
    res = [check(n) for n in names]
    sys.exit(0 if all(res) else 1)
