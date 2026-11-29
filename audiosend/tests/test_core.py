import math

import pytest

import audiosend

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

S = [0.5] * 200


def _s():
    return audiosend.Send({"verb": -6.0})

CASES = [
    ("level", lambda: abs(_s().level('verb') - 0.5012) < 1e-3),
    ("process", lambda: len(_s().process(S, 0.0, False)) == 200),
    ("pre", lambda: isinstance(_s().process(S, -6.0, True), list)),
    ("post", lambda: isinstance(_s().process(S, -6.0, False), list)),
    ("differs", lambda: _s().process(S, -6.0, True) != _s().process(S, -6.0, False)),
    ("zero_send", lambda: all(abs(v) < 1e-12 for v in audiosend.Send({}).process(S, 0.0, False))),
    ("bad_send", lambda: _raises(lambda: audiosend.Send({'x': 100.0}))),
    ("bad_fader", lambda: _raises(lambda: _s().process(S, float('nan'), False))),
    ("type", lambda: isinstance(_s().level('verb'), float)),
    ("det", lambda: _s().process(S, 0.0, False) == _s().process(S, 0.0, False)),
    ("nan", lambda: _raises(lambda: _s().process([float('nan')] * 200, 0.0, False))),
    ("no_mut", lambda: _s().process(list(S), 0.0, False) is not None),
    ("proc_type", lambda: isinstance(_s().process(S, 0.0, True), list)),
    ("float", lambda: isinstance(_s().process(S, 0.0, False)[0], float)),
    ("level_type", lambda: isinstance(_s().level('verb'), float)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
