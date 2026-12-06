import numpy as np
import pandas as pd
import pytest
from analysis import demo_data, indicators, backtest, normalize, wilder_rsi, metrics
from charts import stock_chart, equity_chart


def test_rsi_extremes():
    assert wilder_rsi(pd.Series(np.arange(30.))).iloc[-1] == 100
    assert wilder_rsi(pd.Series(-np.arange(30.))).iloc[-1] == 0
    assert wilder_rsi(pd.Series(np.ones(30))).iloc[-1] == 50
    assert wilder_rsi(pd.Series(np.arange(30.))).iloc[:14].isna().all()


def test_indicators_and_no_future_data():
    raw = demo_data()
    full = indicators(raw)
    part = indicators(raw.iloc[:100])
    pd.testing.assert_frame_equal(full.iloc[:100],part)
    assert full.SMA_slow.iloc[:49].isna().all()
    assert full.Support_20.iloc[20] == raw.Low.iloc[:20].min()


def test_execution_and_costs():
    df = pd.DataFrame({'Open':[100,110,121,100,90], 'Signal':[1,1,0,0,0]})
    result = backtest(df,100)
    assert result.Position.tolist() == [0,1,1,0,0]
    assert result.Trade.tolist() == [0,1,0,-1,0]
    np.testing.assert_allclose(result.Strategy,[1,.99,.99*1.1,.99*1.1*100/121*.99,.99*1.1*100/121*.99])
    assert metrics(result.Strategy)['drawdown'] < 0


def test_bad_input():
    with pytest.raises(ValueError): normalize(pd.DataFrame({'Close':[1]}))
    raw = demo_data()
    raw.iloc[0,0] = -1
    with pytest.raises(ValueError): normalize(raw)
    with pytest.raises(ValueError): indicators(demo_data(),50,20)


def test_csv_and_multilevel():
    raw = demo_data()
    df = normalize(raw.reset_index())
    pd.testing.assert_frame_equal(raw,df,check_freq=False)
    multi = raw.copy()
    multi.columns = pd.MultiIndex.from_product([raw.columns,['TEST']])
    pd.testing.assert_frame_equal(normalize(multi),raw)


def test_charts():
    df = indicators(demo_data())
    bt = backtest(df)
    assert len(stock_chart(df,'Test',20,50,['Moving averages','Bollinger bands','Support / resistance'],bt).data)>10
    assert len(equity_chart(bt).data)==2
