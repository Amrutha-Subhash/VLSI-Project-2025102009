#!/usr/bin/env python3
"""Part II: SIMD-reconfigurable 8-bit adder, schematic and post-layout (flat
extraction).  Every sum bit drives a 20/10 inverter (inside the cores).

Configurations:  SIMD8_CORE with mode=0 ('simd0') and mode=1 ('simd1'), and
the baseline BASE8_CORE ('base', c4 wired straight to CLA1's c0).

usage: sim_simd.py [stage ...]   stages: cgate func crit search power  (default all)
Results are merged into results/part2.json.
"""
import json
import os
import random
import sys

import simlib as S
import vecsim as V
import simd_common as C

RES = os.path.join(S.HERE, 'results')
RJ = os.path.join(RES, 'part2.json')
PART1_DFF = os.path.join(S.HERE, '..', '..', '..', 'Part1_CLA4', 'NGSPICE',
                         'final_flat', 'results', 'dff.json')
CONFIGS = {'base': ('BASE8_CORE', 0), 'simd0': ('SIMD8_CORE', 0), 'simd1': ('SIMD8_CORE', 1)}
VARIANTS = ('sch', 'post')


def load():
    return json.load(open(RJ)) if os.path.exists(RJ) else {}


def save(r):
    os.makedirs(RES, exist_ok=True)
    json.dump(r, open(RJ, 'w'), indent=1)


def inputs_of(block):
    return C.INP_SIMD if block.startswith('SIMD8') else C.INP_BASE


def qlabel(q, variant):
    return "PartII-%s-%s" % (q, 'sch' if variant == 'sch' else 'post')


# ---------------------------------------------------------------------------
def deck_vectors(block, variant, seq, T, title, power=None, plots=(), save_tag=None,
                 extra_out=(), tstep=2e-12):
    """PWL inputs changing at k*T (k >= 1), outputs written to data/<save_tag>."""
    inp = inputs_of(block)
    n = len(seq)
    tend = n * T
    vecs = [C.bits(x, inp) for x in seq]
    t = S.header(title, [block] if variant == 'post' else [])
    for name in inp:
        ev = [((k * T - S.TR / 2) if k else 0, vecs[k][name]) for k in range(n)]
        t += S.pwl(name, ev, tend) + "\n"
    t += "Xdut %s vdd 0 %s\n" % (" ".join(V.ports(block)), S.dut(block, variant))
    t += S.CONTROL_HEAD + "tran %gp %.6gn\n" % (tstep * 1e12, tend * 1e9)
    if power:
        t += "meas tran qvdd INTEG i(VDD) FROM=%.6gn TO=%.6gn\n" % (power[0] * 1e9, power[1] * 1e9)
    for p in plots:
        t += "\n".join(S.plot_cmds(*p)) + "\n"
    if save_tag:
        outs = ["v(%s)" % o for o in C.OUT] + list(extra_out)
        t += "linearize %s\nset wr_singlescale\nset wr_vecnames\n" % " ".join(outs)
        t += "wrdata data/%s.txt %s\n" % (save_tag, " ".join(outs))
    t += ".endc\n.end\n"
    return t


def check_outputs(tag, seq, T):
    t, cols = V._read(tag, len(C.OUT))
    errors, got = 0, []
    for k in range(len(seq)):
        ts = (k + 1) * T - 30e-12
        exp = C.expect(seq[k])
        row = {}
        for i, o in enumerate(C.OUT):
            v = S.sample(t, cols[i], ts)
            b = 1 if v > 0.9 * S.VDD else 0 if v < 0.1 * S.VDD else None
            row[o] = b
            errors += b != exp[o]
        got.append(row)
    return errors, got


