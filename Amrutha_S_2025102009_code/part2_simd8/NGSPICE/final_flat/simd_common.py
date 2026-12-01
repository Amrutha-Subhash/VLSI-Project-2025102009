"""Shared definitions for the Part II simulations."""
import vecsim as V

A8 = ['a%d' % i for i in range(8)]
B8 = ['b%d' % i for i in range(8)]
S8 = ['s%d' % i for i in range(8)]
INP_SIMD = A8 + B8 + ['c0', 'mode']     # bit order of the 18-bit vector
INP_BASE = A8 + B8 + ['c0']
OUT = S8 + ['c4', 'c8']


def vec(a, b, c0=0, mode=0):
    return a | (b << 8) | (c0 << 16) | (mode << 17)


def expect(x):
    """Expected outputs for a SIMD8 vector (baseline = mode 0)."""
    a, b, c0, mode = x & 255, (x >> 8) & 255, (x >> 16) & 1, (x >> 17) & 1
    lo = (a & 15) + (b & 15) + c0
    c4 = lo >> 4
    hi = (a >> 4) + (b >> 4) + (0 if mode else c4)
    s = (lo & 15) | ((hi & 15) << 4)
    o = {'s%d' % i: (s >> i) & 1 for i in range(8)}
    o['c4'], o['c8'] = c4, hi >> 4
    return o


def desc(x):
    a, b, c0, mode = x & 255, (x >> 8) & 255, (x >> 16) & 1, (x >> 17) & 1
    return "A=%02X B=%02X C0=%d M=%d" % (a, b, c0, mode)


def bits(x, inputs):
    return V.bits(x, inputs)
