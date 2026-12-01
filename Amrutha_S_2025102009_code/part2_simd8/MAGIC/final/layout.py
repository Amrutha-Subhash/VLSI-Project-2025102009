"""Row placer and track router for the leaf cells in cells.py.

Routing scheme (all coordinates in lambda):
  * cells sit in rows; every pin is a metal1/metal2 via on its own 9-lambda
    column in the row's "via zone";
  * each net gets one horizontal metal3 trunk per row it touches, on a
    9-lambda track grid that runs over the cells and into the channel above;
  * each pin reaches its trunk with a vertical metal2 stub on its own column;
  * a net that touches several rows joins its trunks with one vertical metal4
    link on a column no other link uses.
Because every pin column is unique within a row and stubs never leave their
row band, no two metal2 shapes can collide; metal3 and metal4 are resolved by
track/column assignment.
"""
import statistics

import cells
from cells import PITCH, CELL_H, VIA_Y, col

ROW_MIN_PITCH = 108
# track 0 would stack metal3 vias on the pin vias, which this tech forbids
TRACK_PREF = [1, -1, 2, -2, 3, -3, 4, -4, 5, -5]
POWER_W = 8


class Design:
    def __init__(self, name):
        self.name = name
        self.rows = [[]]          # rows of (cell, inst, {pin: net})
        self.ports = []

    def add(self, cell, inst, **conn):
        assert set(conn) == set(cells.LEAF_SPICE[cell][0]), (cell, inst, conn)
        self.rows[-1].append((cell, inst, conn))

    def newrow(self):
        self.rows.append([])

    @property
    def insts(self):
        return [i for r in self.rows for i in r]

    # ---- schematic netlist ------------------------------------------
    def spice_subckt(self, ports):
        out = [".subckt %s %s VDD VSS" % (self.name, " ".join(ports))]
        for cell, inst, conn in self.insts:
            pins = cells.LEAF_SPICE[cell][0]
            out.append("X%s %s VDD VSS %s" % (
                inst, " ".join(conn[p] for p in pins), cell))
        out.append(".ends %s" % self.name)
        return "\n".join(out)

    def spice_flat(self):
        """Top-level instances (nets are global node names, gnd = 0)."""
        out = []
        for cell, inst, conn in self.insts:
            pins = cells.LEAF_SPICE[cell][0]
            out.append("X%s %s vdd 0 %s" % (
                inst, " ".join(conn[p] for p in pins), cell))
        return "\n".join(out)


def leaf_library():
    out = ["* Leaf cells: Ln = Lp = 0.18 um (2 lambda), lambda = 0.09 um"]
    for cell, (pins, devs) in cells.LEAF_SPICE.items():
        out.append(".subckt %s %s VDD VSS" % (cell, " ".join(pins)))
        out += devs
        out.append(".ends %s" % cell)
        out.append("")
    return "\n".join(out)


