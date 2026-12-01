#!/usr/bin/env python3
"""Additional Q9-Q11 evidence, following the assignment's own definitions:

  * t_pd,max = slowest output for A=1111, B=0000, C0 toggling (extracted core);
  * f_max    = 1 / (t_pd,max + t_setup + t_hold);
  * P_avg at that f_max on the extracted complete circuit, and PDP.

Also draws the annotated critical-path figure.  Run after sim_core.py and
sim_top.py; results are added to results/top.json and results/core.json.
"""
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import simlib as S
import sim_core
import sim_top
import vecsim as V

RES = os.path.join(S.HERE, 'results')
HINT0, HINT1 = 0x00F, 0x10F
CRIT = [HINT0, HINT1] * 7 + [HINT0, HINT0]


def annotated(variant, h):
    """Critical-path waveforms with the measured delays marked."""
    fn = "core_%s_c0path" % variant
    t, cols = V._read(fn, 6)
    names = ['C0', 'C4', 'S0', 'S1', 'S2', 'S3']
    colours = ['#000000', '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    q = "Q6-core" if variant == 'sch' else "Q9-post"
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, (lo, hi, edge, keys) in zip(axs, (
            (1.92e-9, 2.50e-9, 'C0 rising (0 to 1)',
             {'C4': 'c4_lh', 'S0': 's0_hl', 'S1': 's1_hl', 'S2': 's2_hl', 'S3': 's3_hl'}),
            (3.92e-9, 4.50e-9, 'C0 falling (1 to 0)',
             {'C4': 'c4_hl', 'S0': 's0_lh', 'S1': 's1_lh', 'S2': 's2_lh', 'S3': 's3_lh'}))):
        t0 = 2e-9 if lo < 3e-9 else 4e-9
        for i, n in enumerate(names):
            ax.plot([x * 1e9 for x in t], cols[i], color=colours[i], lw=1.4, label=n)
        ax.axhline(0.9, color='#666', ls='--', lw=0.8)
        ax.text(hi * 1e9 - 0.1, 0.93, '50% VDD = 0.9 V', fontsize=7, color='#444')
        ax.axvline(t0 * 1e9, color='k', ls=':', lw=0.8)
        ys = {'C4': 1.55, 'S0': 1.35, 'S1': 0.55, 'S2': 0.35, 'S3': 0.15}
        for n, k in keys.items():
            d = h[k]
            c = colours[names.index(n)]
            ax.annotate('', xy=((t0 + d) * 1e9, ys[n]), xytext=(t0 * 1e9, ys[n]),
                        arrowprops=dict(arrowstyle='<->', color=c, lw=1.0))
            kind = 'tpLH' if k.endswith('lh') else 'tpHL'
            ax.text((t0 + d) * 1e9 + 0.006, ys[n], '%s %s = %.1f ps' % (n, kind, d * 1e12),
                    fontsize=7.5, color=c, va='center')
            ax.plot([(t0 + d) * 1e9], [0.9], 'o', color=c, ms=4)
        ax.set_xlim(lo * 1e9, hi * 1e9)
        ax.set_ylim(-0.25, 2.05)
        ax.set_xlabel('time (ns)', fontsize=8)
        ax.set_title(edge, fontsize=9)
        ax.grid(alpha=0.25)
        ax.tick_params(labelsize=7)
    axs[0].set_ylabel('V', fontsize=8)
    fig.suptitle('%s-%s-critical-C0-annotated   (A=1111, B=0000; delays between 50%% points)'
                 % (S.title_prefix(), q), fontsize=9)
    h_, l_ = axs[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc='lower center', ncol=6, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(S.HERE, 'plots', fn + '_annotated.png'), dpi=180)
    plt.close(fig)


def main():
    core = json.load(open(os.path.join(RES, 'core.json')))
    top = json.load(open(os.path.join(RES, 'top.json')))
    for variant in ('sch', 'post'):
        h = sim_core.hinted(variant)
        core[variant]['hinted'] = h
        core[variant]['hinted_max'] = max(x for x in h.values() if x)
        core[variant]['hinted_slowest'] = max(h, key=lambda k: h[k] or 0)
        annotated(variant, h)
        r = top[variant]
        r['tpd_hint'] = core[variant]['hinted_max']
        T = r['tpd_hint'] + r['tsetup'] + r['thold']
        r['t_formula_hint'], r['fmax_formula_hint'] = T, 1 / T
        q = "Q6-fmax" if variant == 'sch' else "Q10-post"
        fn = "top_%s_formula_fmax" % variant
        t1, t2 = T + 2 * T, T + 12 * T
        p = sim_top.run(variant, CRIT, T, fn, power=(t1, t2), plots=[
            (fn, q + "-at-formula-fmax",
             ["v(clk)+12.5", "v(cin)+10", "v(cout)+7.5", "v(s3)+5", "v(s1)+2.5", "v(s0)"])])
        r['errors_at_formula_hint'] = p['errors']
        r['q_formula_hint'] = p['meas']['qvdd']
        r['p_formula_hint'] = -S.VDD * p['meas']['qvdd'] / (t2 - t1)
        r['pdp_formula_hint'] = r['p_formula_hint'] * r['tpd_hint']
        r['int_formula_hint'] = [t1, t2]
        # power at the verified operating frequency, with the interval recorded
        Top = r['t_op']
        t1, t2 = Top + 2 * Top, Top + 12 * Top
        p = sim_top.run(variant, CRIT, Top, "top_%s_power_op" % variant, power=(t1, t2))
        r['q_op'] = p['meas']['qvdd']
        r['p_crit'] = -S.VDD * p['meas']['qvdd'] / (t2 - t1)
        r['int_op'] = [t1, t2]
        r['pdp_op_hint'] = r['p_crit'] * r['tpd_hint']
        print("%-4s tpd,max(C0) %.1f ps (%s) | formula fmax %.0f MHz: %d output-bit errors, "
              "P %.3f mW, PDP %.3f pJ | at %.0f MHz: P %.3f mW, PDP %.3f pJ" % (
                  variant, r['tpd_hint'] * 1e12, core[variant]['hinted_slowest'],
                  r['fmax_formula_hint'] / 1e6, r['errors_at_formula_hint'],
                  r['p_formula_hint'] * 1e3, r['pdp_formula_hint'] * 1e12,
                  r['f_op'] / 1e6, r['p_crit'] * 1e3, r['pdp_op_hint'] * 1e12))
    json.dump(core, open(os.path.join(RES, 'core.json'), 'w'), indent=1)
    json.dump(top, open(os.path.join(RES, 'top.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
