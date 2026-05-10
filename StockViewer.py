
import plotly.graph_objs as go


class StockViewer:
    def plot_data(self):
        fig = go.Figure()
        for ticker, df in self.data_mod.items():
            fig.add_trace(go.Scatter(
                x=df['Datetime'], #.index,
                y=df['Price'],
                mode='lines',
                name=ticker
            ))

        fig.update_layout(
            title='Stock Prices',
            xaxis_title='Time',
            yaxis_title='Stock Price (USD per Share)',
            yaxis_type='linear',
            legend_title='Tickers',
            #plot_bgcolor='#222222',
            #paper_bgcolor='#222222',
            template='plotly_dark',
        )
        fig.show()
