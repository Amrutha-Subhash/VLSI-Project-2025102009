#!/usr/bin/env python3
"""Part II figures: layouts of the Part II designs (generator geometry) and
floor plans of SIMD8_CORE / BASE8_CORE with CLA0, CLA1 and the carry gate."""
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import cells
import designs
import render
from layout import Routed

OUT = render.OUT


def group2(inst):
    if inst.startswith('cg_'):
        return 'Carry gate', '#fb6a4a'
    u, rest = inst[:2], inst[3:]
    lab, colr = render.group_of(rest)
    return ('CLA%s ' % u[1]) + lab, colr


def floorplan2(name):
    d = designs.ALL[name]()
    R = Routed(d)
    R.tcl()
    w, h = R.width, R.height
    fig, ax = plt.subplots(figsize=(13, 13 * (h + 150) / (w + 260)))
    blocks = []
    for cell, inst, x, r in R.inst_pos:
        lab, colr = group2(inst)
        cw = R.leaf[cell].width
        key = lab.split(' Load')[0] + (' Load' if 'Load' in lab else '')
        if blocks and blocks[-1][0] == key and blocks[-1][1] == r:
            blocks[-1][3] = x + cw
        else:
            blocks.append([key, r, x, x + cw, colr])
    for lab, r, x1, x2, colr in blocks:
        y = R.row_y[r]
        ax.add_patch(Rectangle((x1, y), x2 - x1, cells.CELL_H, facecolor=colr, edgecolor='k', lw=0.8))
        txt = lab
        if x2 - x1 < 150:
            txt = lab.replace('CLA0 ', '').replace('CLA1 ', '').replace('Load INV', 'Ld')
        if x2 - x1 < 70:
            txt = txt.replace('Carry gate', 'CG').replace('Sum XOR', 'XOR')
        ax.text((x1 + x2) / 2, y + 56, txt, ha='center', va='center',
                fontsize=7 if x2 - x1 > 70 else 5.5, rotation=0 if x2 - x1 > 45 else 90)
        ax.text((x1 + x2) / 2, y + 30, "%d" % (x2 - x1), ha='center', va='center', fontsize=6,
                color='#444444')
    for r, y in enumerate(R.row_y):
        ax.add_patch(Rectangle((-16, y + 90), w + 16, 8, facecolor='#d62728', alpha=0.35, lw=0))
        ax.add_patch(Rectangle((0, y), w + 16, 8, facecolor='#333333', alpha=0.35, lw=0))
        top = R.row_y[r + 1] if r + 1 < len(R.row_y) else h
        if top - (y + 100) > 20:
            ax.add_patch(Rectangle((0, y + 100), w, top - y - 100, facecolor='#19c2c2', alpha=0.15, lw=0))
        side = 'CLA0' if r < 2 else 'CLA1'
        ax.text(-40, y + 50, 'row %d\n(%s)' % (r, side), ha='right', va='center', fontsize=8)

    def dim(x1, y1, x2, y2, text, off=(0, 0), rot=0):
        ax.annotate('', xy=(x1, y1), xytext=(x2, y2), arrowprops=dict(arrowstyle='<->', lw=0.8, color='#003'))
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], text, fontsize=7,
                ha='center', va='center', rotation=rot, color='#003')
    dim(0, -30, w, -30, 'W = %d lambda = %.1f um' % (w, w * 0.09), (0, -14))
    dim(w + 60, 0, w + 60, h, 'H = %d lambda = %.1f um' % (h, h * 0.09), (16, 0), 90)
    ax.set_xlim(-190, w + 110)
    ax.set_ylim(-70, h + 40)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('Floor plan of %s (dimensions in lambda); rows 0-1 = CLA0 (bits 3..0), '
                 'rows 2-3 = CLA1 (bits 7..4, mirrored)' % name, fontsize=9)
    fig.savefig(os.path.join(OUT, 'floorplan_%s.png' % name), dpi=200, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    for n in ('BLK_CGATE', 'SIMD8_CORE', 'BASE8_CORE'):
        render.render_design(n)
    for n in ('SIMD8_CORE', 'BASE8_CORE'):
        floorplan2(n)
    print("written to", OUT)
