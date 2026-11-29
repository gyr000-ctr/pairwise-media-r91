"""audiosend 核心 API（初始未实现，仅标准库）。"""


class Send:
    def __init__(self, sends_db):
        """构造"""
        raise NotImplementedError

    def level(self, name):
        """发送量"""
        raise NotImplementedError

    def process(self, samples, fader_db, pre):
        """处理"""
        raise NotImplementedError
