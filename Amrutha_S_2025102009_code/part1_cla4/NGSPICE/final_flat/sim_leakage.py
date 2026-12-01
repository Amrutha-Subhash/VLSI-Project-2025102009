#!/usr/bin/env python3
"""Q11 support: static (leakage) supply power of the complete circuit.

All inputs and the clock are held constant after two clock cycles; the supply
current is averaged over the last 5 ns of a 40 ns quiet interval.  Done for
the clock low and high and for two input vectors, schematic and post-layout.
"""
import json
import os

import simlib as S
import vecsim as V

BLOCK = 'CLA4_TOP'
VECS = {'A=1111 B=0000 Cin=0': 0x00F, 'A=0101 B=0011 Cin=1': 0x135}
INP = ['a%d' % i for i in range(4)] + ['b%d' % i for i in range(4)] + ['cin']


def run(variant, vec, clk_high):
    t = S.header("leakage (%s)" % variant, [BLOCK] if variant == 'post' else [])
    # two normal clock cycles, then the clock stays low or high
    if clk_high:
        t += "VCLK clk 0 PWL(0 0 1n 0 1.05n 1.8 2n 1.8 2.05n 0 3n 0 3.05n 1.8)\n"
    else:
        t += "VCLK clk 0 PWL(0 0 1n 0 1.05n 1.8 2n 1.8 2.05n 0 3n 0 3.05n 1.8 4n 1.8 4.05n 0)\n"
    for n, b in V.bits(vec, INP).items():
        t += "V%s %s 0 DC %g\n" % (n, n, b * S.VDD)
    t += "Xdut %s vdd 0 %s\n" % (" ".join(V.ports(BLOCK)), S.dut(BLOCK, variant))
    t += S.CONTROL_HEAD + "tran 20p 45n\n"
    t += "meas tran ileak AVG i(VDD) FROM=40n TO=45n\n.endc\n.end\n"
    m, _ = S.run("leak_%s" % variant, t)
    return -m['ileak']


def main():
    out = {}
    for variant in ('sch', 'post'):
        rows = []
        for name, vec in VECS.items():
            for hi in (0, 1):
                i = run(variant, vec, hi)
                rows.append(dict(vector=name, clk=hi, i=i, p=i * S.VDD))
        out[variant] = dict(rows=rows, p_min=min(r['p'] for r in rows), p_max=max(r['p'] for r in rows))
        print("%-4s leakage power %.1f to %.1f nW" % (variant, out[variant]['p_min'] * 1e9,
                                                     out[variant]['p_max'] * 1e9))
    json.dump(out, open(os.path.join(S.HERE, 'results', 'leak.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
