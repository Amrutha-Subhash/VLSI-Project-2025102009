"""Leaf standard cells for the 4-bit CLA project (SCN6M_DEEP, lambda = 0.09 um).

All coordinates are in lambda.  Every cell is CELL_H tall, a multiple of
PITCH wide, uses only poly and metal1 internally, and exposes each pin as a
5x5 metal1/metal2 via in the "via zone" (y = VIA_Y0..VIA_Y1) centred on its own
PITCH column, so the router can drop a vertical metal2 stub on any pin.
"""

PITCH = 9          # column pitch (contacted gate pitch and metal2 pitch)
CELL_H = 100       # cell height
COL0 = 5           # x centre of column 0

# vertical plan
GND_Y = (0, 8)
VDD_Y = (90, 98)
N_Y0 = 12          # bottom of NMOS diffusion
P_Y1 = 86          # top of PMOS diffusion
TLO = (36, 40)     # lower metal1/poly track in the middle region
PC_Y = (44, 48)    # poly-contact row
VIA_Y = (50, 55)   # pin vias (metal1-metal2)
WELL_SPLIT = 50


def col(i):
    return COL0 + PITCH * i


class Cell:
    def __init__(self, name, ncols, wn, wp):
        self.name = name
        self.ncols = ncols
        self.width = PITCH * ncols
        self.wn, self.wp = wn, wp
        self.rects = []     # (layer, x1, y1, x2, y2)
        self.pins = {}      # pin name -> column index
        self.labels = []    # (text, layer, x, y)
        self.devices = []   # (type, W) for bookkeeping
        self._frame()

    # ---- primitives -------------------------------------------------
    def r(self, layer, x1, y1, x2, y2):
        assert x2 > x1 and y2 > y1, (self.name, layer, x1, y1, x2, y2)
        self.rects.append((layer, x1, y1, x2, y2))

    @property
    def n_y(self):
        return (N_Y0, N_Y0 + self.wn)

    @property
    def p_y(self):
        return (P_Y1 - self.wp, P_Y1)

    def _frame(self):
        w = self.width
        # wells overhang the cell by 3 so edge diffusion is enclosed by 6
        self.r('pwell', -3, 0, w + 4, WELL_SPLIT)
        self.r('nwell', -3, WELL_SPLIT, w + 4, CELL_H)
        self.r('pselect', 0, 0, w, 9)                 # substrate taps
        self.r('nselect', 0, 9, w, N_Y0 + self.wn + 3)
        self.r('pselect', 0, P_Y1 - self.wp - 3, w, 89)
        self.r('nselect', 0, 89, w, CELL_H)           # well taps
        self.r('metal1', 0, GND_Y[0], w, GND_Y[1])
        self.r('metal1', 0, VDD_Y[0], w, VDD_Y[1])
        c = col(0)
        self.r('psc', c - 2, 3, c + 2, 7)
        self.r('nsc', c - 2, 92, c + 2, 96)
        self.labels.append(('gnd!', 'metal1', 12, 4))
        self.labels.append(('vdd!', 'metal1', 12, 94))

    def diff(self, i0, i1):
        """N and P diffusion spanning columns i0..i1."""
        x1, x2 = col(i0) - 2, col(i1) + 2
        self.r('ndiffusion', x1, self.n_y[0], x2, self.n_y[1])
        self.r('pdiffusion', x1, self.p_y[0], x2, self.p_y[1])

    def ncont(self, i):
        c = col(i)
        self.r('ndc', c - 2, self.n_y[0] + 1, c + 2, self.n_y[1] - 1)

    def pcont(self, i):
        c = col(i)
        self.r('pdc', c - 2, self.p_y[0] + 1, c + 2, self.p_y[1] - 1)

    def gate_x(self, i):
        """Gate poly sits between column i and i+1."""
        return (col(i) + 3, col(i) + 5)

    def ngate(self, i, ytop):
        x1, x2 = self.gate_x(i)
        self.r('poly', x1, self.n_y[0] - 3, x2, ytop)
        self.devices.append(('n', self.wn))

    def pgate(self, i, ybot):
        x1, x2 = self.gate_x(i)
        self.r('poly', x1, ybot, x2, self.p_y[1] + 3)
        self.devices.append(('p', self.wp))

    def fullgate(self, i):
        x1, x2 = self.gate_x(i)
        self.r('poly', x1, self.n_y[0] - 3, x2, self.p_y[1] + 3)
        self.devices.append(('n', self.wn))
        self.devices.append(('p', self.wp))

    def gnd(self, i):
        c = col(i)
        self.ncont(i)
        self.r('metal1', c - 2, GND_Y[0], c + 2, self.n_y[1] - 1)

    def vdd(self, i):
        c = col(i)
        self.pcont(i)
        self.r('metal1', c - 2, self.p_y[0] + 1, c + 2, VDD_Y[1])

    def m1v(self, i, y1, y2):
        c = col(i)
        self.r('metal1', c - 2, y1, c + 2, y2)

    def pin(self, name, i):
        """5x5 metal1-metal2 via on column i in the via zone."""
        c = col(i)
        self.r('m2c', c - 2, VIA_Y[0], c + 3, VIA_Y[1])
        self.pins[name] = i
        self.labels.append((name, 'metal1', c, VIA_Y[0] - 1))

    def polypin(self, name, i, gate_i, y=PC_Y):
        """Poly contact on column i joined to the gate between gate_i and
        gate_i+1, with a metal1 strap up to the pin via."""
        c = col(i)
        gx1, gx2 = self.gate_x(gate_i)
        self.r('pc', c - 2, y[0], c + 2, y[1])
        if 0 < gx1 - (c + 2) <= 2 or 0 < (c - 2) - gx2 <= 2:
            # gate is right next to the contact: fill the full contact height
            self.r('poly', min(c - 2, gx1), y[0], max(c + 2, gx2), y[1])
        else:
            ym = (y[0] + y[1]) // 2
            self.r('poly', min(c - 2, gx1), ym - 1, max(c + 2, gx2), ym + 1)
        self.r('metal1', c - 2, y[0], c + 2, VIA_Y[1])
        self.pin(name, i)


