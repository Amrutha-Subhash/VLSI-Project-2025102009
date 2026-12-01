#!/usr/bin/env python3
"""Independent recomputation of every derived quantity in the Part I report
from the raw NGSPICE measurements.  Reads NGSPICE/final_flat/results/*.json and
the .meas lines in NGSPICE/final_flat/logs/*.log; prints PASS/FAIL per check.
Usage: python3 -I evidence/audit/audit_numbers.py"""
import json, os, re, sys
P1 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NG = os.path.join(P1, 'NGSPICE', 'final_flat')
J = lambda n: json.load(open(os.path.join(NG, 'results', n)))
dff, blk, core, top, leak = J('dff.json'), J('blocks.json'), J('core.json'), J('top.json'), J('leak.json')
VDD = 1.8
fails = 0
def chk(label, got, want, rel=2e-3):
    global fails
    ok = abs(got - want) <= rel * max(abs(want), 1e-30)
    fails += not ok
    print("%-4s %-62s report=%-12.6g recomputed=%-12.6g" % ('PASS' if ok else 'FAIL', label, got, want))
def meas(log, name):
    m = re.search(r'^%s\s+=\s+(\S+)' % re.escape(name), open(os.path.join(NG, 'logs', log)).read(), re.M)
    return float(m.group(1)) if m else None

print("== Q4 flip-flop: values used = worse of rising/falling ==")
for v in ('sch', 'post'):
    d = dff[v]
    chk(v + ' tcq = max(tcq_rise, tcq_fall)', d['tcq'], max(d['tcq_rise'], d['tcq_fall']))
    chk(v + ' tsetup = max(tsu10_rise, tsu10_fall)', d['tsetup'], max(d['tsu10_rise'], d['tsu10_fall']))
    chk(v + ' thold = max(th10_rise, th10_fall)', d['thold'], max(d['th10_rise'], d['th10_fall']))
    chk(v + ' tcq_rise vs NGSPICE log', d['tcq_rise'], meas('dff_%s_tcq_rise.log' % v, 'tr0'))
    chk(v + ' tcq_fall vs NGSPICE log', d['tcq_fall'], meas('dff_%s_tcq_fall.log' % v, 'tf0'))
    chk(v + ' top.json uses the same tcq/tsetup/thold', top[v]['tcq'] + top[v]['tsetup'] + top[v]['thold'],
        d['tcq'] + d['tsetup'] + d['thold'], 1e-9)

print("== Q9 critical path: each delay vs its .meas line; tpd,max = max ==")
for v in ('sch', 'post'):
    h = core[v]['hinted']
    for k, x in h.items():
        chk('%s %s vs core_%s_c0path.log' % (v, k, v), x, meas('core_%s_c0path.log' % v, k))
    chk(v + ' tpd,max = max over both C0 edges', core[v]['hinted_max'], max(h.values()))
    chk(v + ' tpd used in Q10/Q11 = Q9 value', top[v]['tpd_hint'], core[v]['hinted_max'], 1e-9)
    rising = max(h[k] for k in ('s0_hl', 's1_hl', 's2_hl', 's3_hl', 'c4_lh'))
    print("     %s: slowest on C0 RISING edge only = %.1f ps (%s); on FALLING edge = %.1f ps"
          % (v, rising * 1e12, max(('s0_hl', 's1_hl', 's2_hl', 's3_hl', 'c4_lh'), key=h.get),
             max(h[k] for k in ('s0_lh', 's1_lh', 's2_lh', 's3_lh', 'c4_hl')) * 1e12))

print("== Q10 formula fmax = 1/(tpd,max + tsetup + thold) ==")
for v in ('sch', 'post'):
    T = top[v]
    chk(v + ' t_formula_hint = tpd+tsu+th', T['t_formula_hint'], T['tpd_hint'] + T['tsetup'] + T['thold'])
    chk(v + ' fmax_formula_hint = 1/T', T['fmax_formula_hint'], 1 / (T['tpd_hint'] + T['tsetup'] + T['thold']))
    chk(v + ' fmax_sim = 1/tmin_sim', T['fmax_sim'], 1 / T['tmin_sim'])
    chk(v + ' t_op = 1.05 * tmin_sim (5 % period margin)', T['t_op'], 1.05 * T['tmin_sim'])
    chk(v + ' t_op = 1/f_op', T['t_op'], 1 / T['f_op'])

print("== Q11 power: Pavg = -VDD * integral(i(VDD))/(T2-T1); PDP = Pavg * tpd,max ==")
for v in ('sch', 'post'):
    T = top[v]
    i1, i2 = T['int_formula_hint']
    chk(v + ' T2-T1 = 10 clock periods (formula f)', i2 - i1, 10 * T['t_formula_hint'])
    chk(v + ' q_formula_hint vs NGSPICE qvdd', T['q_formula_hint'], meas('top_%s_formula_fmax.log' % v, 'qvdd'))
    chk(v + ' P at formula fmax', T['p_formula_hint'], -VDD * T['q_formula_hint'] / (i2 - i1))
    chk(v + ' PDP at formula fmax', T['pdp_formula_hint'], T['p_formula_hint'] * T['tpd_hint'])
    o1, o2 = T['int_op']
    chk(v + ' T2-T1 = 10 clock periods (f_op)', o2 - o1, 10 * T['t_op'])
    chk(v + ' q_op vs NGSPICE qvdd', T['q_op'], meas('top_%s_power_op.log' % v, 'qvdd'))
    chk(v + ' P at f_op (outputs toggling)', T['p_crit'], -VDD * T['q_op'] / (o2 - o1))
    chk(v + ' PDP at f_op', T['pdp_op_hint'], T['p_crit'] * T['tpd_hint'])

print("== Pass/fail functional counts ==")
for v in ('sch', 'post'):
    T = top[v]
    print("     %s: func errors %d / %d vectors; errors at formula fmax %d; at f_op %d; random at f_op %d; core truth errors %s"
          % (v, T['func_errors'], len(T['func_table']), T['errors_at_formula_hint'], T['errors_at_fop'],
             T['errors_rnd_fop'], core[v].get('truth_errors')))
    for k, b in blk.items():
        if b[v]['errors']:
            print("FAIL %s %s has %d truth-table errors" % (v, k, b[v]['errors'])); fails += 1
print("\n%d FAILED checks" % fails)
sys.exit(1 if fails else 0)
