#!/usr/bin/env python3
"""Q6 (adder core) and Q9: the combinational 4-bit CLA with 20/10 inverter
loads on every sum bit, schematic and post-layout.

  1. Truth table: all 512 combinations of A, B, C0.
  2. Critical path named in the handout: A=1111, B=0000, C0 0->1 and 1->0,
     measured with .meas on every output.
  3. Worst-case search: every single-input transition from every input state
     (4608 transitions, an Eulerian walk of the 9-cube) plus 1500 random
     multi-bit transitions.  The largest settling delay is t_pd,max.
"""
import json
import os
import random

import simlib as S
import vecsim as V

A = ['a%d' % i for i in range(4)]
B = ['b%d' % i for i in range(4)]
INP = A + B + ['c0']                   # bit order of the 9-bit vector
OUT = ['s0', 's1', 's2', 's3', 'c4']
SUMS = OUT[:4]
BLOCK = 'CLA4_CORE'


def expect(v):
    a = sum(v[A[i]] << i for i in range(4))
    b = sum(v[B[i]] << i for i in range(4))
    t = a + b + v['c0']
    o = {'s%d' % i: (t >> i) & 1 for i in range(4)}
    o['c4'] = (t >> 4) & 1
    return o


def desc(x):
    return "A=%s B=%s C0=%d" % (format(x & 15, '04b'), format((x >> 4) & 15, '04b'), x >> 8)


def euler_walk(n):
    """Closed walk using every directed edge of the n-cube exactly once."""
    nxt = {v: [v ^ (1 << k) for k in range(n)] for v in range(1 << n)}
    stack, path = [0], []
    while stack:
        v = stack[-1]
        if nxt[v]:
            stack.append(nxt[v].pop())
        else:
            path.append(stack.pop())
    return path[::-1]


def analyse(seq, r):
    errors, rows = 0, []
    for k, step in enumerate(r, start=1):
        exp = expect(V.bits(seq[k], INP))
        for o in OUT:
            if step['values'][o] != exp[o]:
                errors += 1
            d = step['delay'][o]
            if d:
                rows.append((d[0], o, 'rise' if d[1] > 0 else 'fall', seq[k - 1], seq[k]))
    rows.sort(reverse=True)
    return errors, rows


def hinted(variant):
    """A=1111, B=0000, C0 toggling: .meas on every output, plus the plot."""
    t = S.header("CLA4 core critical path, A=1111 B=0000 C0 toggling (%s)" % variant,
                 [BLOCK] if variant == 'post' else [])
    for i in range(4):
        t += "VA%d a%d 0 DC 1.8\nVB%d b%d 0 DC 0\n" % (i, i, i, i)
    t += "VC0 c0 0 PULSE(0 1.8 1.975n 50p 50p 1.95n 4n)\n"
    t += "Xdut %s vdd 0 %s\n" % (" ".join(V.ports(BLOCK)), S.dut(BLOCK, variant))
    t += S.CONTROL_HEAD + "tran 1p 6n\n"
    for o in SUMS:
        t += "meas tran %s_hl TRIG v(c0) VAL=0.9 RISE=1 TARG v(%s) VAL=0.9 FALL=1\n" % (o, o)
        t += "meas tran %s_lh TRIG v(c0) VAL=0.9 FALL=1 TARG v(%s) VAL=0.9 RISE=1\n" % (o, o)
    t += "meas tran c4_lh TRIG v(c0) VAL=0.9 RISE=1 TARG v(c4) VAL=0.9 RISE=1\n"
    t += "meas tran c4_hl TRIG v(c0) VAL=0.9 FALL=1 TARG v(c4) VAL=0.9 FALL=1\n"
    q = "Q6-core" if variant == 'sch' else "Q9-post"
    fn = "core_%s_c0path" % variant
    t += "\n".join(S.plot_cmds(fn, q + "-critical-C0", [
        "v(c0)+10", "v(c4)+8", "v(s0)+6", "v(s1)+4", "v(s2)+2", "v(s3)"])) + "\n"
    t += "\n".join(S.plot_cmds(fn + "_zoom", q + "-critical-C0-zoom", [
        "v(c0)", "v(c4)", "v(s0)", "v(s1)", "v(s2)", "v(s3)"], ("1.9n", "2.7n"))) + "\n"
    sig = ["v(c0)", "v(c4)", "v(s0)", "v(s1)", "v(s2)", "v(s3)"]
    t += "linearize %s\nset wr_singlescale\nset wr_vecnames\n" % " ".join(sig)
    t += "wrdata data/%s.txt %s\n" % (fn, " ".join(sig))
    t += ".endc\n.end\n"
    m, _ = S.run(fn, t)
    S.ps2png(fn)
    S.ps2png(fn + "_zoom")
    keys = [o + s for o in SUMS for s in ('_hl', '_lh')] + ['c4_lh', 'c4_hl']
    return {k: m.get(k) for k in keys}


