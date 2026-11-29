"""audiomixbus 核心实现（层级求和 + 增益归一，仅标准库）。

设计要点：
- 每个总线有固定 dB 增益，线性增益按解析式 10 ** (db / 20) 换算。
- 总线构成单父树：route(child, parent) 把 child 的输出送入 parent；
  若存在名为 "master" 的总线，其余总线默认路由到它。
- 求和顺序确定（直接输入在前，子总线按名称排序），保证结合律级别
  的一致性（固定顺序下 (A+B)+C 与 A+(B+C) 的浮点误差 ~1e-16）。
- 静音总线输出为零，不向父总线贡献任何信号。
- 所有错误均为 ValueError 子类，可按需区分。
"""

import math

__all__ = [
    "MixBus",
    "MixBusError",
    "UnknownBusError",
    "CycleError",
    "InvalidInputError",
]


class MixBusError(ValueError):
    """混音总线所有错误的基类（可按 ValueError 捕获）。"""


class UnknownBusError(MixBusError):
    """引用了不存在的总线名。"""


class CycleError(MixBusError):
    """路由会形成环路。"""


class InvalidInputError(MixBusError):
    """混音输入非法（空输入、长度不一致、非有限样本等）。"""


class MixBus:
    """层级混音总线。

    gains_db: dict，总线名 -> 增益（dB）。
    """

    def __init__(self, gains_db):
        if not isinstance(gains_db, dict) or not gains_db:
            raise InvalidInputError("gains_db 必须是非空 dict")
        self._gain_db = {}
        self._gain_lin = {}
        for name, db in gains_db.items():
            if not isinstance(name, str) or not name:
                raise UnknownBusError("总线名必须是非空字符串: %r" % (name,))
            if isinstance(db, bool) or not isinstance(db, (int, float)):
                raise InvalidInputError("增益必须是数字（dB）: %r" % (db,))
            if not math.isfinite(db):
                raise InvalidInputError("增益必须有限: %r" % (db,))
            self._gain_db[name] = float(db)
            self._gain_lin[name] = 10.0 ** (float(db) / 20.0)
        # 单父树结构
        self._parents = {}  # child -> parent
        self._children = {name: [] for name in self._gain_db}  # parent -> [child,...]（有序）
        self._muted = set()
        # 默认路由：若存在 master，其余总线都送入 master
        if "master" in self._gain_db:
            for name in self._gain_db:
                if name != "master":
                    self._parents[name] = "master"
                    self._children["master"].append(name)
            self._children["master"].sort()

    # ---- 内部工具 ----

    def _require_bus(self, name):
        if name not in self._gain_db:
            raise UnknownBusError("未知总线: %r" % (name,))

    # ---- 公共 API ----

    def gain(self, name):
        """返回总线的线性增益（10 ** (db / 20)）。"""
        self._require_bus(name)
        return self._gain_lin[name]

    def route(self, child, parent):
        """把 child 总线的输出路由到 parent 总线。成环则抛 CycleError。"""
        self._require_bus(child)
        self._require_bus(parent)
        if child == parent:
            raise CycleError("总线不能路由到自身: %r" % (child,))
        # 沿 parent 的既有父链向上走，若遇到 child 则成环
        node = parent
        seen = set()
        while node is not None:
            if node == child:
                raise CycleError("路由 %r -> %r 会形成环路" % (child, parent))
            if node in seen:  # 防御：已有环（正常不会发生）
                raise CycleError("既有路由已存在环路")
            seen.add(node)
            node = self._parents.get(node)
        old = self._parents.get(child)
        if old == parent:
            return True  # 幂等
        if old is not None:
            self._children[old].remove(child)
        self._parents[child] = parent
        self._children[parent].append(child)
        self._children[parent].sort()
        return True

    def mute(self, name):
        """静音总线：其输出（含其子树）不再贡献给父总线。"""
        self._require_bus(name)
        self._muted.add(name)
        return True

    def unmute(self, name):
        """取消静音。"""
        self._require_bus(name)
        self._muted.discard(name)
        return True

    def mix(self, inputs, bus):
        """混音：把 inputs（总线名 -> 样本序列）送入对应总线，返回 bus 的输出列表。

        - inputs 必须是非空 dict，键必须是已注册的总线名；
        - 所有输入长度必须一致；
        - 样本必须是有限实数（NaN/inf 报错）；
        - 不修改调用方传入的序列。
        """
        self._require_bus(bus)
        if not isinstance(inputs, dict) or not inputs:
            raise InvalidInputError("inputs 必须是非空 dict")
        lengths = set()
        for name, samples in inputs.items():
            self._require_bus(name)
            self._validate_samples(name, samples)
            lengths.add(len(samples))
        if len(lengths) != 1:
            raise InvalidInputError("所有输入序列长度必须一致: %r" % sorted(lengths))
        n = lengths.pop()
        out = self._render(bus, n, inputs, {})
        if isinstance(out, list):
            return out
        return list(out)

    # ---- 内部实现 ----

    @staticmethod
    def _validate_samples(name, samples):
        try:
            total = math.fsum(samples)
        except (TypeError, ValueError, OverflowError) as exc:
            raise InvalidInputError(
                "总线 %r 的样本必须是有限实数" % (name,)
            ) from exc
        if not math.isfinite(total):
            raise InvalidInputError("总线 %r 的样本包含 NaN 或 inf" % (name,))

    def _render(self, bus, n, inputs, cache):
        """计算 bus 的输出（长度 n 的列表），结果缓存于本次 mix 调用内。"""
        cached = cache.get(bus)
        if cached is not None:
            return cached
        if bus in self._muted:
            result = [0.0] * n
            cache[bus] = result
            return result
        parts = []
        direct = inputs.get(bus)
        if direct is not None:
            parts.append(direct)
        for child in self._children[bus]:  # 已按名称排序，顺序确定
            parts.append(self._render(child, n, inputs, cache))
        if not parts:
            result = [0.0] * n
        else:
            acc = parts[0]
            for p in parts[1:]:
                acc = [x + y for x, y in zip(acc, p)]
            g = self._gain_lin[bus]
            if g != 1.0:
                acc = [g * x for x in acc]
            result = acc
        cache[bus] = result
        return result