# ---- 1. carry-gating cell ---------------------------------------------------
def stage_cgate(R):
    out = {}
    for variant in VARIANTS:
        # truth table (cy, mode) = 00 01 10 11, then cy toggling with mode 0 for delays,
        # load = 6 NAND2 inputs (what c4g drives inside CLA1)
        t = S.header("Carry-gating cell (%s)" % variant, ['BLK_CGATE'] if variant == 'post' else [])
        seq = [(0, 0), (0, 1), (1, 0), (1, 1), (0, 0), (1, 0), (0, 0), (1, 1), (1, 0)]
        TV = 1e-9
        t += S.pwl('cy', [((k * TV - S.TR / 2) if k else 0, s[0]) for k, s in enumerate(seq)],
                   len(seq) * TV) + "\n"
        t += S.pwl('mode', [((k * TV - S.TR / 2) if k else 0, s[1]) for k, s in enumerate(seq)],
                   len(seq) * TV) + "\n"
        t += "Xdut cy mode cg vdd 0 %s\n" % S.dut('BLK_CGATE', variant)
        for i in range(6):     # c4g drives 4 carry NAND2 + 2 XOR NAND2 inputs in CLA1
            t += "XL%d cg vdd l%d vdd 0 NAND2\n" % (i, i)
        t += S.CONTROL_HEAD + "tran 1p %gn\n" % (len(seq) * TV * 1e9)
        t += "meas tran tplh TRIG v(cy) VAL=0.9 RISE=2 TARG v(cg) VAL=0.9 RISE=2\n"
        t += "meas tran tphl TRIG v(cy) VAL=0.9 FALL=2 TARG v(cg) VAL=0.9 FALL=2\n"
        t += "meas tran tm_off TRIG v(mode) VAL=0.9 RISE=2 TARG v(cg) VAL=0.9 FALL=3\n"
        for k in range(len(seq)):
            t += "meas tran v%d FIND v(cg) AT=%gn\n" % (k, ((k + 1) * TV - 50e-12) * 1e9)
        fn = "cgate_%s" % variant
        t += "\n".join(S.plot_cmds(fn, qlabel("Q2-carry-gating-cell", variant),
                                   ["v(mode)+4", "v(cy)+2", "v(cg)"])) + "\n.endc\n.end\n"
        m, _ = S.run(fn, t)
        S.ps2png(fn)
        tt = []
        err = 0
        for k, (cy, mode) in enumerate(seq):
            v = m.get('v%d' % k)
            b = 1 if v > 1.62 else 0 if v < 0.18 else None
            exp = cy & (1 - mode)
            err += b != exp
            tt.append(dict(cy=cy, mode=mode, cg=b, expect=exp, v=v))
        out[variant] = dict(table=tt[:4], errors=err, tplh=m.get('tplh'), tphl=m.get('tphl'),
                            t_mode_kill=m.get('tm_off'))
        print("cgate %-4s errors %d  tpLH %.1f ps  tpHL %.1f ps" % (
            variant, err, out[variant]['tplh'] * 1e12, out[variant]['tphl'] * 1e12))
    R['cgate'] = out


# ---- 2. functional verification ------------------------------------------
DIRECTED = [(0x00, 0x00, 0), (0xFF, 0x01, 0), (0xFF, 0x00, 1), (0x0F, 0x01, 0),
            (0xF0, 0x10, 0), (0x80, 0x80, 0), (0x7F, 0x01, 0), (0xAA, 0x55, 1),
            (0x99, 0x99, 0), (0x3C, 0xC3, 1), (0x0F, 0x0F, 1), (0xFF, 0xFF, 1),
            (0x12, 0x34, 0), (0x88, 0x88, 1), (0x00, 0x00, 0)]


