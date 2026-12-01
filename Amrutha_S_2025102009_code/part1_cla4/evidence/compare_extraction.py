#!/usr/bin/env python3
"""Canonical comparison of the freshly extracted netlists (evidence/extraction)
with the flat netlists that the NGSPICE simulations actually used
(NGSPICE/final_flat/post).  Device and capacitor numbering/orientation is
ignored; device type, W, L, terminals, AD/AS/PD/PS and capacitor values are not.
Also counts transistors.  Usage: python3 -I compare_extraction.py"""
import collections, os, re, sys
EV = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.dirname(EV)
GND = {'gnd', 'Gnd', 'gnd!', 'Gnd!', 'VSS'}; VDD = {'vdd', 'Vdd', 'vdd!', 'Vdd!', 'VDD'}
norm = lambda n: 'VSS' if n in GND else 'VDD' if n in VDD else n

def canon(path):
    txt = open(path).read().replace('\n+', ' ')
    devs, caps = collections.Counter(), collections.Counter()
    for line in txt.splitlines():
        t = line.replace('**FLOATING', '').split()
        if not t or t[0][0] in '.*': continue
        if t[0][0] == 'M':
            d, g, s, b = (norm(x) for x in t[1:5])
            typ = 'n' if t[5] in ('nfet', 'CMOSN') else 'p'
            par = dict(kv.split('=') for kv in t[6:] if '=' in kv)
            sd = tuple(sorted([(s, par.get('as'), par.get('ps')), (d, par.get('ad'), par.get('pd'))]))
            devs[(typ, g, b, par['w'], par['l'], sd)] += 1
        elif t[0][0] == 'C':
            a, b = sorted(norm(x) for x in t[1:3])
            caps[(a, b, t[3])] += 1
    return devs, caps

ok_all = True
print("%-10s %6s %6s %6s %6s  %s" % ("cell", "M", "PMOS", "NMOS", "C", "fresh extraction == simulated netlist"))
for c in ['BLK_INV', 'BLK_NAND2', 'BLK_XOR2', 'BLK_DFF', 'BLK_PG', 'BLK_CARRY', 'BLK_SUM', 'CLA4_CORE', 'CLA4_TOP']:
    fd, fc = canon(os.path.join(EV, 'extraction', c + '_flat.spice'))
    sd, sc = canon(os.path.join(P1, 'NGSPICE', 'final_flat', 'post', c + '_post.spice'))
    same = fd == sd and fc == sc
    ok_all &= same
    n = sum(fd.values()); npm = sum(v for k, v in fd.items() if k[0] == 'p')
    print("%-10s %6d %6d %6d %6d  %s" % (c, n, npm, n - npm, sum(fc.values()), 'IDENTICAL' if same else 'DIFFERENT'))
print("ALL IDENTICAL" if ok_all else "SOME DIFFER")
sys.exit(0 if ok_all else 1)
