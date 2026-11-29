"""audiofinal —— 终混：限幅（ceiling）+ 抖动（dither）+ 位深量化。

仅使用 Python 标准库。

设计要点
--------
量化
    栅格步长 ``step = 2 / 2**bits``（2 的幂次，运算精确），满刻度为
    ``[-1, 1]``，故量化级数恰为 ``2**bits``。输出始终落在栅格上：
    ``y = k * step``，``k`` 为整数。

抖动
    量化前加入 TPDF 抖动（两个独立均匀分布之差，峰峰 2 LSB）。抖动用
    ``(u, -u)`` 成对分配：相邻两个样本共享同一随机量、符号相反，成对
    抵消后抖动不向长信号引入任何直流偏移，同时抖动仍参与量化判决，
    不同 seed 的输出因此不同。奇数长度时末尾样本不加抖动，保持
    抖动总和精确为 0。

误差控制
    采用误差载波：把累计量化误差（以 LSB 计）带入下一样本的取整，
    使 ``|carry| <= 0.5`` 恒成立。由于成对抖动之和为 0，可得
    ``sum(输出 - 输入) = step * carry``，故总误差不超过半个 LSB，量化
    误差均值以 ``1/N`` 收敛。

限幅
    可表示的栅格下标范围为 ``|k| <= floor(ceiling / step)``，故输出峰值
    严格 ``<= ceiling``。抖动幅值按每个样本到两侧栅格边界的余量动态
    取上限（不超过 1 LSB），成对共用较小者，保证抖动不会把量化下标推
    出栅格范围。

旁路
    ``dither=False`` 时不限幅、不量化、不加抖动，原样（复制为 float）
    返回，恒等。
"""

import math
import random

__all__ = ["FinalMix"]

# 位深允许范围：2..32 位。1 位（仅符号）及 0/负数/非整数视为非法。
_BITS_MIN = 2
_BITS_MAX = 32


def _round_half_away(v):
    """四舍五入（远离零方向），返回整数。"""
    if v >= 0.0:
        return int(v + 0.5)
    return -int(-v + 0.5)