def stage_func(R):
    random.seed(2026)
    out = {}
    for cfg, (block, mode) in CONFIGS.items():
        inp = inputs_of(block)
        seq = [C.vec(a, b, c, mode) for a, b, c in DIRECTED]
        seq += [C.vec(random.randrange(256), random.randrange(256), random.randrange(2), mode)
                for _ in range(600)]
        for variant in VARIANTS:
            r = V.run_vectors(block, variant, inp, C.OUT, [C.bits(x, inp) for x in seq],
                              TV=2e-9, tag="func_%s_%s" % (cfg, variant), chunk=80, workers=10)
            err = 0
            for k, st in enumerate(r, 1):
                exp = C.expect(seq[k])
                err += sum(st['values'][o] != exp[o] for o in C.OUT)
            # directed table + plot
            T = 2e-9
            dseq = [C.vec(a, b, c, mode) for a, b, c in DIRECTED]
            tag = "funcplot_%s_%s" % (cfg, variant)
            q = qlabel("Q1-func-%s" % cfg, variant)
            text = deck_vectors(block, variant, dseq, T, "functional %s" % cfg, save_tag=tag,
                                plots=[(tag + "_out", q + "-outputs",
                                        ["v(c0)+22"] + ["v(c8)+20", "v(c4)+18"] +
                                        ["v(s%d)+%d" % (i, 2 * i) for i in range(8)])])
            S.run(tag, text)
            S.ps2png(tag + "_out")
            derr, got = check_outputs(tag, dseq, T)
            table = []
            for k, x in enumerate(dseq):
                g = got[k]
                s = sum((g['s%d' % i] or 0) << i for i in range(8))
                e = C.expect(x)
                es = sum(e['s%d' % i] << i for i in range(8))
                table.append(dict(vec=C.desc(x), got_s=s, got_c4=g['c4'], got_c8=g['c8'],
                                  exp_s=es, exp_c4=e['c4'], exp_c8=e['c8']))
            out.setdefault(cfg, {})[variant] = dict(steps=len(seq) - 1, errors=err,
                                                    directed_errors=derr, table=table)
            print("func %-5s %-4s %d steps, %d output errors | directed plot errors %d" % (
                cfg, variant, len(seq) - 1, err, derr))
    R['func'] = out


# ---- 3. critical path of the handout: A=FF, B=00, Cin0 toggling -----------
def crit_deck(block, variant, mode, fn, q):
    t = S.header("%s critical path A=FF B=00 C0 toggling, mode=%d (%s)" % (block, mode, variant),
                 [block] if variant == 'post' else [])
    for i in range(8):
        t += "VA%d a%d 0 DC 1.8\nVB%d b%d 0 DC 0\n" % (i, i, i, i)
    if block.startswith('SIMD8'):
        t += "VMODE mode 0 DC %g\n" % (1.8 * mode)
    t += "VC0 c0 0 PULSE(0 1.8 1.975n 50p 50p 2.95n 6n)\n"
    t += "Xdut %s vdd 0 %s\n" % (" ".join(V.ports(block)), S.dut(block, variant))
    t += S.CONTROL_HEAD + "tran 1p 8n\n"
    for o in C.S8:
        t += "meas tran %s_hl TRIG v(c0) VAL=0.9 RISE=1 TARG v(%s) VAL=0.9 FALL=1\n" % (o, o)
        t += "meas tran %s_lh TRIG v(c0) VAL=0.9 FALL=1 TARG v(%s) VAL=0.9 RISE=1\n" % (o, o)
    for o in ('c4', 'c8'):
        t += "meas tran %s_lh TRIG v(c0) VAL=0.9 RISE=1 TARG v(%s) VAL=0.9 RISE=1\n" % (o, o)
        t += "meas tran %s_hl TRIG v(c0) VAL=0.9 FALL=1 TARG v(%s) VAL=0.9 FALL=1\n" % (o, o)
    sig = ["v(c0)", "v(c4)", "v(s0)", "v(s3)", "v(s4)", "v(s7)", "v(c8)"]
    if block.startswith('SIMD8'):
        # carry through the gating cell alone (c4 -> c4g inside the adder)
        t += "meas tran g_lh TRIG v(c4) VAL=0.9 RISE=1 TARG v(xdut.c4g) VAL=0.9 RISE=1\n"
        t += "meas tran g_hl TRIG v(c4) VAL=0.9 FALL=1 TARG v(xdut.c4g) VAL=0.9 FALL=1\n"
        sig.insert(2, "v(xdut.c4g)")
    n = len(sig)
    t += "\n".join(S.plot_cmds(fn, q, ["%s+%d" % (s, 2 * (n - 1 - i)) for i, s in enumerate(sig)])) + "\n"
    t += "\n".join(S.plot_cmds(fn + "_zoom", q + "-zoom", sig, ("1.95n", "2.9n"))) + "\n"
    t += "linearize %s\nset wr_singlescale\nset wr_vecnames\n" % " ".join(sig)
    t += "wrdata data/%s.txt %s\n" % (fn, " ".join(sig))
    t += ".endc\n.end\n"
    return t


