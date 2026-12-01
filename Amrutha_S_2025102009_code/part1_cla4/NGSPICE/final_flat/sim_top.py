#!/usr/bin/env python3
"""Q6, Q8, Q10, Q11: the complete circuit of Fig. 1(i)
(input registers -> 4-bit CLA -> output registers), schematic and post-layout.

Timing convention: rising clock edges (50 %) at T0 + n*T.  Vector n is
applied half a period before edge n, captured by the input registers at
edge n, and its sum is captured by the output registers at edge n+1.  The
outputs are checked just before edge n+2.

Requires results/dff.json and results/core.json (run sim_dff.py, sim_core.py).
"""
import bisect
import json
import os
import random

import simlib as S
import vecsim as V

A = ['a%d' % i for i in range(4)]
B = ['b%d' % i for i in range(4)]
INP = A + B + ['cin']
OUT = ['s0', 's1', 's2', 's3', 'cout']
DNODES = ['sd0', 'sd1', 'sd2', 'sd3', 'cd4']       # D pins of the output registers
BLOCK = 'CLA4_TOP'
RES = os.path.join(S.HERE, 'results')


def expect(x):
    a, b, c = x & 15, (x >> 4) & 15, x >> 8
    t = a + b + c
    o = {'s%d' % i: (t >> i) & 1 for i in range(4)}
    o['cout'] = (t >> 4) & 1
    return o


def deck(variant, seq, T, tag, plots=(), power=None, dnodes=False, tstep=2e-12):
    T0 = T
    n = len(seq)
    tend = T0 + (n + 1.2) * T
    vecs = [V.bits(x, INP) for x in seq]
    t = S.header("CLA4 top (%s) T=%.4gns %s" % (variant, T * 1e9, tag),
                 [BLOCK] if variant == 'post' else [])
    t += "VCLK clk 0 PULSE(0 1.8 %.6gn 50p 50p %.6gn %.6gn)\n" % (
        (T0 - S.TR / 2) * 1e9, (T / 2 - S.TR) * 1e9, T * 1e9)
    for name in INP:
        ev = [((T0 + k * T - T / 2 - S.TR / 2) if k else 0, vecs[k][name]) for k in range(n)]
        t += S.pwl(name, ev, tend) + "\n"
    t += "Xdut %s vdd 0 %s\n" % (" ".join(V.ports(BLOCK)), S.dut(BLOCK, variant))
    t += S.CONTROL_HEAD + "tran %gp %.6gn\n" % (tstep * 1e12, tend * 1e9)
    if power:
        t1, t2 = power
        t += "meas tran qvdd INTEG i(VDD) FROM=%.6gn TO=%.6gn\n" % (t1 * 1e9, t2 * 1e9)
    for p in plots:
        t += "\n".join(S.plot_cmds(*p)) + "\n"
    outs = ["v(%s)" % o for o in OUT]
    if dnodes:
        outs += ["v(xdut.%s)" % d for d in DNODES]
    t += "linearize %s\nset wr_singlescale\nset wr_vecnames\n" % " ".join(outs)
    t += "wrdata data/%s.txt %s\n" % (tag, " ".join(outs))
    t += ".endc\n.end\n"
    return t, T0


def run(variant, seq, T, tag, plots=(), power=None, dnodes=False):
    text, T0 = deck(variant, seq, T, tag, plots, power, dnodes)
    m, _ = S.run(tag, text)
    ncol = len(OUT) + (len(DNODES) if dnodes else 0)
    t, cols = V._read(tag, ncol)
    for p in plots:
        S.ps2png(p[0])
    errors, got = 0, []
    for n in range(len(seq) - 1):
        ts = T0 + (n + 2) * T - 30e-12
        exp = expect(seq[n])
        row = {}
        for i, o in enumerate(OUT):
            v = S.sample(t, cols[i], ts)
            b = 1 if v > 0.9 * S.VDD else 0 if v < 0.1 * S.VDD else None
            row[o] = b
            if b != exp[o]:
                errors += 1
        got.append(row)
    arrival = None
    if dnodes:
        arrival = []
        for n in range(1, len(seq)):
            t_launch = T0 + n * T
            a = bisect.bisect_left(t, t_launch)
            b = bisect.bisect_left(t, t_launch + T - 1e-12)
            last = 0.0
            for i in range(len(OUT), ncol):
                cr = S.crossings(t[a:b + 1], cols[i][a:b + 1])
                if cr:
                    last = max(last, cr[-1][0] - t_launch)
            arrival.append(last)
    os.remove(os.path.join(S.HERE, 'data', tag + '.txt'))
    return dict(errors=errors, got=got, meas=m, arrival=arrival, T0=T0)


