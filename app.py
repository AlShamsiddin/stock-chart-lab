"""Run with: python -m streamlit run app.py"""
import re
import pandas as pd
import streamlit as st
from analysis import normalize, indicators, backtest, metrics, demo_data
from charts import stock_chart, equity_chart

st.set_page_config(page_title='Stock Chart Lab',page_icon='📈',layout='wide')
st.title('Stock Chart Lab')
st.caption('Open-source technical analysis · Daily bars · Research and education only')

@st.cache_data(ttl=900, show_spinner=False)
def download(symbol, period):
    import yfinance as yf
    raw = yf.download(symbol, period=period, interval='1d', auto_adjust=True,
                      multi_level_index=False, progress=False, threads=False, timeout=15)
    if raw is None or raw.empty:
        raise ValueError('No prices returned. Check the ticker or try again later.')
    return normalize(raw)

with st.sidebar:
    st.header('Data & model')
    source = st.radio('Data source',['Offline demo','Yahoo Finance (personal use)','Upload CSV'])
    if source.startswith('Yahoo'):
        symbol = st.text_input('Ticker (e.g. AAPL, NVDA, MSFT, V, COST, GOOG)', 'AAPL').strip().upper()
        period = st.selectbox('History',['6mo','1y','2y','5y'],index=1)
        st.caption('Daily adjusted prices; may be delayed or incomplete. No real-time guarantee. Provider terms apply.')
    elif source=='Upload CSV':
        upload = st.file_uploader('Daily OHLCV CSV',type=['csv'])
        st.caption('Columns: Date, Open, High, Low, Close, Volume. Use consistently adjusted prices.')
    fast = st.number_input('Fast SMA',min_value=2,max_value=199,value=20,step=1)
    slow = st.number_input('Slow SMA',min_value=3,max_value=250,value=50,step=1)
    fee = st.number_input('Trading cost per side (bps)',min_value=0.0,max_value=200.0,value=10.0,step=1.0)
    overlays = st.multiselect('Price overlays',['Moving averages','Bollinger bands','Support / resistance'],default=['Moving averages'])

try:
    if source=='Offline demo':
        raw, name = demo_data(), 'DEMO — fictional prices'
        st.info('Offline demo uses synthetic data, not an actual stock.')
    elif source.startswith('Yahoo'):
        if not re.fullmatch(r'[A-Z0-9.^=\-]{1,24}',symbol):
            raise ValueError('Enter one valid ticker symbol.')
        with st.spinner('Fetching daily history…'):
            raw = download(symbol,period)
        name = symbol+' — adjusted daily history'
    else:
        if upload is None:
            st.info('Upload a CSV to begin. You can generate a sample using the offline demo download.')
            st.stop()
        raw, name = normalize(pd.read_csv(upload)), 'Uploaded daily prices'
    df = indicators(raw,fast,slow)
    if len(df) <= slow:
        raise ValueError('Not enough data for the selected slow SMA. Use more history or a shorter SMA.')
    bt = backtest(df,fee)
except Exception as exc:
    st.error(f'Unable to analyze data: {exc}')
    st.stop()

last = df.iloc[-1]
change = df.Close.pct_change().iloc[-1]
cols = st.columns(4)
cols[0].metric('Latest close (local currency)',f'{last.Close:,.2f}',f'{change:.2%}')
cols[1].metric('RSI (14)',f'{last.RSI_14:.1f}')
cols[2].metric('SMA relationship','Fast above slow' if last.Signal else 'Fast at/below slow')
cols[3].metric('20-day annualized volatility',f'{last.Volatility_20:.1%}' if pd.notna(last.Volatility_20) else 'N/A')
st.caption(f'Last available bar: {df.index[-1]:%Y-%m-%d}. Latest bar may be unfinished. SMA state is descriptive, not a recommendation.')
st.plotly_chart(stock_chart(df,name,fast,slow,overlays,bt),use_container_width=True)

st.subheader('Historical strategy simulation')
st.caption('Long/cash moving-average model. A close-based signal is executed at the next available open. Equity is marked at opens, including estimated transaction costs. Buy-and-hold has no fee. No future performance is implied.')
m, b = metrics(bt.Strategy), metrics(bt.Buy_hold)
a,c,d,e = st.columns(4)
a.metric('Model return',f'{m["return"]:.2%}')
c.metric('Buy & hold return',f'{b["return"]:.2%}')
d.metric('Model max drawdown',f'{m["drawdown"]:.2%}')
e.metric('Model Sharpe (RF = 0)',f'{m["sharpe"]:.2f}' if pd.notna(m['sharpe']) else 'N/A')
st.plotly_chart(equity_chart(bt),use_container_width=True)
st.caption(f'Entries: {(bt.Trade==1).sum()} · Exits: {(bt.Trade==-1).sum()} · No forced liquidation at the final bar. Warm-up is included in both return series.')
with st.expander('How to read the indicators'):
    st.markdown('**SMA / EMA:** smooth past prices. **RSI:** momentum from 0 to 100; 30 and 70 are common reference levels, not automatic trades. **MACD:** difference between fast and slow EMAs. **Bollinger bands:** 20-day mean ± two population standard deviations. **Support / resistance:** prior 20-bar low/high, not predicted reversal levels.')
with st.expander('View data and export'):
    st.dataframe(df.join(bt.add_prefix('BT_')).tail(30),use_container_width=True)
    if source.startswith('Yahoo'):
        st.caption('Export disabled for Yahoo Finance data in this app. Review provider data-use and redistribution terms.')
    else:
        st.download_button('Download OHLCV CSV',raw.to_csv().encode(),'ohlcv.csv','text/csv')
        st.download_button('Download indicators and backtest CSV',df.join(bt.add_prefix('BT_')).to_csv().encode(),'analysis.csv','text/csv')
st.caption('Educational research tool. Not investment advice. No broker connection, automatic trading, or guaranteed signals.')
