#!/usr/bin/env python3
"""Q4: D flip-flop clock-to-Q, setup and hold time (schematic and post-layout).

Clock edges (50 % points) are at 1 ns, 3 ns, 5 ns.  The edge at 3 ns is the
one being characterised.  Q drives one 20/10 inverter.

Definitions used:
  t_cq    : 50 % CLK rising -> 50 % Q, data stable 1 ns before the edge.
  t_setup : smallest D-before-CLK time for which the edge still captures the
            new data with t_cq no more than 10 % above its nominal value.
  t_hold  : smallest D-after-CLK time for which the captured data is kept with
            t_cq no more than 10 % above nominal (negative = D may change
            before the clock edge).
The "fail" values are the points where capture is lost altogether.
"""
import json
import os

import simlib as S

EDGE = 3e-9
TEND = 6e-9


def deck(variant, d_events_list, tag, plot=None):
    """One DFF per entry of d_events_list (all share the clock)."""
    t = S.header("DFF characterisation (%s) %s" % (variant, tag),
                 ['BLK_DFF'] if variant == 'post' else [])
    t += "VCLK clk 0 PULSE(0 1.8 0.975n 50p 50p 0.95n 2n)\n"
    for i, ev in enumerate(d_events_list):
        t += S.pwl("d%d" % i, ev, TEND) + "\n"
        t += "X%d d%d clk q%d vdd 0 %s\n" % (i, i, i, S.dut('BLK_DFF', variant))
        t += "XL%d q%d ql%d vdd 0 INV\n" % (i, i, i)
    t += S.CONTROL_HEAD + "tran 1p 6n\n"
    for i in range(len(d_events_list)):
        t += ("meas tran tr%d TRIG v(clk) VAL=0.9 RISE=2 TARG v(q%d) VAL=0.9 RISE=1 TD=2.5n\n" % (i, i))
        t += ("meas tran tf%d TRIG v(clk) VAL=0.9 RISE=2 TARG v(q%d) VAL=0.9 FALL=1 TD=2.5n\n" % (i, i))
        t += "meas tran qa%d FIND v(q%d) AT=3.9n\n" % (i, i)
        t += "meas tran qb%d FIND v(q%d) AT=4.9n\n" % (i, i)
    if plot:
        t += "\n".join(S.plot_cmds(*plot)) + "\n"
    t += ".endc\n.end\n"
    return t


def ev_setup(value, tsu):
    """Old data captured at edge 1, new `value` arrives tsu before edge 2."""
    return [(0, 1 - value), (EDGE - tsu - S.TR / 2, value)]


def ev_hold(value, th):
    """`value` arrives 1 ns early and is removed th after the edge."""
    return [(0, 1 - value), (EDGE - 1e-9, value), (EDGE + th - S.TR / 2, 1 - value)]


def one(variant, ev, value, tag):
    m, _ = S.run("dff_%s_%s" % (variant, tag), deck(variant, [ev], tag))
    tcq = m.get('tr0' if value else 'tf0')
    good = lambda v: (v > 0.9 * S.VDD) if value else (v < 0.1 * S.VDD)
    ok = tcq is not None and 'qa0' in m and good(m['qa0'])
    return ok, tcq


def bisect(pred, lo_fail, hi_pass, tol=0.5e-12):
    """pred(x) true at hi_pass, false at lo_fail."""
    while hi_pass - lo_fail > tol:
        mid = 0.5 * (lo_fail + hi_pass)
        if pred(mid):
            hi_pass = mid
        else:
            lo_fail = mid
    return hi_pass


