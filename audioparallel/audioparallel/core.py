"""audioparallel 核心 API（初始未实现，仅标准库）。"""


class Parallel:
    def __init__(self, delay_samples):
        """构造"""
        raise NotImplementedError

    def blend(self, dry, wet):
        """并联"""
        raise NotImplementedError

    def align(self, wet):
        """对齐"""
        raise NotImplementedError
