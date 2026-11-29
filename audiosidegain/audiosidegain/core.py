"""audiosidegain 核心 API（侧链增益：外部键控 + 阈值，仅标准库）。

侧链包络采用攻击/释放单极点包络跟随器：

    ca = exp(-1 / (rate * attack)),  cr = exp(-1 / (rate * release))
    env[n] = c * env[n-1] + (1 - c) * |side[n]|
    （|side| 上升时用 ca，下降时用 cr）

增益由包络超过阈值（线性域）的部分决定，并钳制到 [0, 1]：

    gain[n] = min(1, thr_lin / env[n])  （env[n] > thr_lin 时）
    gain[n] = 1                          （否则）

输出 output[n] = main[n] * gain[n]。
"""

import math

__all__ = ["SideGain"]


class SideGain:
    """外部键控（侧链）增益处理器。"""

    def __init__(self, rate, threshold, attack, release):
        """构造。

        rate      采样率（Hz），必须为正数。
        threshold 阈值（dB），必须为有限负数（如 -20.0）。
        attack    攻击时间常数（秒），必须为有限正数。
        release   释放时间常数（秒），必须为有限正数。

        非法参数抛出 ValueError。
        """
        if isinstance(rate, bool) or not isinstance(rate, (int, float)):
            raise ValueError("rate 必须为数值")
        if not math.isfinite(rate) or rate <= 0:
            raise ValueError("rate 必须为正数")
        if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
            raise ValueError("threshold 必须为数值（dB）")
        if not math.isfinite(threshold) or threshold >= 0.0:
            raise ValueError("threshold 必须为负的 dB 值")
        for name, value in (("attack", attack), ("release", release)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("%s 必须为数值（秒）" % name)
            if not math.isfinite(value) or value <= 0.0:
                raise ValueError("%s 必须为正数（秒）" % name)

        self._rate = float(rate)
        self._threshold_db = float(threshold)
        self._attack = float(attack)
        self._release = float(release)

        self._thr_lin = math.pow(10.0, self._threshold_db / 20.0)
        self._ca = math.exp(-1.0 / (self._rate * self._attack))
        self._cr = math.exp(-1.0 / (self._rate * self._release))

        self._env = 0.0
        self._gain = 1.0

    def process(self, main, side):
        """按侧链包络对主信号施加增益，返回新的 float 列表。

        main 与 side 长度必须一致，元素必须为有限数值，
        否则抛出 ValueError。输入序列不会被修改。
        """
        main = list(main)
        side = list(side)
        if len(main) != len(side):
            raise ValueError("main 与 side 长度必须一致")
        n = len(main)
        if n == 0:
            return []

        ca = self._ca
        cr = self._cr
        ia = 1.0 - ca
        ir = 1.0 - cr
        thr = self._thr_lin
        env = self._env

        out = []
        append = out.append
        for i in range(n):
            m = main[i]
            s = side[i]
            if m != m or s != s:  # NaN 检查
                raise ValueError("输入包含 NaN")
            if not (math.isfinite(m) and math.isfinite(s)):
                raise ValueError("输入必须为有限数值")
            a = s if s >= 0.0 else -s
            if a > env:
                env = ca * env + ia * a
            else:
                env = cr * env + ir * a
            if env > thr:
                g = thr / env
                if g < 0.0:
                    g = 0.0
                elif g > 1.0:
                    g = 1.0
            else:
                g = 1.0
            append(float(m) * g)

        self._env = env
        self._gain = g
        return out

    def gain(self):
        """当前增益（最近一次处理后的增益，初始为 1.0），范围 [0, 1]。"""
        return float(self._gain)