def mode_switch(variant):
    """Reconfiguration delay: A=FF B=01 C0=0 (CLA0 carries out), mode toggling."""
    block = 'SIMD8_CORE'
    t = S.header("SIMD8 mode switching (%s)" % variant, [block] if variant == 'post' else [])
    a, b = 0xFF, 0x01
    for i in range(8):
        t += "VA%d a%d 0 DC %g\nVB%d b%d 0 DC %g\n" % (i, i, 1.8 * ((a >> i) & 1), i, i,
                                                       1.8 * ((b >> i) & 1))
    t += "VC0 c0 0 DC 0\nVMODE mode 0 PULSE(0 1.8 1.975n 50p 50p 1.95n 4n)\n"
    t += "Xdut %s vdd 0 %s\n" % (" ".join(V.ports(block)), S.dut(block, variant))
    t += S.CONTROL_HEAD + "tran 1p 6n\n"
    # mode 0 -> 1: upper sum 0000 -> 1111, c8 1 -> 0 ; mode 1 -> 0 reverses
    for o in ('s4', 's7'):
        t += "meas tran %s_m01 TRIG v(mode) VAL=0.9 RISE=1 TARG v(%s) VAL=0.9 RISE=1\n" % (o, o)
        t += "meas tran %s_m10 TRIG v(mode) VAL=0.9 FALL=1 TARG v(%s) VAL=0.9 FALL=1\n" % (o, o)
    t += "meas tran c8_m01 TRIG v(mode) VAL=0.9 RISE=1 TARG v(c8) VAL=0.9 FALL=1\n"
    t += "meas tran c8_m10 TRIG v(mode) VAL=0.9 FALL=1 TARG v(c8) VAL=0.9 RISE=1\n"
    fn = "modeswitch_%s" % variant
    t += "\n".join(S.plot_cmds(fn, qlabel("Q3-mode-switch-A=FF-B=01", variant),
                               ["v(mode)+12", "v(c4)+10", "v(xdut.c4g)+8", "v(s4)+6",
                                "v(s7)+4", "v(c8)+2", "v(s0)"])) + "\n.endc\n.end\n"
    m, _ = S.run(fn, t)
    S.ps2png(fn)
    return {k: m.get(k) for k in ('s4_m01', 's4_m10', 's7_m01', 's7_m10', 'c8_m01', 'c8_m10')}


def stage_crit(R):
    out = {}
    for cfg, (block, mode) in CONFIGS.items():
        for variant in VARIANTS:
            fn = "crit_%s_%s" % (cfg, variant)
            m, _ = S.run(fn, crit_deck(block, variant, mode, fn,
                                       qlabel("Q3-critical-A=FF-B=00-Cin0-%s" % cfg, variant)))
            S.ps2png(fn)
            S.ps2png(fn + "_zoom")
            keys = ["%s_%s" % (o, e) for o in C.S8 for e in ('hl', 'lh')] + \
                   ['c4_lh', 'c4_hl', 'c8_lh', 'c8_hl', 'g_lh', 'g_hl']
            h = {k: m.get(k) for k in keys if m.get(k) is not None}
            outs = {k: v for k, v in h.items() if not k.startswith('g_')}
            worst = max(outs, key=outs.get)
            out.setdefault(cfg, {})[variant] = dict(
                meas=h, tpd_c0_max=outs[worst], slowest=worst,
                s7_hl=h.get('s7_hl'), s7_lh=h.get('s7_lh'),
                s7_worst=max(h.get('s7_hl') or 0, h.get('s7_lh') or 0) or None)
            print("crit %-5s %-4s  Cin0->slowest %-6s %.1f ps | Cin0->S7 rise-edge %s ps" % (
                cfg, variant, worst, outs[worst] * 1e12,
                "%.1f" % (h['s7_hl'] * 1e12) if h.get('s7_hl') else '-'))
    for variant in VARIANTS:
        out.setdefault('mode_switch', {})[variant] = mode_switch(variant)
        ms = out['mode_switch'][variant]
        print("mode switch %-4s " % variant +
              " ".join("%s %.1f" % (k, v * 1e12) for k, v in ms.items() if v))
    R['crit'] = out


