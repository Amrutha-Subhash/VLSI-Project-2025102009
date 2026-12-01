#!/usr/bin/env python3
"""Draw the layouts and the floorplan from the generator's own geometry
(the same rectangles that are painted into the .mag files)."""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import cells
import designs
from layout import Routed

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'images')

# layer -> (face colour, alpha, hatch, z-order)
STYLE = {
    'nwell': ('#d9d9d9', 0.55, None, 1),
    'pwell': ('#fff7d6', 0.35, None, 1),
    'nselect': (None, 0, None, 0),
    'pselect': (None, 0, None, 0),
    'ndiffusion': ('#2e9e3f', 0.85, None, 2),
    'pdiffusion': ('#c98a2b', 0.85, None, 2),
    'ndc': ('#2e9e3f', 0.85, 'xx', 4),
    'pdc': ('#c98a2b', 0.85, 'xx', 4),
    'psc': ('#c98a2b', 0.85, 'xx', 4),
    'nsc': ('#2e9e3f', 0.85, 'xx', 4),
    'poly': ('#d62728', 0.85, None, 3),
    'pc': ('#d62728', 0.85, 'xx', 4),
    'metal1': ('#3b6fd6', 0.55, None, 5),
    'm2c': ('#7b3fb8', 0.75, 'xx', 7),
    'metal2': ('#b05ad6', 0.60, None, 6),
    'm3c': ('#00a0a0', 0.80, 'xx', 9),
    'metal3': ('#19c2c2', 0.55, None, 8),
    'm4c': ('#e8a400', 0.85, 'xx', 11),
    'metal4': ('#f2c230', 0.60, None, 10),
}
LEGEND = [('nwell', 'n-well'), ('ndiffusion', 'n-diffusion'), ('pdiffusion', 'p-diffusion'),
          ('poly', 'polysilicon'), ('metal1', 'metal1'), ('metal2', 'metal2'),
          ('metal3', 'metal3'), ('metal4', 'metal4'), ('pc', 'contact / via (hatched)')]


def draw_rects(ax, rects, dx=0, dy=0, lw=0.0):
    for layer, x1, y1, x2, y2 in rects:
        fc, al, hatch, z = STYLE.get(layer, ('#888888', 0.5, None, 5))
        if fc is None:
            continue
        ax.add_patch(Rectangle((x1 + dx, y1 + dy), x2 - x1, y2 - y1, facecolor=fc,
                               alpha=al, hatch=hatch, edgecolor='k' if hatch else fc,
                               linewidth=0.2 if hatch else lw, zorder=z))


def legend(fig, ncol=9, fs=7):
    hs = [Rectangle((0, 0), 1, 1, facecolor=STYLE[k][0], alpha=max(STYLE[k][1], 0.6),
                    hatch=STYLE[k][2]) for k, _ in LEGEND]
    fig.legend(hs, [n for _, n in LEGEND], loc='lower center', bbox_to_anchor=(0.5, -0.02),
               ncol=ncol, fontsize=fs, frameon=False, columnspacing=1.0, handlelength=1.4)


def finish(fig, ax, x1, x2, y1, y2, title, fname, leg=True):
    ax.set_xlim(x1, x2)
    ax.set_ylim(y1, y2)
    ax.set_aspect('equal')
    ax.set_xlabel('x (lambda, 1 lambda = 0.09 um)', fontsize=8)
    ax.set_ylabel('y (lambda)', fontsize=8)
    ax.tick_params(labelsize=7)
    ax.set_title(title, fontsize=9)
    if leg:
        fig.tight_layout(rect=(0, 0.07, 1, 1))
        legend(fig, ncol=5 if fig.get_figwidth() < 9 else 9)
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, fname), dpi=220, bbox_inches='tight')
    plt.close(fig)


def render_leaf(name):
    c = cells.LEAF[name]()
    fig, ax = plt.subplots(figsize=(1.6 + c.width / 9.0, 7.2))
    draw_rects(ax, c.rects)
    for text, layer, x, y in c.labels:
        ax.text(x + 0.5, y + 0.5, text.rstrip('!'), fontsize=7, ha='center', va='center',
                zorder=20, bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.8))
    finish(fig, ax, -6, c.width + 6, -4, cells.CELL_H + 4,
           "%s  (%d x %d lambda)" % (name, c.width, cells.CELL_H), 'cell_%s.png' % name,
           leg=False)


def render_design(name, labels=True, figw=None):
    d = designs.ALL[name]()
    R = Routed(d)
    R.tcl()
    leaf = R.leaf
    w, h = R.width, R.height
    figw = figw or min(16, max(6.5, w / 60.0))
    fig, ax = plt.subplots(figsize=(figw, max(3.6, figw * (h + 40) / (w + 60) + 1.0)))
    for cell, inst, x, r in R.inst_pos:
        draw_rects(ax, leaf[cell].rects, x, R.row_y[r])
    draw_rects(ax, R.paint)
    if labels:
        ports = set(d.ports)
        for text, layer, x, y in R.labs:
            if text in ports:
                ax.text(x, y, text, fontsize=6, ha='center', va='center', zorder=30,
                        bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='k', lw=0.3, alpha=0.9))
    finish(fig, ax, -24, w + 24, -8, h + 4,
           "%s layout: %d x %d lambda = %.1f x %.1f um, %d transistors"
           % (name, w, h, w * 0.09, h * 0.09, R.stats()['transistors']),
           'layout_%s.png' % name)
    return R


