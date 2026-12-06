"""Pure, testable stock-chart analytics. No network or UI dependencies."""
import numpy as np
import pandas as pd

OHLCV = ['Open', 'High', 'Low', 'Close', 'Volume']


def normalize(frame):
    """Validate a single-symbol daily OHLCV frame with a date index or column."""
    df = frame.copy()
    if isinstance(df.columns, pd.MultiIndex):
        levels = [i for i in range(df.columns.nlevels)
                  if set(OHLCV).issubset(set(df.columns.get_level_values(i)))]
        if len(levels) != 1:
            raise ValueError('Expected OHLCV for one symbol.')
        df.columns = df.columns.get_level_values(levels[0])
    df.columns = [str(c).strip().title() for c in df.columns]
    if df.columns.duplicated().any():
        raise ValueError('Duplicate columns or multiple tickers; use one symbol at a time.')
    if 'Date' in df.columns:
        df = df.set_index('Date')
    if not isinstance(df.index, pd.DatetimeIndex) and pd.api.types.is_numeric_dtype(df.index):
        raise ValueError('Include a Date column.')
    df.index = pd.to_datetime(df.index, errors='raise')
    if df.index.isna().any() or df.index.duplicated().any():
        raise ValueError('Dates must be valid and unique.')
    if not set(OHLCV).issubset(df.columns):
        raise ValueError('Required columns: Date, Open, High, Low, Close, Volume.')
    df = df[OHLCV].apply(pd.to_numeric, errors='coerce').sort_index()
    if df.empty or not np.isfinite(df.to_numpy()).all():
        raise ValueError('No data or missing/non-numeric values. Check the input.')
    if (df[OHLCV[:4]] <= 0).any().any() or (df.Volume < 0).any():
        raise ValueError('Prices must be positive and volume nonnegative.')
    if ((df.High < df[['Open', 'Close', 'Low']].max(axis=1)) |
        (df.Low > df[['Open', 'Close', 'High']].min(axis=1))).any():
        raise ValueError('High/low prices are inconsistent.')
    df.index.name = 'Date'
    return df


def wilder_rsi(close, period=14):
    delta = close.diff()
    gain, loss = delta.clip(lower=0), -delta.clip(upper=0)
    def smooth(series):
        result = pd.Series(np.nan, index=series.index, dtype=float)
        if len(series) > period:
            result.iloc[period] = series.iloc[1:period+1].mean()
            for i in range(period+1, len(series)):
                result.iloc[i] = (result.iloc[i-1]*(period-1)+series.iloc[i])/period
        return result
    g, l = smooth(gain), smooth(loss)
    rsi = 100 - 100/(1+g/l)
    return rsi.mask((g == 0) & (l == 0), 50).mask((g > 0) & (l == 0), 100)


def indicators(frame, fast=20, slow=50):
    if not 2 <= fast < slow:
        raise ValueError('Require 2 <= fast < slow.')
    df = normalize(frame)
    c = df.Close
    df['SMA_fast'] = c.rolling(fast).mean()
    df['SMA_slow'] = c.rolling(slow).mean()
    df['EMA_20'] = c.ewm(span=20, adjust=False, min_periods=20).mean()
    df['RSI_14'] = wilder_rsi(c)
    df['MACD'] = c.ewm(span=12, adjust=False, min_periods=12).mean() - c.ewm(span=26, adjust=False, min_periods=26).mean()
    df['MACD_signal'] = df.MACD.ewm(span=9, adjust=False, min_periods=9).mean()
    df['MACD_hist'] = df.MACD - df.MACD_signal
    mid, sd = c.rolling(20).mean(), c.rolling(20).std(ddof=0)
    df['BB_upper'], df['BB_lower'] = mid+2*sd, mid-2*sd
    df['Support_20'] = df.Low.rolling(20).min().shift(1)
    df['Resistance_20'] = df.High.rolling(20).max().shift(1)
    df['Volatility_20'] = c.pct_change().rolling(20).std()*np.sqrt(252)
    df['Signal'] = (df.SMA_fast > df.SMA_slow).astype(int)
    return df


def backtest(df, fee_bps=10):
    """Long/cash SMA model, signal at close, position changed at next open.

    Mark to market at opens. Each position change costs fee_bps of equity.
    The open-to-open return uses the PREVIOUS open's position. No shorts,
    leverage, cash interest, taxes or forced final liquidation.
    """
    if not 0 <= fee_bps < 10000:
        raise ValueError('Cost must be between 0 and 10000 bps (exclusive).')
    if df.empty:
        raise ValueError('Empty backtest input.')
    out = pd.DataFrame(index=df.index)
    out['Position'] = df.Signal.shift(1, fill_value=0).astype(int)
    out['Trade'] = out.Position.diff().fillna(out.Position).astype(int)
    market = df.Open.pct_change().fillna(0)
    old_position = out.Position.shift(1, fill_value=0)
    gross = 1 + old_position * market
    costs = out.Trade.abs() * fee_bps / 10000
    out['Strategy'] = (gross * (1-costs)).cumprod()
    out['Buy_hold'] = df.Open / df.Open.iloc[0]
    out['Drawdown'] = out.Strategy / out.Strategy.cummax() - 1
    return out


def metrics(equity):
    returns = equity.pct_change().dropna()
    sd = returns.std()
    sharpe = returns.mean()/sd*np.sqrt(252) if len(returns)>1 and sd>0 else np.nan
    return {'return': equity.iloc[-1]/equity.iloc[0]-1,
            'drawdown': (equity/equity.cummax()-1).min(),
            'sharpe': sharpe}


def demo_data(n=350):
    """Reproducible fictional prices, not real investment data."""
    rng = np.random.default_rng(42)
    close = 100*np.exp(np.cumsum(rng.normal(.0005, .018, n)))
    op = np.r_[100, close[:-1]]*np.exp(rng.normal(0, .005, n))
    high = np.maximum(op, close)*(1+rng.uniform(0,.015,n))
    low = np.minimum(op, close)*(1-rng.uniform(0,.015,n))
    return pd.DataFrame(dict(Open=op, High=high, Low=low, Close=close,
                             Volume=rng.integers(500000,5000000,n)),
                        index=pd.bdate_range('2024-01-02', periods=n, name='Date'))
