"""Interactive financial chart builders."""
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def stock_chart(df, name, fast, slow, overlays, bt):
    fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=.035,
                        row_heights=[.52,.14,.17,.17],
                        subplot_titles=('Price', 'Volume', 'RSI (14)', 'MACD (12, 26, 9)'))
    fig.add_trace(go.Candlestick(x=df.index, open=df.Open, high=df.High,
                                 low=df.Low, close=df.Close, name='OHLC'), row=1,col=1)
    lines = {'Moving averages': [('SMA_fast',f'SMA {fast}'),('SMA_slow',f'SMA {slow}'),('EMA_20','EMA 20')],
             'Bollinger bands': [('BB_upper','Upper band'),('BB_lower','Lower band')],
             'Support / resistance': [('Support_20','Prior 20-bar low'),('Resistance_20','Prior 20-bar high')]}
    for group in overlays:
        for col, label in lines[group]:
            fig.add_trace(go.Scatter(x=df.index,y=df[col],name=label,mode='lines',line=dict(width=1.3)),row=1,col=1)
    for value, label, symbol, color in [(1,'Model entry','triangle-up','#16a34a'),(-1,'Model exit','triangle-down','#dc2626')]:
        dates = bt.index[bt.Trade==value]
        fig.add_trace(go.Scatter(x=dates,y=df.loc[dates,'Open'],name=label,mode='markers',marker=dict(symbol=symbol,color=color,size=11)),row=1,col=1)
    fig.add_trace(go.Bar(x=df.index,y=df.Volume,name='Volume',marker_color='#64748b'),row=2,col=1)
    fig.add_trace(go.Scatter(x=df.index,y=df.RSI_14,name='RSI',line=dict(color='#a78bfa')),row=3,col=1)
    for v in (30,70):
        fig.add_hline(y=v,line_dash='dot',line_color='gray',row=3,col=1)
    fig.update_yaxes(range=[0,100],row=3,col=1)
    fig.add_trace(go.Bar(x=df.index,y=df.MACD_hist,name='Histogram',marker_color='#64748b'),row=4,col=1)
    for col,label in [('MACD','MACD'),('MACD_signal','Signal line')]:
        fig.add_trace(go.Scatter(x=df.index,y=df[col],name=label),row=4,col=1)
    fig.update_layout(title=name,height=850,template='plotly_dark',hovermode='x unified',xaxis_rangeslider_visible=False,legend=dict(orientation='h',y=-.08),margin=dict(l=45,r=25,t=65,b=90))
    return fig


def equity_chart(bt):
    fig = go.Figure()
    for col,name in [('Strategy','SMA model'),('Buy_hold','Buy and hold (no fee)')]:
        fig.add_trace(go.Scatter(x=bt.index,y=bt[col]*100,name=name,mode='lines'))
    fig.update_layout(template='plotly_dark',height=350,yaxis_title='Indexed equity (start = 100)',hovermode='x unified')
    return fig
