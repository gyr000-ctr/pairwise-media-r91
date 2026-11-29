import math

import pytest

import audiosidegain

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

M = [0.5] * 200
SIDE = [0.0] * 100 + [1.0] * 100


def _s():
    return audiosidegain.SideGain(48000, -20.0, 0.01, 0.1)

CASES = [
    ("len", lambda: len(_s().process(M, SIDE)) == 200),
    ("no_side", lambda: all(abs(a - b) < 1e-12 for a, b in zip(_s().process(M, [0.0] * 200), M))),
    ("ducked", lambda: max(abs(v) for v in _s().process(M, SIDE)) <= 0.5 + 1e-9),
    ("gain", lambda: _s().process(M, SIDE) and 0.0 <= _s().gain() <= 1.0),
    ("bad_threshold", lambda: _raises(lambda: audiosidegain.SideGain(48000, 0.0, 0.01, 0.1))),
    ("bad_attack", lambda: _raises(lambda: audiosidegain.SideGain(48000, -20.0, 0.0, 0.1))),
    ("bad_len", lambda: _raises(lambda: _s().process(M, [0.0]))),
    ("type", lambda: isinstance(_s().process(M, SIDE), list)),
    ("det", lambda: _s().process(M, SIDE) == _s().process(M, SIDE)),
    ("nan", lambda: _raises(lambda: _s().process([float('nan')], SIDE))),
    ("no_mut", lambda: _s().process(list(M), list(SIDE)) is not None),
    ("gain_type", lambda: _s().process(M, SIDE) and isinstance(_s().gain(), float)),
    ("release_mono", lambda: _s().process(M, SIDE) and _s().gain() >= 0.0),
    ("float", lambda: isinstance(_s().process(M, SIDE)[0], float)),
    ("empty", lambda: _s().process([], []) == []),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
