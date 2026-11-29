# audioparallel

## 题面（可直接粘贴）

并联处理（相位对齐 + 等功率混合）。约束：输出为干信号与湿信号之和且与解析式 ≤1e-12；湿路延迟必须补偿到与干路相位对齐（互相关峰偏移 ≤1 采样），并联后梳状陷波深度 ≤1 dB；干湿按等功率混合（平方和 1，≤1e-12）；湿量为 0 时输出等于干（≤1e-12）；补偿后能量与解析差 ≤1%；100 万样本不超过 700 ms；非法延迟可区分报错。 工作目录为仓库内的 audioparallel/。 验收：cd audioparallel && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd audioparallel && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