def make_inv(name='INV', wn=10, wp=20):
    """Inverter.  Pins: A (col 0), Y (col 1)."""
    c = Cell(name, 2, wn, wp)
    c.diff(0, 1)
    c.gnd(0)
    c.vdd(0)
    c.fullgate(0)
    c.ncont(1)
    c.pcont(1)
    c.m1v(1, c.n_y[0] + 1, c.p_y[1] - 1)
    c.polypin('A', 0, 0)
    c.pin('Y', 1)
    return c


def make_nand2(name='NAND2', wn=20, wp=20):
    """2-input NAND.  Pins: A (col 0), Y (col 1), B (col 2).
    NMOS: Y - gateA - x - gateB - GND.  PMOS: VDD - gateA - Y - gateB - VDD."""
    c = Cell(name, 3, wn, wp)
    c.diff(0, 2)
    c.fullgate(0)
    c.fullgate(1)
    # NMOS drain (Y) on column 0, source (GND) on column 2
    c.ncont(0)
    c.gnd(2)
    # PMOS sources on columns 0 and 2, drain (Y) on column 1
    c.vdd(0)
    c.vdd(2)
    c.pcont(1)
    # Y: N col0 -> up to TLO -> across to col 1 -> up to P col1
    c.m1v(0, c.n_y[0] + 1, TLO[1])
    c.r('metal1', col(0) - 2, TLO[0], col(1) + 2, TLO[1])
    c.m1v(1, TLO[0], c.p_y[1] - 1)
    c.polypin('A', 0, 0)
    c.pin('Y', 1)
    c.polypin('B', 2, 1)
    return c


def make_tg(name='TG', wn=10, wp=20):
    """Transmission gate.  Pins: EN (col 0, NMOS gate), A (col 1), B (col 2),
    ENB (col 3, PMOS gate)."""
    c = Cell(name, 4, wn, wp)
    c.diff(1, 2)
    c.ncont(1)
    c.pcont(1)
    c.ncont(2)
    c.pcont(2)
    c.m1v(1, c.n_y[0] + 1, c.p_y[1] - 1)
    c.m1v(2, c.n_y[0] + 1, c.p_y[1] - 1)
    c.ngate(1, TLO[1] - 1)
    c.pgate(1, PC_Y[0] + 1)
    c.polypin('EN', 0, 1, y=TLO)
    c.pin('A', 1)
    c.pin('B', 2)
    c.polypin('ENB', 3, 1, y=PC_Y)
    return c


LEAF = {
    'INV': make_inv,
    'NAND2': make_nand2,
    'TG': make_tg,
}

# transistor list of each leaf cell, as SPICE (pins then vdd gnd)
LEAF_SPICE = {
    'INV': (['A', 'Y'], [
        "MP1 Y A VDD VDD CMOSP W=1.8u L=0.18u",
        "MN1 Y A VSS VSS CMOSN W=0.9u L=0.18u"]),
    'NAND2': (['A', 'B', 'Y'], [
        "MP1 Y A VDD VDD CMOSP W=1.8u L=0.18u",
        "MP2 Y B VDD VDD CMOSP W=1.8u L=0.18u",
        "MN1 Y A nx VSS CMOSN W=1.8u L=0.18u",
        "MN2 nx B VSS VSS CMOSN W=1.8u L=0.18u"]),
    'TG': (['A', 'B', 'EN', 'ENB'], [
        "MN1 A EN B VSS CMOSN W=0.9u L=0.18u",
        "MP1 A ENB B VDD CMOSP W=1.8u L=0.18u"]),
}


def cell_tcl(c):
    """Tcl that builds, saves, DRCs and extracts one leaf cell."""
    out = ["load %s -force" % c.name, "select clear",
           "box values 0 0 %d %d" % (c.width, CELL_H), "erase"]
    for layer, x1, y1, x2, y2 in c.rects:
        out.append("box values %d %d %d %d" % (x1, y1, x2, y2))
        out.append("paint %s" % layer)
    for text, layer, x, y in c.labels:
        out.append("box values %d %d %d %d" % (x, y, x + 1, y + 1))
        out.append("label %s c %s" % (text, layer))
    out.append("save %s" % c.name)
    return out
