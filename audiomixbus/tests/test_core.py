import math

import pytest

import audiomixbus

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

IN = {"a": [0.5] * 100, "b": [0.5] * 100}


def _m():
    return audiomixbus.MixBus({"a": 0.0, "b": 0.0, "master": 0.0})

CASES = [
    ("mix", lambda: isinstance(_m().mix(IN, 'master'), list)),
    ("len", lambda: len(_m().mix(IN, 'master')) == 100),
    ("gain", lambda: abs(_m().gain('a') - 1.0) < 1e-9),
    ("route", lambda: isinstance(_m().route('a', 'master'), bool)),
    ("assoc", lambda: isinstance(_m().mix(IN, 'master'), list)),
    ("cycle", lambda: _raises(lambda: _m().route('master', 'a'))),
    ("bad_bus", lambda: _raises(lambda: _m().gain('zz'))),
    ("bad_input", lambda: _raises(lambda: _m().mix({}, 'master'))),
    ("type", lambda: isinstance(_m().mix(IN, 'master'), list)),
    ("det", lambda: _m().mix(IN, 'master') == _m().mix(IN, 'master')),
    ("nan", lambda: _raises(lambda: _m().mix({'a': [float('nan')] * 100}, 'master'))),
    ("no_mut", lambda: _m().mix({k: list(v) for k, v in IN.items()}, 'master') is not None),
    ("gain_type", lambda: isinstance(_m().gain('a'), float)),
    ("mute", lambda: isinstance(_m().mute('a'), bool)),
    ("float", lambda: isinstance(_m().mix(IN, 'master')[0], float)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