# ---- 4. worst-case delay search ------------------------------------------
def search_seq(mode, rng):
    seq = [C.vec(0, 0, 0, mode)]
    # (a) carry-chain transitions: all-propagate states, one input bit flips
    for _ in range(250):
        a = rng.randrange(256)
        b = (~a) & 255
        c0 = rng.randrange(2)
        base = C.vec(a, b, c0, mode)
        bit = rng.choice(list(range(0, 4)) + list(range(8, 12)) + [16] * 3)
        seq += [base, base ^ (1 << bit), base]
    # (b) random multi-bit transitions
    seq += [C.vec(rng.randrange(256), rng.randrange(256), rng.randrange(2), mode)
            for _ in range(900)]
    return seq


def stage_search(R):
    out = {}
    for cfg, (block, mode) in CONFIGS.items():
        rng = random.Random(77)            # identical vectors for every configuration
        seq = search_seq(mode, rng)
        inp = inputs_of(block)
        for variant in VARIANTS:
            r = V.run_vectors(block, variant, inp, C.OUT, [C.bits(x, inp) for x in seq],
                              TV=2e-9, tag="search_%s_%s" % (cfg, variant), chunk=80, workers=11)
            rows, err = [], 0
            for k, st in enumerate(r, 1):
                exp = C.expect(seq[k])
                err += sum(st['values'][o] != exp[o] for o in C.OUT)
                for o in C.OUT:
                    d = st['delay'][o]
                    if d:
                        rows.append((d[0], o, 'rise' if d[1] > 0 else 'fall', seq[k - 1], seq[k]))
            rows.sort(reverse=True)
            per = {}
            for o in C.OUT:
                c = [x[0] for x in rows if x[1] == o]
                per[o] = max(c) if c else None
            out.setdefault(cfg, {})[variant] = dict(
                steps=len(seq) - 1, errors=err, tpd_max=rows[0][0],
                top=[dict(delay=d, out=o, edge=e, text="%s -> %s" % (C.desc(v0), C.desc(v1)),
                          v0=v0, v1=v1) for d, o, e, v0, v1 in rows[:10]],
                per_output=per)
            print("search %-5s %-4s %d steps, %d errors, tpd,max %.1f ps (%s %s: %s)" % (
                cfg, variant, len(seq) - 1, err, rows[0][0] * 1e12, rows[0][1], rows[0][2],
                out[cfg][variant]['top'][0]['text']))
            # waveform of the worst transition
            v0, v1 = rows[0][3], rows[0][4]
            T = 2e-9
            tag = "worst_%s_%s" % (cfg, variant)
            text = deck_vectors(block, variant, [v0, v1, v0], T, "worst %s" % cfg, plots=[
                (tag, qlabel("Q3-worst-search-%s" % cfg, variant),
                 ["v(c0)+20", "v(c8)+18", "v(c4)+16"] + ["v(s%d)+%d" % (i, 2 * i) for i in range(8)])])
            S.run(tag, text)
            S.ps2png(tag)
    R['search'] = out


