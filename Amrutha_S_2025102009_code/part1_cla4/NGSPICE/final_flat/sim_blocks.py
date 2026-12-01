#!/usr/bin/env python3
"""Q3 and Q5: functional verification and delay of every block, for the
schematic netlist and for the netlist extracted from the MAGIC layout.

For each block:
  * an exhaustive truth-table check (every input combination, outputs
    sampled after settling and compared with the Boolean function);
  * a waveform plot with the required curplottitle;
  * worst rise/fall propagation delay over the whole vector sequence.
Every measured output drives one 20/10 inverter.
"""
import json
import os

import simlib as S
import vecsim as V

A = ['a%d' % i for i in range(4)]
B = ['b%d' % i for i in range(4)]
P = ['p%d' % i for i in range(4)]
G = ['g%d' % i for i in range(4)]
SS = ['s%d' % i for i in range(4)]
CY = ['c1', 'c2', 'c3', 'c4']
CIN = ['c0', 'c1', 'c2', 'c3']


def f_inv(v):
    return {'y': 1 - v['a']}


def f_nand(v):
    return {'y': 1 - (v['a'] & v['b'])}


def f_xor(v):
    return {'y': v['a'] ^ v['b']}


def f_pg(v):
    o = {}
    for i in range(4):
        o[P[i]] = v[A[i]] ^ v[B[i]]
        o[G[i]] = v[A[i]] & v[B[i]]
    return o


def f_carry(v):
    o, c = {}, v['c0']
    for i in range(4):
        c = v[G[i]] | (v[P[i]] & c)
        o[CY[i]] = c
    return o


def f_sum(v):
    return {SS[i]: v[P[i]] ^ v[CIN[i]] for i in range(4)}


def walk(n):
    """Sequence of n-bit vectors in which every single-bit transition in both
    directions occurs at least once (reflected Gray code, forward then back,
    for every rotation of the bit order when n is small)."""
    seq = [0]
    rots = range(n) if n <= 4 else range(1)
    for r in rots:
        gray = [i ^ (i >> 1) for i in range(1 << n)]
        rot = lambda x: ((x << r) | (x >> (n - r))) & ((1 << n) - 1) if r else x
        path = [rot(g) for g in gray]
        seq += path[1:] + path[-2::-1]
    return seq


BLOCKS = [
    # name, inputs, outputs, function, plot expressions
    ('BLK_INV', ['a'], ['y'], f_inv, ["v(a)+2.5", "v(y)"]),
    ('BLK_NAND2', ['a', 'b'], ['y'], f_nand, ["v(a)+5", "v(b)+2.5", "v(y)"]),
    ('BLK_XOR2', ['a', 'b'], ['y'], f_xor, ["v(a)+5", "v(b)+2.5", "v(y)"]),
    ('BLK_PG', A + B, P + G, f_pg,
     ["v(a0)+7.5", "v(b0)+5", "v(p0)+2.5", "v(g0)"]),
    ('BLK_CARRY', P + G + ['c0'], CY, f_carry,
     ["v(c0)+10", "v(c1)+7.5", "v(c2)+5", "v(c3)+2.5", "v(c4)"]),
    ('BLK_SUM', P + CIN, SS, f_sum,
     ["v(p0)+5", "v(c0)+2.5", "v(s0)"]),
]


def plot_deck(block, variant, inputs, outputs, exprs, vecs, TV, q):
    """Short waveform plot of the first few vectors."""
    n = len(vecs)
    t = S.header("%s waveform (%s)" % (block, variant),
                 [block] if variant == 'post' else [])
    for name in inputs:
        ev = [(k * TV - S.TR / 2 if k else 0, vecs[k][name]) for k in range(n)]
        t += S.pwl(name, ev, n * TV) + "\n"
    t += "Xdut %s vdd 0 %s\n" % (" ".join(V.ports(block)), S.dut(block, variant))
    for o in outputs:
        t += "XLD_%s %s ld_%s vdd 0 INV\n" % (o, o, o)
    t += S.CONTROL_HEAD + "tran 5p %.6gn\n" % (n * TV * 1e9)
    fn = "%s_%s" % (block.lower(), variant)
    t += "\n".join(S.plot_cmds(fn, "%s-%s" % (q, block.replace('BLK_', '')), exprs)) + "\n"
    t += ".endc\n.end\n"
    S.run(fn + "_plot", t)
    S.ps2png(fn)


def plot_vectors(block, inputs):
    """Vectors used for the report waveform of each block."""
    if block == 'BLK_CARRY':     # P=1111, G=0000, c0 toggling, then generate cases
        base = dict({p: 1 for p in P}, **{g: 0 for g in G})
        seq = []
        for c0 in (0, 1, 0, 1):
            seq.append(dict(base, c0=c0))
        seq.append(dict(base, c0=0, g0=1, p0=0))     # generate at bit 0
        seq.append(dict(base, c0=0, g2=1, p2=0))     # generate at bit 2
        seq.append(dict(base, c0=1, p1=0))           # kill at bit 1
        seq.append(dict(base, c0=0))
        return seq
    if block == 'BLK_PG':
        seq = []
        for a, b in ((0, 0), (1, 0), (1, 1), (0, 1), (0, 0), (1, 1), (0, 0)):
            seq.append(dict({x: a for x in A}, **{x: b for x in B}))
        return seq
    if block == 'BLK_SUM':
        seq = []
        for p, c in ((0, 0), (1, 0), (1, 1), (0, 1), (0, 0), (1, 1), (0, 0)):
            seq.append(dict({x: p for x in P}, **{x: c for x in CIN}))
        return seq
    n = len(inputs)
    return [V.bits(x, inputs) for x in walk(n)]


def main():
    res = {}
    for block, inputs, outputs, fn, exprs in BLOCKS:
        res[block] = {}
        n = len(inputs)
        seq = walk(n)
        vecs = [V.bits(x, inputs) for x in seq]
        for variant in ('sch', 'post'):
            r = V.run_vectors(block, variant, inputs, outputs, vecs, TV=1.5e-9,
                              loads=outputs)
            errors = 0
            worst = {'rise': (0, None), 'fall': (0, None)}
            for k, step in enumerate(r, start=1):
                exp = fn(vecs[k])
                for o in outputs:
                    if step['values'][o] != exp[o]:
                        errors += 1
                    d = step['delay'][o]
                    if d:
                        key = 'rise' if d[1] > 0 else 'fall'
                        if d[0] > worst[key][0]:
                            worst[key] = (d[0], "%s: %0*x -> %0*x" % (
                                o, (n + 3) // 4, seq[k - 1], (n + 3) // 4, seq[k]))
            res[block][variant] = dict(
                steps=len(r), combos=1 << n, checks=len(r) * len(outputs),
                errors=errors, tplh=worst['rise'][0], tphl=worst['fall'][0],
                tplh_case=worst['rise'][1], tphl_case=worst['fall'][1])
            print("%-10s %-4s  %5d steps, %d errors, tpLH %.1f ps, tpHL %.1f ps" % (
                block, variant, len(r), errors, worst['rise'][0] * 1e12,
                worst['fall'][0] * 1e12))
            pv = plot_vectors(block, inputs)
            plot_deck(block, variant, inputs, outputs, exprs, pv, 1.5e-9,
                      'Q3' if variant == 'sch' else 'Q5-post')
    os.makedirs(os.path.join(S.HERE, 'results'), exist_ok=True)
    json.dump(res, open(os.path.join(S.HERE, 'results', 'blocks.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
