#!/usr/bin/env python3
"""Draw the Icarus Verilog waveforms from tb_simd8.vcd (logic-level, no
circuit delays): directed table (Test 2), mode switching + critical vector
(Tests 3-4) and the registered circuit (Test 5).  Run after vvp -n tb_simd8.vvp."""
import os
import re
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cla4'))
from plot_waves import read_vcd, at, TITLE  # noqa: E402

NOTE = '(Icarus Verilog, logic-level: no gate or wire delays)'


def draw(vals, sigs, t0, t1, title, out, marks=()):
    fig, ax = plt.subplots(figsize=(12, 0.55 * len(sigs) + 1.3))
    for k, (name, label, width) in enumerate(sigs):
        y = len(sigs) - 1 - k
        tr = vals[name]
        pts = sorted({t0, t1} | {t for t, _ in tr if t0 < t < t1})
        if width == 1:
            xs, ys = [], []
            for a, b in zip(pts, pts[1:]):
                lvl = y + (0.75 if at(tr, a) == '1' else 0.15)
                xs += [a / 1000, b / 1000]
                ys += [lvl, lvl]
            ax.plot(xs, ys, color='#1f5fa8', lw=1.3)
        else:
            for a, b in zip(pts, pts[1:]):
                v = at(tr, a)
                ax.fill([a / 1000 + .05, b / 1000 - .05, b / 1000 - .05, a / 1000 + .05],
                        [y + .15, y + .15, y + .75, y + .75], color='#e6eef8', ec='#1f5fa8', lw=0.9)
                if v is not None and re.fullmatch('[01]+', v) and (b - a) >= 0.012 * (t1 - t0):
                    ax.text((a + b) / 2000, y + .45, '%02X' % int(v, 2), ha='center',
                            va='center', fontsize=7.5)
        ax.text(t0 / 1000 - 0.008 * (t1 - t0) / 1000, y + .45, label, ha='right', va='center', fontsize=9)
    for t, txt in marks:
        ax.axvline(t / 1000, color='#c0392b', ls=':', lw=0.8)
        ax.text(t / 1000, len(sigs) - 0.05, txt, fontsize=7, color='#c0392b', ha='left', va='bottom')
    ax.set_xlim(t0 / 1000, t1 / 1000)
    ax.set_ylim(-0.2, len(sigs) + 0.3)
    ax.set_yticks([])
    ax.set_xlabel('time (ns)   ' + NOTE, fontsize=8)
    ax.set_title(title, fontsize=9)
    ax.grid(axis='x', alpha=0.3)
    for s in ('left', 'right', 'top'):
        ax.spines[s].set_visible(False)
    fig.savefig(os.path.join(HERE, out), dpi=200, bbox_inches='tight')
    plt.close(fig)


def main():
    vals = read_vcd(os.path.join(HERE, 'tb_simd8.vcd'))
    ph = {int(v, 2) if v[0] in '01' and len(v) > 1 else int(v): t
          for t, v in vals['tb_simd8.phase'] if t > 0}
    comb = [('tb_simd8.mode', 'simd_mode', 1), ('tb_simd8.c0', 'c0', 1), ('tb_simd8.a', 'A[7:0]', 8),
            ('tb_simd8.b', 'B[7:0]', 8), ('tb_simd8.c4', 'c4', 1), ('tb_simd8.c8', 'c8', 1),
            ('tb_simd8.s', 'S[7:0]', 8)]
    t2, t3, t4, t5, t6 = ph[2], ph[3], ph[4], ph[5], ph[6]
    draw(vals, comb, t2, t3, '%s-Q1-PIII-simd8-directed-both-modes' % TITLE,
         'waves_directed.png', marks=[(t2, 'mode 0'), (t2 + (t3 - t2) // 2, 'mode 1')])
    draw(vals, comb, t3, t5, '%s-Q1-PIII-simd8-mode-switch-and-critical' % TITLE,
         'waves_mode_crit.png', marks=[(t3, 'T3: A=FF B=01, mode 0/1/0'),
                                       (t4, 'T4: A=FF B=00, c0 toggles, mode 0'),
                                       (t4 + (t5 - t4) // 2, 'T4: mode 1')])
    reg = [('tb_simd8.clk', 'clk', 1), ('tb_simd8.rm', 'simd_mode', 1), ('tb_simd8.rc', 'c0', 1),
           ('tb_simd8.ra', 'A[7:0]', 8), ('tb_simd8.rb', 'B[7:0]', 8),
           ('tb_simd8.rc4', 'c4', 1), ('tb_simd8.rc8', 'c8', 1), ('tb_simd8.rs', 'S[7:0]', 8)]
    draw(vals, reg, t5, t6, '%s-Q1-PIII-simd8-registered-100MHz' % TITLE,
         'waves_registered.png')
    print('wrote waves_directed.png, waves_mode_crit.png, waves_registered.png')


if __name__ == '__main__':
    sys.exit(main())