def characterise(variant):
    r = {}
    for value, nm in ((1, 'rise'), (0, 'fall')):
        ok, tcq = one(variant, ev_setup(value, 1e-9), value, 'tcq_' + nm)
        assert ok, (variant, nm)
        r['tcq_' + nm] = tcq
        lim = 1.1 * tcq

        def su10(x):
            ok, t = one(variant, ev_setup(value, x), value, 'su_' + nm)
            return ok and t <= lim

        def sufail(x):
            return one(variant, ev_setup(value, x), value, 'su_' + nm)[0]

        r['tsu10_' + nm] = bisect(su10, -200e-12, 600e-12)
        r['tsufail_' + nm] = bisect(sufail, -200e-12, 600e-12)

        def h10(x):
            ok, t = one(variant, ev_hold(value, x), value, 'h_' + nm)
            return ok and t <= lim

        def hfail(x):
            return one(variant, ev_hold(value, x), value, 'h_' + nm)[0]

        r['th10_' + nm] = bisect(h10, -500e-12, 500e-12)
        r['thfail_' + nm] = bisect(hfail, -500e-12, 500e-12)
        # t_cq versus setup curve for the report
        curve = []
        for k in range(0, 41):
            x = r['tsufail_' + nm] + k * 5e-12
            ok, t = one(variant, ev_setup(value, x), value, 'su_' + nm)
            if ok:
                curve.append((x, t))
        r['curve_' + nm] = curve
    r['tcq'] = max(r['tcq_rise'], r['tcq_fall'])
    r['tsetup'] = max(r['tsu10_rise'], r['tsu10_fall'])
    r['thold'] = max(r['th10_rise'], r['th10_fall'])
    return r


def plots(variant, r):
    q = "Q4" if variant == 'sch' else "Q5-post"
    # clock-to-Q waveform
    ev = [(0, 0), (2e-9, 1), (4e-9, 0)]
    S.run("dff_%s_plot_tcq" % variant, deck(
        variant, [ev], "clk-to-Q",
        ("dff_%s_clkq" % variant, q + "-DFF-clk-to-Q",
         ["v(clk)+4", "v(d0)+2", "v(q0)"])))
    S.ps2png("dff_%s_clkq" % variant)
    # setup sweep: five flip-flops, D arriving progressively later
    ts = r['tsufail_rise']
    offs = [ts + 60e-12, ts + 20e-12, ts + 2e-12, ts - 2e-12, ts - 20e-12]
    S.run("dff_%s_plot_setup" % variant, deck(
        variant, [ev_setup(1, x) for x in offs], "setup sweep",
        ("dff_%s_setup" % variant, q + "-DFF-setup",
         ["v(clk)"] + ["v(d%d)" % i for i in range(5)] + ["v(q%d)" % i for i in range(5)],
         ("2.6n", "4n"))))
    S.ps2png("dff_%s_setup" % variant)
    th = r['thfail_rise']
    offs = [th + 60e-12, th + 20e-12, th + 2e-12, th - 2e-12, th - 20e-12]
    S.run("dff_%s_plot_hold" % variant, deck(
        variant, [ev_hold(1, x) for x in offs], "hold sweep",
        ("dff_%s_hold" % variant, q + "-DFF-hold",
         ["v(clk)"] + ["v(d%d)" % i for i in range(5)] + ["v(q%d)" % i for i in range(5)],
         ("2.6n", "4n"))))
    S.ps2png("dff_%s_hold" % variant)
    return dict(setup_offsets=[ts + 60e-12, ts + 20e-12, ts + 2e-12, ts - 2e-12, ts - 20e-12],
                hold_offsets=offs)


def main():
    out = {}
    for v in ('sch', 'post'):
        r = characterise(v)
        r['plot_info'] = plots(v, r)
        out[v] = r
        print("%-4s tcq rise/fall %.1f/%.1f ps | tsu(10%%) %.1f/%.1f ps (fail %.1f/%.1f)"
              " | thold(10%%) %.1f/%.1f ps (fail %.1f/%.1f)" % (
                  v, r['tcq_rise'] * 1e12, r['tcq_fall'] * 1e12,
                  r['tsu10_rise'] * 1e12, r['tsu10_fall'] * 1e12,
                  r['tsufail_rise'] * 1e12, r['tsufail_fall'] * 1e12,
                  r['th10_rise'] * 1e12, r['th10_fall'] * 1e12,
                  r['thfail_rise'] * 1e12, r['thfail_fall'] * 1e12))
    os.makedirs(os.path.join(S.HERE, 'results'), exist_ok=True)
    json.dump(out, open(os.path.join(S.HERE, 'results', 'dff.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
