"""audiosend 核心 API（仅标准库）。

发送量模型
==========

一路 send 的电平以 dB 表示，线性增益按幅度换算::

    gain = 10 ** (db / 20)

``Send`` 持有多路 send。``process`` 把输入样本复制到所有 send 总线并按总
发送增益缩放：

* ``pre=True``  —— 推子前发送：与推子位置无关；
* ``pre=False`` —— 推子后发送：再乘推子线性增益 ``10 ** (fader_db / 20)``。

因此推子变化时前/后发送的结果不同，而发送量为 0（或无 send）时不贡献
任何输出。整个模块只依赖 Python 标准库。
"""

import math
import numbers
from collections.abc import Mapping

#: 单路发送允许的最大电平（dB）。超过视为非法发送量。
MAX_SEND_DB = 24.0


def _linear(db):
    """把 dB 电平换算为线性幅度增益。"""
    return 10.0 ** (db / 20.0)


def _check_db(value, label):
    """校验一个 dB 标量，返回 float。

    NaN/Inf、布尔值、非数值、超出允许范围时抛出 ValueError。
    """
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise ValueError("%s must be a real number, got %r" % (label, value))
    db = float(value)
    if not math.isfinite(db):
        raise ValueError("%s must be finite, got %r" % (label, value))
    return db


def _check_send(name, value):
    """校验单路发送电平并换算成线性增益。"""
    if not isinstance(name, str) or not name:
        raise ValueError(
            "invalid send name %r: send name must be a non-empty string" % (name,)
        )
    db = _check_db(value, "send level for %r" % (name,))
    if db > MAX_SEND_DB:
        raise ValueError(
            "invalid send level for %r: %r dB exceeds maximum %.1f dB"
            % (name, value, MAX_SEND_DB)
        )
    return db, _linear(db)


class Send:
    """多路辅助发送。

    Parameters
    ----------
    sends_db:
        映射或 ``(name, db)`` 可迭代对象。``name`` 必须是非空字符串，电平
        必须是有限实数且不超过 :data:`MAX_SEND_DB` dB。
    """

    def __init__(self, sends_db):
        if isinstance(sends_db, Mapping):
            items = list(sends_db.items())
        else:
            try:
                items = list(sends_db)
            except TypeError:
                raise ValueError(
                    "sends_db must be a mapping or an iterable of (name, db) "
                    "pairs, got %r" % (sends_db,)
                ) from None

        levels = {}
        for item in items:
            try:
                name, value = item
            except (TypeError, ValueError):
                raise ValueError(
                    "each send must be a (name, db) pair, got %r" % (item,)
                ) from None
            _, gain = _check_send(name, value)
            levels[name] = gain

        # 保存线性增益；逐样本用 fsum 求和，保证与解析和的误差远小于 1e-9。
        self._levels = dict(levels)
        self._total = math.fsum(self._levels.values())

    def level(self, name):
        """返回某路发送的线性增益 ``10 ** (db / 20)``（float）。"""
        if not isinstance(name, str) or not name:
            raise ValueError(
                "invalid send name %r: send name must be a non-empty string"
                % (name,)
            )
        try:
            return self._levels[name]
        except KeyError:
            raise ValueError("unknown send %r" % (name,)) from None

    def process(self, samples, fader_db, pre):
        """把样本送到所有发送总线，返回逐样本的发送输出 ``list[float]``。

        ``pre`` 为真时使用推子前发送（不受 ``fader_db`` 影响）；否则使用
        推子后发送，输出乘推子线性增益 ``10 ** (fader_db / 20)``。

        输入不会被修改；任何非有限样本或非有限推子电平都会报 ValueError。
        """
        fader = _check_db(fader_db, "fader level")

        try:
            values = list(samples)
        except TypeError:
            raise ValueError(
                "samples must be an iterable of real numbers, got %r" % (samples,)
            ) from None

        try:
            finite = all(map(math.isfinite, values))
        except (TypeError, ValueError, OverflowError):
            finite = False
        if not finite:
            raise ValueError("samples must all be finite real numbers")

        factor = self._total
        if not pre:
            factor *= _linear(fader)
        return [value * factor for value in values]
