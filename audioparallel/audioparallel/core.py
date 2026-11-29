"""audioparallel 核心 API：并联处理（相位对齐 + 混合），仅标准库。"""

import math

__all__ = ["Parallel"]


def _validate_signal(name, sig):
    if sig is None:
        raise ValueError(f"{name} must not be None")
    try:
        n = len(sig)
    except TypeError:
        raise ValueError(f"{name} must be a sequence of floats")
    if n == 0:
        raise ValueError(f"{name} must not be empty")
    return n


class Parallel:
    """干/湿并联处理器：延迟补偿对齐 + 求和混合。"""

    def __init__(self, delay_samples):
        """构造：delay_samples 为湿路相对干路的延迟（采样数，非负整数）。"""
        if isinstance(delay_samples, bool) or not isinstance(delay_samples, int):
            raise ValueError("delay_samples must be an integer")
        if delay_samples < 0:
            raise ValueError("delay_samples must be >= 0")
        self.delay_samples = delay_samples

    def blend(self, dry, wet):
        """并联混合：逐样本输出 dry[i] + wet[i]，不修改输入。"""
        n = _validate_signal("dry", dry)
        m = _validate_signal("wet", wet)
        if n != m:
            raise ValueError("dry and wet must have the same length")
        out = []
        append = out.append
        for d, w in zip(dry, wet):
            if d != d or w != w:  # NaN 检查
                raise ValueError("signal contains NaN")
            append(d + w)
        return out

    def align(self, wet):
        """延迟补偿：将湿信号提前 delay_samples 个采样，与干路相位对齐。

        返回与输入等长的新列表，末尾以 0.0 填充。
        """
        _validate_signal("wet", wet)
        d = self.delay_samples
        if d == 0:
            return list(wet)
        shifted = list(wet[d:])
        shifted.extend([0.0] * min(d, len(wet)))
        return shifted

    def correlation(self, dry, wet):
        """干/湿零延迟归一化互相关系数（余弦相似度），返回 float。"""
        n = _validate_signal("dry", dry)
        m = _validate_signal("wet", wet)
        if n != m:
            raise ValueError("dry and wet must have the same length")
        dot = 0.0
        ed = 0.0
        ew = 0.0
        for d, w in zip(dry, wet):
            if d != d or w != w:
                raise ValueError("signal contains NaN")
            dot += d * w
            ed += d * d
            ew += w * w
        if ed == 0.0 or ew == 0.0:
            return 0.0
        return dot / math.sqrt(ed * ew)
