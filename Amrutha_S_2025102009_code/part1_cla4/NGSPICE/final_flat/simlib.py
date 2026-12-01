"""Helpers shared by the simulation scripts: deck writing, ngspice runs,
measurement parsing, PWL stimulus and plot conversion.

All decks are written to tb/ and are runnable by hand from NGSPICE/final:
    ngspice -b tb/<deck>.spice
"""
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
VDD = 1.8
TR = 50e-12          # input rise/fall time used everywhere


def title_prefix():
    """Name-Roll prefix for `set curplottitle` (edit title.txt)."""
    p = os.path.join(HERE, 'title.txt')
    return open(p).read().strip() if os.path.exists(p) else 'NAME-ROLLNO'


HEADER = """* {title}
.include "../TSMC_180nm.txt"
.include "cells.lib"
{post}
.temp 27
.option method=gear
VDD vdd 0 DC 1.8
"""


def dut(name, variant):
    return name + ('_EXT' if variant == 'post' else '')


def header(title, post_blocks=()):
    post = "\n".join('.include "post/%s_post.spice"' % b for b in post_blocks)
    return HEADER.format(title=title, post=post)


def pwl(node, events, t_end, v0=None):
    """PWL voltage source from [(time, level 0/1), ...] with TR edges."""
    events = sorted(events)
    lvl = events[0][1] if v0 is None else v0
    pts = ["0 %g" % (lvl * VDD)]
    for t, v in events:
        if t <= 0:
            lvl = v
            pts = ["0 %g" % (lvl * VDD)]
            continue
        if v == lvl:
            continue
        pts.append("%.6gn %g" % (t * 1e9, lvl * VDD))
        pts.append("%.6gn %g" % ((t + TR) * 1e9, v * VDD))
        lvl = v
    pts.append("%.6gn %g" % (t_end * 1e9 + 1, lvl * VDD))
    lines, cur = [], "V%s %s 0 PWL(" % (node, node)
    for p in pts:
        if len(cur) + len(p) > 110:
            lines.append(cur)
            cur = "+ "
        cur += p + " "
    lines.append(cur + ")")
    return "\n".join(lines)


def plot_cmds(fname, question, exprs, xlim=None):
    """hardcopy with the required curplottitle; returns control lines."""
    t = "%s-%s" % (title_prefix(), question)
    x = (" xlimit %s %s" % xlim) if xlim else ""
    return ['set curplottitle="%s"' % t,
            "hardcopy plots/%s.ps %s%s" % (fname.lower(), " ".join(exprs), x)]


CONTROL_HEAD = """.control
set noaskquit
set hcopydevtype=postscript
set hcopypscolor=1
set color0=white
set color1=black
"""


def run(deck_name, text, timeout=3600):
    """Write tb/<deck>.spice, run it, return {meas: value} and the log."""
    os.makedirs(os.path.join(HERE, 'tb'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'plots'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'logs'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
    path = os.path.join(HERE, 'tb', deck_name + '.spice')
    with open(path, 'w') as f:
        f.write(text)
    p = subprocess.run(['ngspice', '-b', 'tb/%s.spice' % deck_name], cwd=HERE,
                       capture_output=True, text=True, timeout=timeout)
    log = p.stdout + p.stderr
    with open(os.path.join(HERE, 'logs', deck_name + '.log'), 'w') as f:
        f.write(log)
    meas = {}
    for m in re.finditer(r'^(\w+)\s+=\s+([-+0-9.eE]+)', log, re.M):
        meas[m.group(1).lower()] = float(m.group(2))
    if re.search(r'(?i)fatal|singular matrix|timestep too small|no such vector', log):
        print("   !! ngspice problem in", deck_name)
    return meas, log


def ps2png(fname, dpi=110):
    ps = os.path.join(HERE, 'plots', fname.lower() + '.ps')
    png = ps[:-3] + '.png'
    if os.path.exists(ps):
        subprocess.run(['gs', '-q', '-dNOPAUSE', '-dBATCH', '-sDEVICE=png16m',
                        '-r%d' % dpi, '-dTextAlphaBits=4', '-dGraphicsAlphaBits=4',
                        '-sOutputFile=' + png, ps], check=False)
        subprocess.run(['magick', png, '-trim', '-bordercolor', 'white',
                        '-border', '12', png], check=False)
    return png


def read_wrdata(fname, ncols):
    """ngspice wrdata -> (time list, [col lists])."""
    t, cols = [], [[] for _ in range(ncols)]
    with open(os.path.join(HERE, 'data', fname)) as f:
        for line in f:
            p = line.split()
            if len(p) < 2 * ncols:
                continue
            t.append(float(p[0]))
            for i in range(ncols):
                cols[i].append(float(p[2 * i + 1]))
    return t, cols


def sample(t, col, ts):
    """Linear-interpolated value of col at time ts."""
    import bisect
    i = bisect.bisect_left(t, ts)
    if i <= 0:
        return col[0]
    if i >= len(t):
        return col[-1]
    f = (ts - t[i - 1]) / (t[i] - t[i - 1]) if t[i] != t[i - 1] else 0
    return col[i - 1] + f * (col[i] - col[i - 1])


def crossings(t, col, level=VDD / 2):
    """[(time, +1 rising / -1 falling), ...]"""
    out = []
    for i in range(1, len(t)):
        a, b = col[i - 1] - level, col[i] - level
        if a == 0 and b == 0:
            continue
        if (a < 0) != (b < 0) and a != b:
            tc = t[i - 1] + (t[i] - t[i - 1]) * (-a) / (b - a)
            out.append((tc, 1 if b > a else -1))
    return out
