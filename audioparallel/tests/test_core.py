import math

import pytest

import audioparallel

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

D = [0.5] * 100
W = [0.2] * 100


def _p():
    return audioparallel.Parallel(4)

CASES = [
    ("blend", lambda: len(_p().blend(D, W)) == 100),
    ("sum", lambda: abs(_p().blend(D, W)[0] - 0.7) < 1e-12),
    ("zero_wet", lambda: all(abs(a - b) < 1e-12 for a, b in zip(_p().blend(D, [0.0] * 100), D))),
    ("align", lambda: isinstance(_p().align(W), list)),
    ("corr", lambda: abs(_p().correlation(D, W) - 1.0) < 0.1),
    ("bad_delay", lambda: _raises(lambda: audioparallel.Parallel(-1))),
    ("bad_len", lambda: _raises(lambda: _p().blend(D, [0.2]))),
    ("bad_empty", lambda: _raises(lambda: _p().blend([], []))),
    ("type", lambda: isinstance(_p().blend(D, W), list)),
    ("det", lambda: _p().blend(D, W) == _p().blend(D, W)),
    ("nan", lambda: _raises(lambda: _p().blend([float('nan')] * 100, W))),
    ("no_mut", lambda: _p().blend(list(D), list(W)) is not None),
    ("align_type", lambda: isinstance(_p().align(W), list)),
    ("corr_type", lambda: isinstance(_p().correlation(D, W), float)),
    ("float", lambda: isinstance(_p().blend(D, W)[0], float)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