GROUPS = [  # (instance-name prefix, label, colour)
    ('fc_', 'DFF cin', '#9ecae1'), ('fa', 'DFF a', '#9ecae1'), ('fb', 'DFF b', '#9ecae1'),
    ('fs', 'DFF s', '#fdae6b'), ('fco', 'DFF cout', '#fdae6b'),
    ('pg', 'P/G', '#a1d99b'), ('k_', 'Carry look-ahead (Sklansky)', '#bcbddc'),
    ('sx', 'Sum XOR', '#fdd0a2'), ('ld', 'Load INV', '#d9d9d9'),
]


def group_of(inst):
    for pre, lab, colr in GROUPS:
        if inst.startswith(pre):
            if pre in ('fa', 'fb', 'fs', 'pg', 'sx'):
                return lab + inst[len(pre)], colr
            return lab, colr
    return inst, '#ffffff'


def floorplan(name='CLA4_TOP'):
    d = designs.ALL[name]()
    R = Routed(d)
    R.tcl()
    w, h = R.width, R.height
    fig, ax = plt.subplots(figsize=(13, 13 * (h + 150) / (w + 260)))
    blocks = []
    for cell, inst, x, r in R.inst_pos:
        lab, colr = group_of(inst)
        cw = R.leaf[cell].width
        if lab.startswith('Load') and blocks and blocks[-1][0].startswith('Load') and blocks[-1][1] == r:
            blocks[-1][3] = x + cw
        elif blocks and blocks[-1][0] == lab and blocks[-1][1] == r:
            blocks[-1][3] = x + cw
        else:
            blocks.append([lab, r, x, x + cw, colr])
    for lab, r, x1, x2, colr in blocks:
        y = R.row_y[r]
        ax.add_patch(Rectangle((x1, y), x2 - x1, cells.CELL_H, facecolor=colr, edgecolor='k', lw=0.8))
        txt = lab if x2 - x1 > 150 else lab.replace('Load INV', 'Ld')
        ax.text((x1 + x2) / 2, y + 56, txt, ha='center', va='center', fontsize=7.5)
        ax.text((x1 + x2) / 2, y + 36, "%d" % (x2 - x1), ha='center', va='center', fontsize=6,
                color='#444444')
    for r, y in enumerate(R.row_y):
        ax.add_patch(Rectangle((-16, y + 90), w + 16, 8, facecolor='#d62728', alpha=0.35, lw=0))
        ax.add_patch(Rectangle((0, y), w + 16, 8, facecolor='#333333', alpha=0.35, lw=0))
        top = R.row_y[r + 1] if r + 1 < len(R.row_y) else h
        if top - (y + 100) > 30:
            ax.add_patch(Rectangle((0, y + 100), w, top - y - 100, facecolor='#19c2c2',
                                   alpha=0.15, lw=0))
            ax.text(w / 2, (y + 100 + top) / 2 + 3, 'routing channel (metal3 tracks, 9 lambda pitch)',
                    ha='center', va='center', fontsize=6, color='#066')
        ax.text(-40, y + 50, 'row %d' % r, ha='right', va='center', fontsize=8)
    ax.add_patch(Rectangle((-16, R.row_y[0] + 90), 8, R.row_y[-1] + 8 - R.row_y[0], facecolor='#d62728', alpha=0.35, lw=0))
    ax.add_patch(Rectangle((w + 8, R.row_y[0]), 8, R.row_y[-1] + 8 - R.row_y[0], facecolor='#333333', alpha=0.35, lw=0))
    ax.text(-12, h + 6, 'VDD', ha='center', fontsize=7, color='#a00')
    ax.text(w + 12, -22, 'GND', ha='center', fontsize=7, color='#222')

    def dim(x1, y1, x2, y2, text, off=(0, 0), rot=0):
        ax.annotate('', xy=(x1, y1), xytext=(x2, y2),
                    arrowprops=dict(arrowstyle='<->', lw=0.8, color='#003'))
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], text, fontsize=7,
                ha='center', va='center', rotation=rot, color='#003')

    dim(0, -30, w, -30, 'W = %d lambda = %.1f um' % (w, w * 0.09), (0, -14))
    dim(w + 60, 0, w + 60, h, 'H = %d lambda = %.1f um' % (h, h * 0.09), (16, 0), 90)
    dim(-90, R.row_y[0], -90, R.row_y[1], 'vertical pitch\n(row) %d' % (R.row_y[1] - R.row_y[0]), (-34, 0), 90)
    dim(234, R.row_y[0] - 12, 468, R.row_y[0] - 12, 'horizontal pitch (DFF bit slice) = 234 lambda', (60, -9))
    ax.text(w / 2, h + 22, 'Cell height 100 lambda; pin/column pitch 9 lambda; metal3 track pitch 9 lambda; '
            'red = VDD rail, grey = GND rail', ha='center', fontsize=7)
    ax.set_xlim(-170, w + 110)
    ax.set_ylim(-70, h + 40)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('Floor plan of the complete circuit (%s), dimensions in lambda' % name, fontsize=10)
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, 'floorplan_%s.png' % name), dpi=200, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    for n in cells.LEAF:
        render_leaf(n)
    for n in designs.ALL:
        render_design(n)
    floorplan()
    print("images written to", OUT)