# ---- 5. power at fmax, penalties, EDP ------------------------------------
def stage_power(R):
    dff = json.load(open(PART1_DFF))
    out = {}
    rng = random.Random(11)
    rnd = [(rng.randrange(256), rng.randrange(256), rng.randrange(2)) for _ in range(14)]
    crit = [(0xFF, 0x00, k % 2) for k in range(14)]
    for variant in VARIANTS:
        d = dff[variant]
        # fmax from the assignment formula, with the slowest case of the SIMD adder
        # (t_pd,max of the worst-case search in mode 0); one clock for all three circuits
        tpd = max(R['search'][c][variant]['tpd_max'] for c in CONFIGS)
        T = tpd + d['tsetup'] + d['thold']
        o = dict(tpd_for_fmax=tpd, tsetup=d['tsetup'], thold=d['thold'], T=T, fmax=1 / T)
        own = {c: R['search'][c][variant]['tpd_max'] + d['tsetup'] + d['thold'] for c in CONFIGS}
        o['fmax_own'] = {c: 1 / v for c, v in own.items()}
        t1, t2 = 2 * T, 12 * T                     # 10 full cycles
        o['window'] = [t1, t2]
        for act, vecs in (('crit', crit), ('rnd', rnd)):
            for cfg, (block, mode) in CONFIGS.items():
                seq = [C.vec(a, b, c, mode) for a, b, c in vecs]
                tag = "power_%s_%s_%s" % (act, cfg, variant)
                plots = []
                if act == 'crit':
                    plots = [(tag, qlabel("Q4b-power-at-fmax-%s" % cfg, variant),
                              ["v(c0)+16", "v(c8)+14", "v(c4)+12", "v(s7)+10", "v(s4)+8",
                               "v(s3)+6", "v(s0)+4", "i(VDD)*1000"])]
                text = deck_vectors(block, variant, seq, T, "power %s %s" % (act, cfg),
                                    power=(t1, t2), plots=plots, save_tag=tag)
                m, _ = S.run(tag, text)
                if plots:
                    S.ps2png(tag)
                err, _ = check_outputs(tag, seq[:12], T)
                q = m['qvdd']
                P = -S.VDD * q / (t2 - t1)
                o.setdefault(act, {})[cfg] = dict(P=P, E_cycle=P * T, errors=err)
                print("power %-4s %-4s %-5s at %.0f MHz: %.3f mW, %.2f pJ/cycle, %d errors" % (
                    variant, act, cfg, 1e-6 / T, P * 1e3, P * T * 1e12, err))
        # penalties: delay from Cin0 to S7 (A=FF, B=00, Cin0 0->1) and power, mode 0
        cr = R['crit']
        tb = cr['base'][variant]['s7_hl']
        ts = cr['simd0'][variant]['s7_hl']
        o['delay'] = dict(base=tb, simd0=ts, d=ts - tb, pct=(ts - tb) / tb * 100,
                          base_f=cr['base'][variant]['s7_lh'], simd0_f=cr['simd0'][variant]['s7_lh'])
        for act in ('crit', 'rnd'):
            p = o[act]
            p['pen_pct_mode0'] = (p['simd0']['P'] - p['base']['P']) / p['base']['P'] * 100
            p['pen_pct_mode1'] = (p['simd1']['P'] - p['base']['P']) / p['base']['P'] * 100
            # EDP = Pavg * tpd^2 with tpd = Cin0->S7 (mode 0 / baseline);
            # mode 1 uses its own Cin0 -> slowest-output delay (S7 does not toggle)
            tp = {'base': tb, 'simd0': ts, 'simd1': cr['simd1'][variant]['tpd_c0_max']}
            for c in CONFIGS:
                p[c]['tpd'] = tp[c]
                p[c]['EDP'] = p[c]['P'] * tp[c] ** 2
            p['edp_pen_pct'] = (p['simd0']['EDP'] - p['base']['EDP']) / p['base']['EDP'] * 100
        print("penalty %-4s delay %+.1f ps (%+.2f %%) | power crit %+.2f %%, rnd %+.2f %% | EDP crit %+.2f %%"
              % (variant, o['delay']['d'] * 1e12, o['delay']['pct'], o['crit']['pen_pct_mode0'],
                 o['rnd']['pen_pct_mode0'], o['crit']['edp_pen_pct']))
        out[variant] = o
    R['power'] = out


# ---- 0. sizing study of the gating cell's output inverter ------------------
def stage_sweep(R):
    out = {}
    for variant in VARIANTS:
        for k in (1, 2, 3, 4):
            block = 'SIMD8_CG%d' % k
            fn = "sweep_cg%d_%s" % (k, variant)
            m, _ = S.run(fn, crit_deck(block, variant, 0, fn,
                                       qlabel("Q2-sizing-k%d" % k, variant)))
            r = dict(s7_hl=m.get('s7_hl'), s7_lh=m.get('s7_lh'),
                     g_lh=m.get('g_lh'), g_hl=m.get('g_hl'))
            out.setdefault(variant, {})['k%d' % k] = r
            print("sweep %-4s k=%d  Cin0->S7 %.1f / %.1f ps  gate c4->c4g %.1f / %.1f ps" % (
                variant, k, r['s7_hl'] * 1e12, r['s7_lh'] * 1e12, r['g_lh'] * 1e12, r['g_hl'] * 1e12))
    R['sweep'] = out


STAGES = {'sweep': stage_sweep, 'cgate': stage_cgate, 'func': stage_func, 'crit': stage_crit,
          'search': stage_search, 'power': stage_power}

if __name__ == '__main__':
    R = load()
    for s in sys.argv[1:] or list(STAGES):
        STAGES[s](R)
        save(R)
