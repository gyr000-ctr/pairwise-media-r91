# audiofinal

## 题面（可直接粘贴）

终混（限幅 + 抖动 + 位深）。约束：终混输出峰值严格不超上限（≤1e-12）；抖动后量化误差均值为 0（≤1e-9）；位深与量化级数 2^bits 一致（≤1e-12）；旁路时恒等（≤1e-12）；100 万样本不超过 700 ms；非法位深可区分报错。 工作目录为仓库内的 audiofinal/。 验收：cd audiofinal && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd audiofinal && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
