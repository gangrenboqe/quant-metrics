import math

import pytest

import quantmetrics as qm


def test_equity_curve_and_total_return():
    curve = qm.equity_curve([0.10, -0.10])
    assert len(curve) == 3
    assert math.isclose(curve[1], 1.10)
    assert math.isclose(curve[2], 0.99)
    assert math.isclose(qm.total_return([0.10, -0.10]), -0.01)


def test_max_drawdown_and_series():
    series = qm.drawdown_series([0.10, -0.10])
    assert math.isclose(series[1], 0.0)
    assert math.isclose(series[2], 1.0 - 0.99 / 1.10)
    assert math.isclose(qm.max_drawdown([0.10, -0.10]), 1.0 - 0.99 / 1.10)


def test_win_rate_and_profit_factor():
    assert math.isclose(qm.win_rate([0.10, -0.10, 0.20]), 2.0 / 3.0)
    assert math.isclose(qm.profit_factor([0.10, -0.05, 0.20]), 6.0)
    assert qm.profit_factor([0.10, 0.20]) == math.inf
    assert qm.profit_factor([-0.10]) == 0.0


def test_historical_var_interpolates():
    assert math.isclose(qm.historical_var([-0.10, -0.05, 0.0, 0.05, 0.10], 0.05), -0.09)
    assert math.isclose(qm.historical_var([-0.10, -0.05, 0.0, 0.05, 0.10], 0.50), 0.0)


def test_cagr_and_volatility():
    assert math.isclose(qm.cagr([0.10], periods_per_year=1), 0.10)
    assert math.isclose(qm.volatility([0.01, -0.01], periods_per_year=1), 0.014142135623730951)


def test_sharpe_and_sortino():
    values = [0.10, -0.10, 0.10, -0.10]
    assert qm.sharpe(values) == pytest.approx(0.0, abs=1e-12)
    assert qm.sortino(values) == pytest.approx(0.0, abs=1e-12)
    with pytest.raises(ValueError):
        qm.sharpe([0.01, 0.01])


def test_calmar():
    with pytest.raises(ValueError):
        qm.calmar([0.01, 0.02])
    value = qm.calmar([0.10, -0.10], periods_per_year=2)
    assert math.isfinite(value)


def test_summary_has_all_metrics():
    result = qm.summary([0.01, -0.02, 0.03, 0.005])
    expected = {
        "total_return", "cagr", "volatility", "sharpe", "sortino",
        "max_drawdown", "calmar", "win_rate", "profit_factor", "historical_var", "periods",
    }
    assert expected <= set(result)
    assert result["periods"] == 4


def test_invalid_inputs_raise():
    for call in (
        lambda: qm.total_return([]),
        lambda: qm.total_return([-1.0]),
        lambda: qm.volatility([0.01]),
        lambda: qm.historical_var([0.01], 1.0),
        lambda: qm.summary([]),
    ):
        with pytest.raises(ValueError):
            call()
