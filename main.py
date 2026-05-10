# main.py
#from StockDatasource import StockDatasource
from StockManager import StockManager

if __name__ == "__main__":
    """
    
    data_handler = StockDatasource(config_path='config.yaml', tickers_path='tickers.yaml')
    if data_handler.config.get('SDs', 0):
        # Daten laden oder herunterladen
        data_handler.load_datafiles()
        # Daten in die Datenbank speichern
        data_handler.store_data()
    """

    ### 
    m = StockManager('config.yaml', 'tickers.yaml')
    m.run()

