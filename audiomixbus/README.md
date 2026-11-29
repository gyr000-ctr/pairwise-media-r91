# audiomixbus

## 题面（可直接粘贴）

混音总线（层级求和 + 增益归一）。约束：总线求和满足结合律（(A+B)+C == A+(B+C)，≤1e-12）；总线增益为 dB 换算且与解析式 ≤1e-9；静音总线不贡献输出（≤1e-12）；总线环路可检测（成环报错）；100 万样本不超过 700 ms；非法总线名可区分报错。 工作目录为仓库内的 audiomixbus/。 验收：cd audiomixbus && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd audiomixbus && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
