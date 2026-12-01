"""Netlists of every block, built from the leaf cells INV / NAND2 / TG.

The same description is used to write the schematic SPICE netlist and to
place and route the layout, so the two always describe the same circuit.
"""
from layout import Design


# ---- building blocks (append leaf instances to a Design) ----------------
def xor2(d, n, a, b, y):
    """4-NAND XOR."""
    d.add('NAND2', n + '_n1', A=a, B=b, Y=n + '_x1')
    d.add('NAND2', n + '_n2', A=a, B=n + '_x1', Y=n + '_x2')
    d.add('NAND2', n + '_n3', A=b, B=n + '_x1', Y=n + '_x3')
    d.add('NAND2', n + '_n4', A=n + '_x2', B=n + '_x3', Y=y)


def pgbit(d, n, a, b, p, g):
    """p = a xor b, g = a.b ; the first XOR NAND is shared with g."""
    d.add('NAND2', n + '_n1', A=a, B=b, Y=n + '_x1')
    d.add('INV', n + '_ig', A=n + '_x1', Y=g)
    d.add('NAND2', n + '_n2', A=a, B=n + '_x1', Y=n + '_x2')
    d.add('NAND2', n + '_n3', A=b, B=n + '_x1', Y=n + '_x3')
    d.add('NAND2', n + '_n4', A=n + '_x2', B=n + '_x3', Y=p)


def dff(d, n, D, clk, q):
    """Positive-edge master-slave transmission-gate flip-flop (18 T)."""
    cb, xm, xmb, qm, xs, xsb = [n + s for s in
                                ('_cb', '_xm', '_xmb', '_qm', '_xs', '_xsb')]
    d.add('INV', n + '_ick', A=clk, Y=cb)
    d.add('TG', n + '_t1', A=D, B=xm, EN=cb, ENB=clk)     # master samples, clk=0
    d.add('INV', n + '_im1', A=xm, Y=xmb)
    d.add('INV', n + '_im2', A=xmb, Y=qm)
    d.add('TG', n + '_t2', A=qm, B=xm, EN=clk, ENB=cb)    # master holds, clk=1
    d.add('TG', n + '_t3', A=qm, B=xs, EN=clk, ENB=cb)    # slave samples, clk=1
    d.add('INV', n + '_is1', A=xs, Y=xsb)
    d.add('INV', n + '_is2', A=xsb, Y=q)
    d.add('TG', n + '_t4', A=q, B=xs, EN=cb, ENB=clk)     # slave holds, clk=0


def ao21(d, n, g_hi, p_hi, g_lo, y, late_on_a=False):
    """y = g_hi + p_hi.g_lo  as NAND(NOT g_hi, NAND(p_hi, g_lo))."""
    d.add('INV', n + '_i', A=g_hi, Y=n + '_gb')
    if late_on_a:
        d.add('NAND2', n + '_a', A=g_lo, B=p_hi, Y=n + '_pg')
    else:
        d.add('NAND2', n + '_a', A=p_hi, B=g_lo, Y=n + '_pg')
    d.add('NAND2', n + '_o', A=n + '_pg', B=n + '_gb', Y=y)


def and2(d, n, a, b, y):
    d.add('NAND2', n + '_a', A=a, B=b, Y=n + '_nb')
    d.add('INV', n + '_i', A=n + '_nb', Y=y)


def carry(d, n, P, G, c0, C):
    """4-bit Sklansky prefix carry look-ahead.  P,G: lists [0..3]; C: [c1..c4]."""
    # level 1: group (1:0) and (3:2)
    ao21(d, n + '_g10', G[1], P[1], G[0], n + '_G10')
    and2(d, n + '_p10', P[1], P[0], n + '_P10')
    ao21(d, n + '_g32', G[3], P[3], G[2], n + '_G32')
    and2(d, n + '_p32', P[3], P[2], n + '_P32')
    # level 2: group (2:0) and (3:0)
    ao21(d, n + '_g20', G[2], P[2], n + '_G10', n + '_G20')
    and2(d, n + '_p20', P[2], n + '_P10', n + '_P20')
    ao21(d, n + '_g30', n + '_G32', n + '_P32', n + '_G10', n + '_G30')
    and2(d, n + '_p30', n + '_P32', n + '_P10', n + '_P30')
    # carries: c(i+1) = G(i:0) + P(i:0).c0   (c0 on the fast NAND input)
    ao21(d, n + '_c1', G[0], P[0], c0, C[0], late_on_a=True)
    ao21(d, n + '_c2', n + '_G10', n + '_P10', c0, C[1], late_on_a=True)
    ao21(d, n + '_c3', n + '_G20', n + '_P20', c0, C[2], late_on_a=True)
    ao21(d, n + '_c4', n + '_G30', n + '_P30', c0, C[3], late_on_a=True)


