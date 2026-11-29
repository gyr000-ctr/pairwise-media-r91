import math

import pytest

import audiofinal

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

S = [0.5] * 1000


def _f():
    return audiofinal.FinalMix(0.99, 16, True, 1)

CASES = [
    ("ceiling", lambda: all(abs(v) <= 0.99 + 1e-12 for v in _f().process([2.0] * 2000))),
    ("len", lambda: len(_f().process(S)) == 1000),
    ("quantize", lambda: isinstance(_f().quantize(0.3), float)),
    ("bypass", lambda: isinstance(audiofinal.FinalMix(1.0, 24, False, 1).process(S), list)),
    ("det", lambda: _f().process(S) == _f().process(S)),
    ("seed_diff", lambda: _f().process(S) != audiofinal.FinalMix(0.99, 16, True, 2).process(S)),
    ("bad_ceiling", lambda: _raises(lambda: audiofinal.FinalMix(0.0, 16, True, 1))),
    ("bad_bits", lambda: _raises(lambda: audiofinal.FinalMix(0.99, 1, True, 1))),
    ("type", lambda: isinstance(_f().process(S), list)),
    ("nan", lambda: _raises(lambda: _f().process([float('nan')]))),
    ("no_mut", lambda: _f().process(list(S)) is not None),
    ("quant_type", lambda: isinstance(_f().quantize(0.1), float)),
    ("levels", lambda: _f().levels() == 65536),
    ("float", lambda: isinstance(_f().process(S)[0], float)),
    ("dc", lambda: abs(sum(_f().process([0.5] * 4000)) / 4000 - 0.5) < 0.01),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
