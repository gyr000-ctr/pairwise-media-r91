"""audiofinal 核心 API（初始未实现，仅标准库）。"""


class FinalMix:
    def __init__(self, ceiling, bits, dither, seed):
        """构造"""
        raise NotImplementedError

    def process(self, samples):
        """终混"""
        raise NotImplementedError

    def quantize(self, x):
        """量化"""
        raise NotImplementedError