A = ['a%d' % i for i in range(4)]
B = ['b%d' % i for i in range(4)]
P = ['p%d' % i for i in range(4)]
G = ['g%d' % i for i in range(4)]
S = ['s%d' % i for i in range(4)]
CY = ['c1', 'c2', 'c3', 'c4']
CIN = ['c0'] + CY[:3]


# ---- stand-alone blocks -------------------------------------------------
def d_inv():
    d = Design('BLK_INV')
    d.add('INV', 'i0', A='a', Y='y')
    d.ports = ['a', 'y']
    return d


def d_nand2():
    d = Design('BLK_NAND2')
    d.add('NAND2', 'n0', A='a', B='b', Y='y')
    d.ports = ['a', 'b', 'y']
    return d


def d_xor2():
    d = Design('BLK_XOR2')
    xor2(d, 'x', 'a', 'b', 'y')
    d.ports = ['a', 'b', 'y']
    return d


def d_dff():
    d = Design('BLK_DFF')
    dff(d, 'f', 'd', 'clk', 'q')
    d.ports = ['d', 'clk', 'q']
    return d


def d_pg():
    d = Design('BLK_PG')
    for i in range(4):
        pgbit(d, 'pg%d' % i, A[i], B[i], P[i], G[i])
    d.ports = A + B + P + G
    return d


def d_carry():
    d = Design('BLK_CARRY')
    carry(d, 'k', P, G, 'c0', CY)
    d.ports = P + G + ['c0'] + CY
    return d


def d_sum():
    d = Design('BLK_SUM')
    for i in range(4):
        xor2(d, 'sx%d' % i, P[i], CIN[i], S[i])
    d.ports = P + CIN + S
    return d


def d_core():
    """Combinational 4-bit CLA with the specified 20/10 inverter loads.
    Row 0: P/G, sum XORs and loads (bit order 0..3); row 1: carry look-ahead."""
    d = Design('CLA4_CORE')
    for i in range(4):
        pgbit(d, 'pg%d' % i, A[i], B[i], P[i], G[i])
    for i in range(4):
        xor2(d, 'sx%d' % i, P[i], CIN[i], S[i])
        d.add('INV', 'ld%d' % i, A=S[i], Y='sl%d' % i)
    d.newrow()
    carry(d, 'k', P, G, 'c0', CY)
    d.ports = A + B + ['c0'] + S + ['c4']
    return d


def d_top():
    """Fig. 1(i): input registers -> CLA -> output registers."""
    d = Design('CLA4_TOP')
    QA = ['qa%d' % i for i in range(4)]
    QB = ['qb%d' % i for i in range(4)]
    SD = ['sd%d' % i for i in range(4)]
    # row 0: cin and A input registers
    dff(d, 'fc', 'cin', 'clk', 'qc')
    for i in range(4):
        dff(d, 'fa%d' % i, A[i], 'clk', QA[i])
    # row 1: B input registers, P/G bits 0-1
    d.newrow()
    for i in range(4):
        dff(d, 'fb%d' % i, B[i], 'clk', QB[i])
    for i in range(2):
        pgbit(d, 'pg%d' % i, QA[i], QB[i], P[i], G[i])
    # row 2: P/G bits 2-3, carry look-ahead, sum bits 0-2
    d.newrow()
    for i in range(2, 4):
        pgbit(d, 'pg%d' % i, QA[i], QB[i], P[i], G[i])
    carry(d, 'k', P, G, 'qc', CY[:3] + ['cd4'])
    cin = ['qc'] + CY[:3]
    for i in range(3):
        xor2(d, 'sx%d' % i, P[i], cin[i], SD[i])
    # row 3: sum bit 3, output registers, output loads
    d.newrow()
    xor2(d, 'sx3', P[3], cin[3], SD[3])
    for i in range(4):
        dff(d, 'fs%d' % i, SD[i], 'clk', S[i])
    dff(d, 'fco', 'cd4', 'clk', 'cout')
    for i in range(4):
        d.add('INV', 'ld%d' % i, A=S[i], Y='sl%d' % i)
    d.ports = A + B + ['cin', 'clk'] + S + ['cout']
    return d


ALL = {
    'BLK_INV': d_inv, 'BLK_NAND2': d_nand2, 'BLK_XOR2': d_xor2,
    'BLK_DFF': d_dff, 'BLK_PG': d_pg, 'BLK_CARRY': d_carry,
    'BLK_SUM': d_sum, 'CLA4_CORE': d_core, 'CLA4_TOP': d_top,
}