class FinalMix:
    """终混器：限幅 + 抖动 + 位深量化。"""

    def __init__(self, ceiling, bits, dither, seed):
        # ---- ceiling：有限正实数 ----
        if isinstance(ceiling, bool) or not isinstance(ceiling, (int, float)):
            raise TypeError("ceiling 必须为实数")
        ceiling = float(ceiling)
        if not math.isfinite(ceiling) or ceiling <= 0.0:
            raise ValueError("ceiling 必须为有限正数")

        # ---- bits：整数，且与量化级数 2**bits 一致 ----
        if isinstance(bits, bool) or not isinstance(bits, int):
            raise TypeError("bits（位深）必须为整数")
        if bits < _BITS_MIN or bits > _BITS_MAX:
            raise ValueError(
                "非法位深 %r：合法范围为 %d..%d（量化级数 2**bits 不可表示）"
                % (bits, _BITS_MIN, _BITS_MAX)
            )

        # ---- seed：整数，保证可复现 ----
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError("seed 必须为整数")

        self.ceiling = ceiling
        self.bits = bits
        self.dither = bool(dither)
        self.seed = seed

        # 量化级数、栅格步长等常量
        self._levels = 1 << bits
        self._step = 2.0 / self._levels          # 2 的幂次，精确
        self._inv_step = self._levels * 0.5      # 1.0 / step，精确
        self._kmax = 1 << (bits - 1)             # 满刻度栅格半幅

        # 可表示栅格下标：|k * step| <= min(ceiling, 1.0)
        khi = int(ceiling * self._inv_step)
        if khi > self._kmax:
            khi = self._kmax
        elif khi < 0:
            khi = 0
        self._khi = khi
        self._klo = -khi

        # 输入上限即可表示的最大栅格值；抖动幅度按样本动态限定，保证
        # 量化下标不被截断（见 process）。
        self._max_val = khi * self._step
        self._amp = 1.0                          # TPDF 抖动，峰峰 2 LSB

        # quantize() 的持久状态：随机源、误差载波、成对抖动
        self._qrng = random.Random((seed * 2654435761) ^ 0x5EED5EED)
        self._qcarry = 0.0
        self._qsign = 1.0
        self._qu = 0.0
        self._qamp = 0.0

    # ------------------------------------------------------------------
    def levels(self):
        """量化级数，恒为 2**bits。"""
        return self._levels

    # ------------------------------------------------------------------
    def quantize(self, x):
        """对单个样本做抖动量化，返回栅格上的浮点值。

        结果始终落在量化栅格上（``y / step`` 为整数），且 ``|y| <=
        ceiling``。范围内输入限幅到满刻度；跨调用的成对抖动使抖动不引入
        直流偏移，误差载波使量化误差均值随调用次数趋于 0。
        """
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("样本必须为实数")
        x = float(x)
        if not math.isfinite(x):
            raise ValueError("样本不能为 NaN/Inf")

        klo = self._klo
        khi = self._khi
        if x > self._max_val:
            x = self._max_val
        elif x < -self._max_val:
            x = -self._max_val
        r = x * self._inv_step

        if self.dither:
            # 相邻两次调用共享同一随机量、符号相反，成对精确抵消。抖动幅值
            # 取 1 LSB 与样本到两侧栅格余量的较小值，保证下标不被截断。
            if self._qsign > 0.0:
                a = r - klo
                t = khi - r
                if t < a:
                    a = t
                if a > self._amp:
                    a = self._amp
                elif a < 0.0:
                    a = 0.0
                self._qamp = a
                self._qu = (self._qrng.random() - self._qrng.random()) * self._qamp
            u = self._qu * self._qsign
            self._qsign = -self._qsign
        else:
            u = 0.0
        r += u

        v = r - self._qcarry
        k = _round_half_away(v)
        if k > khi:
            k = khi
        elif k < klo:
            k = klo

        # 误差载波：累计量化误差（以 LSB 计），|carry| <= 0.5
        carry = self._qcarry + k - r
        if carry > 0.5:
            carry = 0.5
        elif carry < -0.5:
            carry = -0.5
        self._qcarry = carry
        return k * self._step

    # ------------------------------------------------------------------
    def process(self, samples):
        """终混一批样本，返回新的 list（不修改输入）。

        * 输出峰值严格 ``<= ceiling``；
        * 输入为 NaN/Inf 时抛 ValueError；
        * 同一 seed 下多次调用结果完全一致。
        """
        vals = list(samples)
        n = len(vals)

        # 统一类型/有限性校验（map/all 在 C 层循环，避免 Python 级开销）
        try:
            finite = all(map(math.isfinite, vals))
        except TypeError:
            raise TypeError("样本必须为实数") from None
        if not finite:
            raise ValueError("样本不能为 NaN/Inf")
        if n == 0:
            return []

        # ---- 旁路：恒等（只做类型归一，不限幅/量化/抖动） ----
        if not self.dither:
            return [float(x) for x in vals]

        result = [0.0] * n

        xmax = self._max_val
        inv = self._inv_step
        klo = self._klo
        khi = self._khi
        step = self._step
        amp = self._amp
        rand = random.Random(self.seed).random

        carry = 0.0        # 累计量化误差（以 LSB 计），|carry| <= 0.5
        i = 0
        while i < n:
            xf = float(vals[i])
            if xf > xmax:
                x1 = xmax
            elif xf < -xmax:
                x1 = -xmax
            else:
                x1 = xf
            r1 = x1 * inv

            if i + 1 < n:
                nf = float(vals[i + 1])
                if nf > xmax:
                    x2 = xmax
                elif nf < -xmax:
                    x2 = -xmax
                else:
                    x2 = nf
                r2 = x2 * inv

                # 抖动幅值（以 LSB 计）：每个样本按两侧栅格余量取上限，
                # 成对共用较小者，保证 ±d 都不把量化下标推出栅格范围，
                # 从而抖动精确抵消、误差载波可完全吸收量化误差。
                lim = r1 - klo
                t = khi - r1
                if t < lim:
                    lim = t
                t = r2 - klo
                if t < lim:
                    lim = t
                t = khi - r2
                if t < lim:
                    lim = t
                if lim > amp:
                    lim = amp
                elif lim < 0.0:
                    lim = 0.0

                if lim > 0.0:
                    d = (rand() - rand()) * lim
                else:
                    d = 0.0

                # 成对抖动：+d / -d，总和为 0，不引入直流偏移
                v = r1 + d - carry
                k = _round_half_away(v)
                if k > khi:
                    k = khi
                elif k < klo:
                    k = klo
                result[i] = k * step
                carry += k - r1 - d

                v = r2 - d - carry
                k = _round_half_away(v)
                if k > khi:
                    k = khi
                elif k < klo:
                    k = klo
                result[i + 1] = k * step
                carry += k - r2 + d

                if carry > 0.5:
                    carry = 0.5
                elif carry < -0.5:
                    carry = -0.5
                i += 2
            else:
                # 奇数长度末尾孤立样本：不加抖动，保持抖动总和为 0
                v = r1 - carry
                k = _round_half_away(v)
                if k > khi:
                    k = khi
                elif k < klo:
                    k = klo
                result[i] = k * step
                carry += k - r1
                if carry > 0.5:
                    carry = 0.5
                elif carry < -0.5:
                    carry = -0.5
                i += 1

        return result