def fmt(x):
    return "A=%s B=%s Cin=%d" % (format(x & 15, '04b'), format((x >> 4) & 15, '04b'), x >> 8)


def main():
    random.seed(7)
    dff = json.load(open(os.path.join(RES, 'dff.json')))
    core = json.load(open(os.path.join(RES, 'core.json')))
    res = {}

    # ---- vector sets ---------------------------------------------------
    func = [0x000, 0x00F, 0x10F, 0x0F0, 0x1F0, 0x035, 0x0A5, 0x15A, 0x0FF, 0x1FF,
            0x081, 0x077, 0x1C3, 0x09E, 0x118, 0x000, 0x000]
    HINT0, HINT1 = 0x00F, 0x10F                  # A=1111 B=0000, Cin 0 / 1
    stress = [HINT0, HINT1, HINT0, HINT1]
    seen = set()
    for row in core['post']['top'] + core['sch']['top']:
        pair = (row['v0'], row['v1'])
        if pair not in seen and len(seen) < 8:
            seen.add(pair)
            stress += [pair[0], pair[1], pair[0]]
    stress += [random.randrange(512) for _ in range(14)] + [0, 0]
    crit = [HINT0, HINT1] * 7 + [HINT0, HINT0]   # every output toggles each cycle
    rnd = [random.randrange(512) for _ in range(14)] + [0, 0]

    for variant in ('sch', 'post'):
        r = {}
        q6 = "Q6" if variant == 'sch' else "Q8-post"
        # ---- functional test at 250 MHz --------------------------------
        T = 4e-9
        fn = "top_%s_func" % variant
        f = run(variant, func, T, fn, plots=[
            (fn + "_in", q6 + "-full-circuit-inputs",
             ["v(clk)+20"] + ["v(a%d)+%d" % (i, 18 - 2 * (3 - i) - 0) for i in (3, 2, 1, 0)][0:0] +
             ["v(cin)+18"] + ["v(a%d)+%d" % (i, 10 + 2 * i) for i in (3, 2, 1, 0)] +
             ["v(b%d)+%d" % (i, 2 + 2 * i) for i in (3, 2, 1, 0)]),
            (fn + "_out", q6 + "-full-circuit-outputs",
             ["v(clk)+12.5", "v(cout)+10", "v(s3)+7.5", "v(s2)+5", "v(s1)+2.5", "v(s0)"])])
        r['func_errors'] = f['errors']
        r['func_table'] = [dict(n=n, vec=fmt(func[n]), a=func[n] & 15, b=(func[n] >> 4) & 15,
                                cin=func[n] >> 8, expect=expect(func[n]), got=f['got'][n])
                           for n in range(len(func) - 1)]
        # ---- register-to-register arrival times at a slow clock ---------
        s = run(variant, stress, 3e-9, "top_%s_arrival" % variant, dnodes=True)
        r['stress_errors_slow'] = s['errors']
        r['t_launch_to_d'] = max(s['arrival'])
        k = s['arrival'].index(r['t_launch_to_d'])
        r['t_launch_to_d_case'] = "%s -> %s" % (fmt(stress[k - 1]), fmt(stress[k]))
        hint_arr = [s['arrival'][i] for i in range(1, 4)]
        r['t_launch_to_d_hint'] = max(hint_arr)
        # ---- maximum clock: bisect the period ---------------------------
        lo, hi = 0.25e-9, 3e-9
        while hi - lo > 2e-12:
            mid = 0.5 * (lo + hi)
            if run(variant, stress, mid, "top_%s_bisect" % variant)['errors'] == 0:
                hi = mid
            else:
                lo = mid
        r['tmin_sim'] = hi
        r['fmax_sim'] = 1 / hi
        # ---- formula of Q10 --------------------------------------------
        d = dff[variant]
        tpd = core[variant]['tpd_max']
        r['tpd_max'] = tpd
        r['tpd_hint'] = core[variant]['hinted_max']
        r['tsetup'], r['thold'], r['tcq'] = d['tsetup'], d['thold'], d['tcq']
        r['t_formula'] = tpd + d['tsetup'] + d['thold']
        r['fmax_formula'] = 1 / r['t_formula']
        r['t_formula_hint'] = r['tpd_hint'] + d['tsetup'] + d['thold']
        r['fmax_formula_hint'] = 1 / r['t_formula_hint']
        chk = run(variant, stress, r['t_formula'], "top_%s_at_formula" % variant)
        r['errors_at_formula'] = chk['errors']
        chk = run(variant, crit, r['t_formula_hint'], "top_%s_at_formula_hint" % variant)
        r['errors_at_formula_hint'] = chk['errors']
        # reliable operating period: simulated minimum plus 5 % margin
        r['t_op'] = max(r['tmin_sim'] * 1.05, r['t_formula'])
        r['f_op'] = 1 / r['t_op']
        # ---- plots and power at the operating frequency -----------------
        q10 = "Q6-fmax" if variant == 'sch' else "Q10-post"
        Top = r['t_op']
        fn = "top_%s_fmax" % variant
        t1, t2 = Top + 2 * Top, Top + 12 * Top           # 10 full cycles
        p = run(variant, crit, Top, fn, power=(t1, t2), plots=[
            (fn, q10 + "-at-fmax",
             ["v(clk)+12.5", "v(cin)+10", "v(cout)+7.5", "v(s3)+5", "v(s1)+2.5", "v(s0)"])])
        r['errors_at_fop'] = p['errors']
        r['p_crit'] = -S.VDD * p['meas']['qvdd'] / (t2 - t1)
        p2 = run(variant, rnd, Top, "top_%s_power_rnd" % variant, power=(t1, t2))
        r['p_rnd'] = -S.VDD * p2['meas']['qvdd'] / (t2 - t1)
        r['errors_rnd_fop'] = p2['errors']
        r['pdp_crit'] = r['p_crit'] * tpd
        r['pdp_rnd'] = r['p_rnd'] * tpd
        # just beyond the limit, to show the failure
        Tf = r['tmin_sim'] * 0.93
        fn = "top_%s_toofast" % variant
        pf = run(variant, crit + stress, Tf, fn, plots=[
            (fn, q10 + "-beyond-fmax",
             ["v(clk)+12.5", "v(cin)+10", "v(cout)+7.5", "v(s3)+5", "v(s1)+2.5", "v(s0)"])])
        r['t_fail_demo'], r['errors_fail_demo'] = Tf, pf['errors']
        res[variant] = r
        print("%-4s func errors %d | clk->D max %.0f ps | Tmin(sim) %.0f ps (%.0f MHz) | "
              "formula %.0f ps (%.0f MHz, errors there: %d) | P(crit) %.1f uW  P(rnd) %.1f uW "
              "at %.0f MHz | PDP %.1f fJ" % (
                  variant, r['func_errors'], r['t_launch_to_d'] * 1e12, r['tmin_sim'] * 1e12,
                  r['fmax_sim'] / 1e6, r['t_formula'] * 1e12, r['fmax_formula'] / 1e6,
                  r['errors_at_formula'], r['p_crit'] * 1e6, r['p_rnd'] * 1e6,
                  r['f_op'] / 1e6, r['pdp_crit'] * 1e15))
    json.dump(res, open(os.path.join(RES, 'top.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