def worst_plot(variant, v0, v1, out):
    """Waveform of the worst transition found by the search."""
    TV = 2e-9
    vecs = [V.bits(v0, INP), V.bits(v1, INP), V.bits(v0, INP)]
    t = S.header("CLA4 core worst transition (%s): %s -> %s" % (variant, desc(v0), desc(v1)),
                 [BLOCK] if variant == 'post' else [])
    for name in INP:
        ev = [(k * TV - S.TR / 2 if k else 0, vecs[k][name]) for k in range(3)]
        t += S.pwl(name, ev, 3 * TV) + "\n"
    t += "Xdut %s vdd 0 %s\n" % (" ".join(V.ports(BLOCK)), S.dut(BLOCK, variant))
    t += S.CONTROL_HEAD + "tran 1p 6n\n"
    chg = [n for n in INP if vecs[0][n] != vecs[1][n]]
    q = "Q6-core" if variant == 'sch' else "Q9-post"
    fn = "core_%s_worst" % variant
    ex = ["v(%s)+10" % chg[0], "v(c4)+8", "v(s0)+6", "v(s1)+4", "v(s2)+2", "v(s3)"]
    t += "\n".join(S.plot_cmds(fn, q + "-worst-case", ex)) + "\n"
    t += ".endc\n.end\n"
    S.run(fn, t)
    S.ps2png(fn)


def main():
    random.seed(2026)
    gray = [i ^ (i >> 1) for i in range(512)]
    truth = gray + gray[-2::-1]
    walk = euler_walk(9)
    rnd = [random.randrange(512) for _ in range(1501)]
    res = {}
    for variant in ('sch', 'post'):
        r = {}
        e, _ = analyse(truth, V.run_vectors(
            BLOCK, variant, INP, OUT, [V.bits(x, INP) for x in truth],
            TV=2e-9, tag="core_%s_truth" % variant))
        r['truth_steps'], r['truth_errors'] = len(truth) - 1, e
        e1, rows1 = analyse(walk, V.run_vectors(
            BLOCK, variant, INP, OUT, [V.bits(x, INP) for x in walk],
            TV=2e-9, tag="core_%s_walk" % variant))
        e2, rows2 = analyse(rnd, V.run_vectors(
            BLOCK, variant, INP, OUT, [V.bits(x, INP) for x in rnd],
            TV=2e-9, tag="core_%s_rnd" % variant))
        r['walk_steps'], r['walk_errors'] = len(walk) - 1, e1
        r['rnd_steps'], r['rnd_errors'] = len(rnd) - 1, e2
        rows = sorted(rows1 + rows2, reverse=True)
        r['top'] = [dict(delay=d, out=o, edge=ed, v0=v0, v1=v1,
                         text="%s -> %s" % (desc(v0), desc(v1)))
                    for d, o, ed, v0, v1 in rows[:12]]
        r['worst_single'] = dict(zip(('delay', 'out', 'edge', 'v0', 'v1'), rows1[0]))
        r['worst_random'] = dict(zip(('delay', 'out', 'edge', 'v0', 'v1'), rows2[0]))
        r['tpd_max'] = rows[0][0]
        # per-output worst
        r['per_output'] = {}
        for o in OUT:
            for ed in ('rise', 'fall'):
                c = [x for x in rows if x[1] == o and x[2] == ed]
                r['per_output']["%s_%s" % (o, ed)] = c[0][0] if c else None
        r['hinted'] = hinted(variant)
        hv = [x for x in r['hinted'].values() if x]
        r['hinted_max'] = max(hv)
        worst_plot(variant, rows[0][3], rows[0][4], rows[0][1])
        res[variant] = r
        print("%-4s truth %d/%d errors | search errors %d | C0-path max %.1f ps | "
              "tpd,max %.1f ps  (%s %s, %s)" % (
                  variant, r['truth_errors'], r['truth_steps'], e1 + e2,
                  r['hinted_max'] * 1e12, r['tpd_max'] * 1e12, rows[0][1], rows[0][2],
                  r['top'][0]['text']))
    json.dump(res, open(os.path.join(S.HERE, 'results', 'core.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
