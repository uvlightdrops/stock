import yfinance
from pathlib  import Path
import sys

libpath = Path(__file__).parent.parent.joinpath('yldpipe', 'yldpipe')
print(libpath)
sys.path.append(str(libpath))

from YamlConfigSupport import YamlConfigSupport
from yfinance import download
import pandas as pd
#import numpy as np
import investpy
from pprint import pprint


def get_ticker_from_isin(isin):
    # Use investpy to find the stock by ISIN
    try:
        # This will return a DataFrame with the stock information
        df = investpy.get_stocks(country='Germany')  # Change country as needed
        stock_info = df[df['isin'] == isin]

        if not stock_info.empty:
            return stock_info.iloc[0]['symbol']  # Return the ticker symbol
        else:
            print("Ticker not found for the given ISIN.")
            return None
    except Exception as e:
        print(f"Error occurred: {e}")
        return None


class StockDatasource(YamlConfigSupport):
    def __init__(self, config_path: str, tickers_path: str):
        config = self.load_config(config_path)
        self.config = config
        self.tickers = self.load_yaml(tickers_path)
        self.data = {}


    def fetch_data(self):
        interval = self.config.get('interval', '60m')
        period = self.config.get('period', '1mo')
        for ticker in self.tickers.get('tickers', []):
            self.data[ticker] = download(tickers=ticker, period=period, interval=interval)
        for name in self.tickers.get('tnames', []):
            ticker = yfinance.Lookup(name).stock
        for item in self.tickers.get('isin', []):
            ticker = get_ticker_from_isin(item)
            print(ticker)
            if ticker is None:
                print("NOT FOUND: " + item)
                continue
            if ticker not in self.data:
                self.data[ticker] = download(tickers=ticker, period=period, interval=interval)

    def prepare_data(self, data):
        #df = pd.DataFrame()
        for t, d in data.items():
            print(t)
            #pprint(d)
        data = data[['Close', 'Price']]
        data = data[~data['Price'].isin(['Datetime','Ticker']) ]
        data = data.rename(columns={'Close':'Price', 'Price':'Datetime'} )
        pprint(data)
        return data

    def save_datafiles(self):
        for ticker in self.tickers.get('tickers', []):
            fn = self.root.joinpath('csv', ticker)
            fn = fn.with_suffix('.csv')
            print("save datafile: " + str(fn))
            df = self.data.get(ticker, pd.DataFrame())
            print(df)
            df.to_csv(fn)

    def load_datafiles(self):
        for ticker in self.tickers.get('tickers', []):
            fn = self.root.joinpath('csv', ticker)
            fn = fn.with_suffix('.csv')
            self.data[ticker] = pd.read_csv(fn)

    def save_mod_datafiles(self):
        for ticker in self.tickers.get('tickers', []):
            fn = self.root.joinpath('csv', ticker+'_mod')
            fn = fn.with_suffix('.csv')
            print("save datafile mod: " + str(fn))
            df = self.data.get(ticker, pd.DataFrame())
            df_prep = self.prepare_data(df)
            self.data_mod[ticker] = df_prep
            df_prep.to_csv(fn, index=False)

    def store_data(self):
        # for ticker in self.tickers.get('tickers', []):
        tags = {}
        for ticker, df in self.data.items():
            print(df)
            msmt = ticker
            d = df  # ['Close']
            for row in d.itertuples():
                #print(row)
                fields = {'value': row.Close}
                try:
                    self.db.write_data(msmt, tags, fields)
                    print(row.Index)
                except:
                    print(fields)


