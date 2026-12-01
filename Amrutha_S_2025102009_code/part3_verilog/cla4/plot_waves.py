#!/usr/bin/env python3
"""Draw the Icarus Verilog waveforms from tb_cla4.vcd (logic-level simulation,
no circuit delays) for the registered-circuit test (Test 3) and the C0
critical-vector test (Test 2).  Run after:  vvp -n tb_cla4.vvp
Output: waves_registered.png, waves_c0.png"""
import os
import re
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
TITLE = 'Amrutha-S-2025102009'


def read_vcd(path):
    ids, scope, vals, t = {}, [], {}, 0
    with open(path) as f:
        for line in f:
            w = line.split()
            if not w:
                continue
            if w[0] == '$scope':
                scope.append(w[2])
            elif w[0] == '$upscope':
                scope.pop()
            elif w[0] == '$var':
                ids.setdefault(w[3], []).append('.'.join(scope + [w[4]]))
            elif w[0].startswith('#'):
                t = int(w[0][1:])
            elif w[0][0] in '01xz' and len(w) == 1:
                for n in ids.get(w[0][1:], []):
                    vals.setdefault(n, []).append((t, w[0][0]))
            elif w[0][0] == 'b':
                for n in ids.get(w[1], []):
                    vals.setdefault(n, []).append((t, w[0][1:]))
    return vals


def at(trace, t):
    v = None
    for tt, x in trace:
        if tt > t:
            break
        v = x
    return v


def draw(vals, sigs, t0, t1, title, out, note):
    fig, ax = plt.subplots(figsize=(11, 0.55 * len(sigs) + 1.2))
    for k, (name, label, width) in enumerate(sigs):
        y = len(sigs) - 1 - k
        tr = [(t, v) for t, v in vals[name]]
        pts = sorted({t0, t1} | {t for t, _ in tr if t0 < t < t1})
        if width == 1:
            xs, ys = [], []
            for a, b in zip(pts, pts[1:]):
                v = at(tr, a)
                lvl = y + (0.75 if v == '1' else 0.15)
                xs += [a / 1000, b / 1000]
                ys += [lvl, lvl]
            ax.plot(xs, ys, color='#1f5fa8', lw=1.3)
        else:
            for a, b in zip(pts, pts[1:]):
                v = at(tr, a)
                ax.fill([a / 1000 + .08, b / 1000 - .08, b / 1000 - .08, a / 1000 + .08],
                        [y + .15, y + .15, y + .75, y + .75], color='#e6eef8', ec='#1f5fa8', lw=0.9)
                if v is not None and b - a > 1500:
                    txt = v.rjust(width, '0') if re.fullmatch('[01]+', v) else v
                    ax.text((a + b) / 2000, y + .45, txt, ha='center', va='center', fontsize=7.5)
        ax.text(t0 / 1000 - 0.6, y + .45, label, ha='right', va='center', fontsize=9)
    ax.set_xlim(t0 / 1000, t1 / 1000)
    ax.set_ylim(-0.2, len(sigs))
    ax.set_yticks([])
    ax.set_xlabel('time (ns)   ' + note, fontsize=8)
    ax.set_title(title, fontsize=9)
    ax.grid(axis='x', alpha=0.3)
    for s in ('left', 'right', 'top'):
        ax.spines[s].set_visible(False)
    fig.savefig(os.path.join(HERE, out), dpi=200, bbox_inches='tight')
    plt.close(fig)


def main():
    vals = read_vcd(os.path.join(HERE, 'tb_cla4.vcd'))
    note = '(Icarus Verilog, logic-level: no gate or wire delays)'
    reg = [('tb_cla4.clk', 'clk', 1), ('tb_cla4.rcin', 'cin', 1), ('tb_cla4.ra', 'a[3:0]', 4),
           ('tb_cla4.rb', 'b[3:0]', 4), ('tb_cla4.rcout', 'cout', 1), ('tb_cla4.rsum', 'sum[3:0]', 4)]
    t3 = min(t for t, _ in vals['tb_cla4.clk'] if t > 0)          # first clock activity = Test 3 start
    draw(vals, reg, t3 - 2000, t3 + 17 * 4000, '%s-Q1-PIII-cla4-registered' % TITLE,
         'waves_registered.png', note)
    c0 = [('tb_cla4.c0', 'c0', 1), ('tb_cla4.a', 'A', 4), ('tb_cla4.b', 'B', 4),
          ('tb_cla4.c4', 'c4', 1), ('tb_cla4.s', 'S', 4)]
    draw(vals, c0, t3 - 15000, t3 - 2000, '%s-Q1-PIII-cla4-critical-C0' % TITLE, 'waves_c0.png', note)
    print('wrote waves_registered.png, waves_c0.png')


if __name__ == '__main__':
    sys.exit(main())
