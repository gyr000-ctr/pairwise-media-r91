# audiosend

## 题面（可直接粘贴）

发送量（send level + 前/后推子）。约束：发送量按 dB 换算且与解析式 ≤1e-9；推子前与推子后发送在推子变化时行为不同（可测）；发送量之和与总输出能量一致（≤1e-9）；发送量为 0 时不贡献（≤1e-12）；100 万样本不超过 600 ms；非法发送量可区分报错。 工作目录为仓库内的 audiosend/。 验收：cd audiosend && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd audiosend && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
