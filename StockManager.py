#from YamlConfigSupport import YamlConfigSupport
from StockDatasource import StockDatasource
from StockViewer import StockViewer
from pathlib import Path
from db import InfluxDBHandler

class StockManager(StockDatasource, StockViewer):

    def __init__(self, config_path: str, tickers_path: str):
        # needed for YamlConfigSupport
        self.config_dir = Path(__file__).parent
        self.config = self.load_config(Path(config_path))
        self.tickers = self.load_config(tickers_path)
        self.db_config_path = self.config.get('db_config', 'db_config.yaml')
        self.data = {}
        self.data_mod = {}
        #  maybe
        self.init_db()
        self.root = Path(__file__).parent

    def init_db(self):
        try:
            config = self.load_config(self.db_config_path)
        except Exception:
            config = {}

        # Backward-compatible fallback for older config.yaml files.
        url = config.get('db_url', self.config.get('db_url'))
        token = config.get('db_token', self.config.get('db_token'))
        org = config.get('db_org', self.config.get('db_org'))
        bucket = config.get('db_bucket', self.config.get('db_bucket'))
        self.db = InfluxDBHandler(url, token, org, bucket)

    def run(self):
        num_ctrl = self.config.get('ctrl_do', [])
        ctrl = [c[3:] for c in num_ctrl]
        print(ctrl)
        ###
        if 'fetch' in ctrl:
            self.fetch_data()

        if 'save' in ctrl:
            self.save_datafiles()

        ###
        if 'load' in ctrl:
            self.load_datafiles()

        if 'save_mod' in ctrl:
            self.save_mod_datafiles()

        if 'store' in ctrl:
            self.store_data()

        ###
        if 'plot' in ctrl:
            self.plot_data()



if __name__ == "__main__":
    m = StockManager(config_path='config.yaml', tickers_path='tickers.yaml')
    m.run()
