"""Performance metrics for return series, implemented with the standard library only."""

from __future__ import annotations

import math
from statistics import mean, stdev
from typing import List, Sequence


def _check(returns: Sequence[float]) -> List[float]:
    values = [float(value) for value in returns]
    if not values:
        raise ValueError("returns must not be empty")
    if any(value <= -1.0 for value in values):
        raise ValueError("a period return of -100% or worse is not a valid simple return")
    return values


def equity_curve(returns: Sequence[float], initial: float = 1.0) -> List[float]:
    """Compounded equity path starting at ``initial``."""
    values = _check(returns)
    curve = [float(initial)]
    for value in values:
        curve.append(curve[-1] * (1.0 + value))
    return curve


def total_return(returns: Sequence[float]) -> float:
    """Cumulative return of the whole series."""
    curve = equity_curve(returns)
    return curve[-1] / curve[0] - 1.0


def cagr(returns: Sequence[float], periods_per_year: int = 252) -> float:
    """Compound annual growth rate, annualising by the number of periods."""
    values = _check(returns)
    if periods_per_year <= 0:
        raise ValueError("periods_per_year must be positive")
    growth = 1.0 + total_return(values)
    years = len(values) / periods_per_year
    if growth <= 0.0:
        raise ValueError("total return <= -100% has no real CAGR")
    return growth ** (1.0 / years) - 1.0


def volatility(returns: Sequence[float], periods_per_year: int = 252) -> float:
    """Annualised standard deviation of period returns."""
    values = _check(returns)
    if len(values) < 2:
        raise ValueError("volatility needs at least two returns")
    return stdev(values) * math.sqrt(periods_per_year)


def sharpe(returns: Sequence[float], risk_free: float = 0.0, periods_per_year: int = 252) -> float:
    """Annualised Sharpe ratio; ``risk_free`` is an annual rate."""
    values = _check(returns)
    if len(values) < 2:
        raise ValueError("sharpe needs at least two returns")
    excess = [value - risk_free / periods_per_year for value in values]
    sigma = stdev(excess)
    if sigma == 0.0:
        raise ValueError("sharpe is undefined for zero volatility")
    return mean(excess) / sigma * math.sqrt(periods_per_year)


def sortino(returns: Sequence[float], risk_free: float = 0.0, periods_per_year: int = 252) -> float:
    """Annualised Sortino ratio: downside deviation replaces total volatility."""
    values = _check(returns)
    threshold = risk_free / periods_per_year
    excess = [value - threshold for value in values]
    downside = [min(value, 0.0) for value in excess]
    downside_deviation = math.sqrt(sum(value * value for value in downside) / len(values))
    if downside_deviation == 0.0:
        raise ValueError("sortino is undefined without downside returns")
    return mean(excess) / downside_deviation * math.sqrt(periods_per_year)


def drawdown_series(returns: Sequence[float]) -> List[float]:
    """Drawdown at each point, as a positive fraction below the running peak."""
    curve = equity_curve(returns)
    peak = curve[0]
    result = [0.0]
    for value in curve[1:]:
        peak = max(peak, value)
        result.append(1.0 - value / peak)
    return result


def max_drawdown(returns: Sequence[float]) -> float:
    """Largest peak-to-trough loss, as a positive fraction."""
    return max(drawdown_series(returns))


def calmar(returns: Sequence[float], periods_per_year: int = 252) -> float:
    """CAGR divided by the absolute max drawdown."""
    mdd = max_drawdown(returns)
    if mdd == 0.0:
        raise ValueError("calmar is undefined without drawdown")
    return cagr(returns, periods_per_year) / mdd


def win_rate(returns: Sequence[float]) -> float:
    """Share of periods with a strictly positive return."""
    values = _check(returns)
    return sum(1 for value in values if value > 0.0) / len(values)


def profit_factor(returns: Sequence[float]) -> float:
    """Gross gains divided by gross losses; infinite when there are no losses."""
    values = _check(returns)
    gains = sum(value for value in values if value > 0.0)
    losses = -sum(value for value in values if value < 0.0)
    if losses == 0.0:
        return math.inf if gains > 0.0 else 0.0
    return gains / losses


def historical_var(returns: Sequence[float], level: float = 0.05) -> float:
    """Historical Value-at-Risk: the ``level`` quantile, as a negative return."""
    values = sorted(_check(returns))
    if not 0.0 < level < 1.0:
        raise ValueError("level must be in (0, 1)")
    position = level * (len(values) - 1)
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return values[int(position)]
    weight = position - lower
    return values[lower] * (1.0 - weight) + values[upper] * weight


def summary(returns: Sequence[float], periods_per_year: int = 252, risk_free: float = 0.0) -> dict:
    """All eleven metrics in one dict; undefined ratios become None."""
    values = _check(returns)
    result = {
        "total_return": total_return(values),
        "cagr": None,
        "volatility": volatility(values, periods_per_year) if len(values) > 1 else None,
        "sharpe": None,
        "sortino": None,
        "max_drawdown": max_drawdown(values),
        "calmar": None,
        "win_rate": win_rate(values),
        "profit_factor": profit_factor(values),
        "historical_var": historical_var(values),
        "periods": len(values),
    }
    for key, func in (
        ("cagr", lambda: cagr(values, periods_per_year)),
        ("sharpe", lambda: sharpe(values, risk_free, periods_per_year)),
        ("sortino", lambda: sortino(values, risk_free, periods_per_year)),
        ("calmar", lambda: calmar(values, periods_per_year)),
    ):
        try:
            result[key] = func()
        except ValueError:
            result[key] = None
    return result
