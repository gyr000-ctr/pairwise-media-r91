# audiosidegain

## 题面（可直接粘贴）

侧链增益（外部键控 + 阈值）。约束：增益由侧链包络超阈值部分决定且与解析式 ≤1e-9；无侧链信号时增益为 1（≤1e-12）；攻击/释放时间常数与解析包络 ≤1e-6；增益钳制到 [0,1]；100 万样本不超过 700 ms；非法阈值可区分报错。 工作目录为仓库内的 audiosidegain/。 验收：cd audiosidegain && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd audiosidegain && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
