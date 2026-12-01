"""Apply a sequence of input vectors to a combinational block and return, for
every step, the settled output values and the settling delay of each output
(time from the 50 % point of the input edge to the last 50 % crossing)."""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import simlib as S

sys.path.insert(0, os.path.join(S.HERE, '..', '..', 'MAGIC', 'final'))
import designs  # noqa: E402


def ports(block):
    return designs.ALL[block]().ports


def _deck(block, variant, inputs, outputs, vecs, TV, loads, tag, tstep):
    n = len(vecs)
    tend = n * TV
    t = S.header("%s vector test (%s) %s" % (block, variant, tag),
                 [block] if variant == 'post' else [])
    for name in inputs:
        ev = [(k * TV - S.TR / 2 if k else 0, vecs[k][name]) for k in range(n)]
        t += S.pwl(name, ev, tend) + "\n"
    t += "Xdut %s vdd 0 %s\n" % (" ".join(ports(block)), S.dut(block, variant))
    for o in loads:
        t += "XLD_%s %s ld_%s vdd 0 INV\n" % (o, o, o)
    t += S.CONTROL_HEAD
    t += "tran %gp %.6gn\n" % (tstep * 1e12, tend * 1e9)
    t += "linearize %s\n" % " ".join("v(%s)" % o for o in outputs)
    t += "set wr_singlescale\nset wr_vecnames\n"
    t += "wrdata data/%s.txt %s\n" % (tag, " ".join("v(%s)" % o for o in outputs))
    t += ".endc\n.end\n"
    return t


def _read(tag, nout):
    t, cols = [], [[] for _ in range(nout)]
    with open(os.path.join(S.HERE, 'data', tag + '.txt')) as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) < nout + 1:
                continue
            t.append(float(p[0]))
            for i in range(nout):
                cols[i].append(float(p[i + 1]))
    return t, cols


def run_vectors(block, variant, inputs, outputs, vecs, TV=1.5e-9, loads=(),
                tag=None, chunk=400, tstep=5e-12, keep=False, workers=8):
    """vecs: list of {input: 0/1}.  Returns list (per step k >= 1) of
    dict(values={out: 0/1 or None}, delay={out: seconds or None})."""
    tag = tag or "%s_%s_vec" % (block.lower(), variant)
    jobs = []
    k = 0
    while k < len(vecs) - 1 or not jobs:
        part = vecs[k:k + chunk + 1]      # overlap one vector
        jobs.append((k, part))
        k += chunk
        if len(vecs) == 1:
            break

    def work(job):
        k0, part = job
        jt = "%s_%04d" % (tag, k0)
        S.run(jt, _deck(block, variant, inputs, outputs, part, TV, loads, jt, tstep))
        t, cols = _read(jt, len(outputs))
        res = []
        for j in range(1, len(part)):
            t0 = j * TV
            vals, dly = {}, {}
            for i, o in enumerate(outputs):
                v = S.sample(t, cols[i], t0 + TV - 30e-12)
                vals[o] = 1 if v > 0.9 * S.VDD else 0 if v < 0.1 * S.VDD else None
                # last crossing inside this step
                import bisect
                a = bisect.bisect_left(t, t0 - 1e-12)
                b = bisect.bisect_left(t, t0 + TV - 1e-12)
                cr = S.crossings(t[a:b + 1], cols[i][a:b + 1])
                dly[o] = (cr[-1][0] - t0, cr[-1][1]) if cr else None
            res.append(dict(values=vals, delay=dly))
        if not keep:
            os.remove(os.path.join(S.HERE, 'data', jt + '.txt'))
        return k0, res

    out = {}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for k0, res in ex.map(work, jobs):
            out[k0] = res
    flat = []
    for k0 in sorted(out):
        flat += out[k0]
    return flat


def bits(value, names):
    """int -> {name: bit}, names[0] is the LSB."""
    return {n: (value >> i) & 1 for i, n in enumerate(names)}
