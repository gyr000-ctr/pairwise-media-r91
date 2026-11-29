"""audiosidegain 核心 API（初始未实现，仅标准库）。"""


class SideGain:
    def __init__(self, rate, threshold, attack, release):
        """构造"""
        raise NotImplementedError

    def process(self, main, side):
        """处理"""
        raise NotImplementedError

    def gain(self):
        """当前增益"""
        raise NotImplementedError
