# quantmetrics

十一项绩效指标，只依赖 Python 标准库。用来在回测结果上快速算一套可解释、可对照的风险收益指标。

## 指标

| 函数 | 含义 |
| --- | --- |
| `total_return` | 累计收益 |
| `cagr` | 年化复合增长率 |
| `volatility` | 年化波动率 |
| `sharpe` | 夏普比率（年化） |
| `sortino` | 索提诺比率（下行波动） |
| `max_drawdown` | 最大回撤 |
| `calmar` | CAGR / 最大回撤 |
| `win_rate` | 盈利周期占比 |
| `profit_factor` | 总盈利 / 总亏损 |
| `historical_var` | 历史法 VaR（分位数） |
| `summary` | 一次返回全部指标 |

## 用法

```python
import quantmetrics as qm

returns = [0.01, -0.02, 0.03, 0.005]
print(qm.summary(returns))
```

## 设计约定

- 输入是**简单周期收益**（0.01 = +1%），不是对数收益；
- 任何 `-100%` 或更差的周期收益直接报错，避免复利路径出现负数；
- 夏普/索提诺在零波动或没有下行收益时抛错，而不是返回一个 `None` 混进结果；
- 所有指标都有离线单元测试，不依赖行情接口。

## 测试

```bash
python -m pytest
```

## 许可

许可证见 [LICENSE](LICENSE)。