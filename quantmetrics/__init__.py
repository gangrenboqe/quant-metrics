"""quantmetrics: eleven performance metrics for return series, standard library only."""

from .metrics import (
    cagr,
    calmar,
    drawdown_series,
    equity_curve,
    historical_var,
    max_drawdown,
    profit_factor,
    sharpe,
    sortino,
    summary,
    total_return,
    volatility,
    win_rate,
)

__all__ = [
    "cagr",
    "calmar",
    "drawdown_series",
    "equity_curve",
    "historical_var",
    "max_drawdown",
    "profit_factor",
    "sharpe",
    "sortino",
    "summary",
    "total_return",
    "volatility",
    "win_rate",
]

__version__ = "0.1.0"