class Routed:
    """Placement + routing result for a Design."""

    def __init__(self, design):
        self.d = design
        self.leaf = {n: f() for n, f in cells.LEAF.items()}
        self.place()
        self.route()

    def place(self):
        self.inst_pos = []      # (cell, inst, x, row)
        self.row_w = []
        self.pins = {}          # net -> list of (row, xcol)
        for r, row in enumerate(self.d.rows):
            x = 0
            for cell, inst, conn in row:
                lc = self.leaf[cell]
                self.inst_pos.append((cell, inst, x, r))
                for pin, net in conn.items():
                    self.pins.setdefault(net, []).append((r, x + col(lc.pins[pin])))
                x += lc.width
            self.row_w.append(x)
        self.width = max(self.row_w)

    def route(self):
        nrows = len(self.d.rows)
        # 1. metal4 link column for multi-row nets
        self.link = {}
        used = set()
        for net in sorted(self.pins, key=lambda n: (-len(self.pins[n]), n)):
            rows = {r for r, _ in self.pins[net]}
            if len(rows) < 2:
                continue
            med = statistics.median(x for _, x in self.pins[net])
            k0 = round((med - cells.COL0) / PITCH)
            for dk in sorted(range(-400, 400), key=abs):
                x = cells.COL0 + PITCH * (k0 + dk)
                if x not in used and 0 < x < self.width:
                    used.add(x)
                    self.link[net] = x
                    break
            else:
                raise RuntimeError("no link column for " + net)
        # 2. trunks per (net,row)
        trunks = {r: [] for r in range(nrows)}
        for net, plist in self.pins.items():
            if len(plist) < 2:
                continue
            for r in sorted({r for r, _ in plist}):
                xs = [x for rr, x in plist if rr == r]
                if net in self.link:
                    xs.append(self.link[net])
                trunks[r].append((min(xs) - 2, max(xs) + 3, net))
        # 3. track assignment (greedy, preferred tracks first)
        self.track = {}            # (net,row) -> track index
        self.trunk_x = {}
        self.row_tmax = []
        for r in range(nrows):
            occ = {}
            tmax = 5
            for x1, x2, net in sorted(trunks[r], key=lambda t: (-(t[1] - t[0]), t[0])):
                extra = 6
                cand = list(TRACK_PREF)
                while True:
                    done = False
                    for t in cand:
                        if all(x2 + 4 <= a or b + 4 <= x1 for a, b in occ.get(t, [])):
                            occ.setdefault(t, []).append((x1, x2))
                            self.track[(net, r)] = t
                            self.trunk_x[(net, r)] = (x1, x2)
                            tmax = max(tmax, t)
                            done = True
                            break
                    if done:
                        break
                    cand = [extra]
                    extra += 1
            self.row_tmax.append(tmax)
        # 4. row origins
        self.row_y = []
        y = 0
        for r in range(nrows):
            self.row_y.append(y)
            y += max(ROW_MIN_PITCH, 54 + PITCH * self.row_tmax[r])
        self.height = y

    def track_y(self, r, t):
        return self.row_y[r] + VIA_Y[0] + PITCH * t

    # ---- Magic Tcl ---------------------------------------------------
    def tcl(self):
        o = ["load %s -force" % self.d.name, "select clear",
             "box values -100 -100 %d %d" % (self.width + 100, self.height + 100),
             "erase"]
        self.paint, self.labs = [], []     # kept for render.py

        def P(layer, x1, y1, x2, y2):
            self.paint.append((layer, x1, y1, x2, y2))
            o.extend(["box values %d %d %d %d" % (x1, y1, x2, y2), "paint %s" % layer])

        def L(text, layer, x, y):
            self.labs.append((text, layer, x, y))
            o.extend(["box values %d %d %d %d" % (x, y, x + 1, y + 1),
                      "label %s c %s" % (text, layer)])
        for cell, inst, x, r in self.inst_pos:
            o.append("box values %d %d %d %d" % (x, self.row_y[r], x + 1, self.row_y[r] + 1))
            o.append("getcell %s child 0 0" % cell)
            o.append("identify %s" % inst)
        o.append("select clear")
        # power: rails extended to both sides, VDD strap left, GND strap right
        xl, xr = -2 * POWER_W, self.width + 2 * POWER_W
        nrows = len(self.d.rows)
        for r in range(nrows):
            y = self.row_y[r]
            P('metal1', xl, y + 90, self.width, y + 98)
            P('metal1', 0, y, xr, y + 8)
        if nrows > 1:
            P('metal1', xl, self.row_y[0] + 90, xl + POWER_W, self.row_y[-1] + 98)
            P('metal1', xr - POWER_W, self.row_y[0], xr, self.row_y[-1] + 8)
        L('vdd!', 'metal1', xl + 2, self.row_y[0] + 93)
        L('gnd!', 'metal1', xr - 3, self.row_y[0] + 3)
        # signal routing
        for net, plist in sorted(self.pins.items()):
            if len(plist) < 2:
                r, x = plist[0]
                vy = self.row_y[r] + VIA_Y[0]
                P('metal2', x - 2, vy, x + 3, vy + 5)
                L(net, 'metal2', x, vy + 2)
                continue
            for r in sorted({r for r, _ in plist}):
                t = self.track[(net, r)]
                ty = self.track_y(r, t)
                x1, x2 = self.trunk_x[(net, r)]
                P('metal3', x1, ty, x2, ty + 5)
                for rr, x in plist:
                    if rr != r:
                        continue
                    vy = self.row_y[r] + VIA_Y[0]
                    P('metal2', x - 1, min(vy, ty), x + 2, max(vy, ty) + 5)
                    P('m3c', x - 2, ty, x + 3, ty + 5)
            r0 = min(r for r, _ in plist)
            t0 = self.track[(net, r0)]
            L(net, 'metal3', self.trunk_x[(net, r0)][0] + 2, self.track_y(r0, t0) + 2)
            if net in self.link:
                x = self.link[net]
                ys = [self.track_y(r, self.track[(net, r)]) for r in {r for r, _ in plist}]
                P('metal4', x - 2, min(ys), x + 3, max(ys) + 5)
                for ty in ys:
                    P('m4c', x - 2, ty, x + 3, ty + 5)
        o.append("save %s" % self.d.name)
        return o

    def stats(self):
        ntr = sum(len(cells.LEAF_SPICE[c][1]) for c, _, _ in self.d.insts)
        return dict(name=self.d.name, rows=len(self.d.rows), width=self.width,
                    height=self.height, row_y=self.row_y, row_w=self.row_w,
                    transistors=ntr, nets=len(self.pins),
                    width_um=round(self.width * 0.09, 2),
                    height_um=round(self.height * 0.09, 2))
