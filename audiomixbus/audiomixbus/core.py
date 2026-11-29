"""audiomixbus 核心 API（初始未实现，仅标准库）。"""


class MixBus:
    def __init__(self, gains_db):
        """构造"""
        raise NotImplementedError

    def route(self, child, parent):
        """路由"""
        raise NotImplementedError

    def mix(self, inputs):
        """混音"""
        raise NotImplementedError
