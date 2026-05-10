# AGENTS.md – Stock Pipeline Project

## Architecture Overview

`StockManager` is the central orchestrator via **multiple inheritance**:
```python
class StockManager(StockDatasource, StockViewer): ...
```
- `StockDatasource` – data fetching, CSV I/O, InfluxDB writes (inherits `YamlConfigSupport`)
- `StockViewer` – Plotly visualization (consumes `self.data_mod`)
- `StockManager` – wires both, initialises DB, executes pipeline steps

`stockview.py` is a **standalone script** (not class-based) for quick interactive candlestick exploration – not part of the class hierarchy.

## Pipeline Control via `config.yaml`

The pipeline steps are enabled by entries in `ctrl_do`. Each entry carries a numeric prefix that is **stripped at runtime** (`c[3:]`):
```yaml
ctrl_do:
  - 00_fetch      # → 'fetch'
  - 10_save       # → 'save'
  - 20_load       # → 'load'
  - 30_save_mod   # → 'save_mod'
  - 50_plot       # → 'plot'
  # 40_store      # → 'store' (InfluxDB write – omit to skip)
```
Add/remove/comment entries to enable or disable pipeline stages. The numeric order is for human readability only; execution follows the `if 'x' in ctrl` chain in `StockManager.run()`.

## Data Flow

```
yfinance API
    ↓ fetch_data()        → self.data[ticker] = DataFrame (multi-index)
    ↓ save_datafiles()    → csv/<TICKER>.csv
    ↓ load_datafiles()    → self.data[ticker] (re-read from CSV)
    ↓ save_mod_datafiles()→ prepare_data() → csv/<TICKER>_mod.csv + self.data_mod
    ↓ store_data()        → InfluxDB (measurement = ticker, field = 'value'/Close)
    ↓ plot_data()         → Plotly dark-theme line chart from self.data_mod
```

`prepare_data()` flattens the yfinance multi-index DataFrame:
- Keeps only `Close` and `Price` columns
- Renames them to `Price` and `Datetime`
- Filters out header-artefact rows

## Ticker Configuration (`tickers.yaml`)

Three lookup modes (combinable):
```yaml
tickers:   # direct Yahoo Finance symbols
  - "OPTI"
tnames:    # fuzzy name lookup via yfinance.Lookup
  - "Exail"
isin:      # ISIN → symbol via investpy (Germany default)
  - FR0000062671
```

## External Library: `yldpipe`

`StockDatasource` manipulates `sys.path` to load `YamlConfigSupport` from the sibling library:
```python
libpath = Path(__file__).parent.parent.joinpath('yldpipe', 'yldpipe')
sys.path.append(str(libpath))
from YamlConfigSupport import YamlConfigSupport
```
The local `_YamlConfigSupport.py` (prefixed with `_`) is an **unused stub**. The real implementation lives in `yldpipe/config_loader.py` (`ConfigLoader` class with `load_config`, `load_config_file`, etc.).

## InfluxDB Integration db.py`)

- Connection config lives in `db_config.yaml` (`db_url`, `db_token`, `db_org`, `db_bucket`); `config.yaml` points to it via `db_config`
- `test_db.py` is a manual integration test script (not pytest); respects env vars:
  `INFLUXDB_URL`, `INFLUXDB_TOKEN`, `INFLUXDB_ORG`, `INFLUXDB_BUCKET`
- Each ticker symbol becomes the **measurement name**; the only field written is `value` (= `Close` price)

## Running the Project

```bash
# Full pipeline (controlled by ctrl_do in config.yaml)
python main.py

# Quick standalone candlestick chart
python stockview.py

# Manual InfluxDB connectivity test
python test_db.py
```

## Key Files

| File | Role |
|---|---|
| `config.yaml` | Pipeline control, source/fetch settings, pointer to DB config |
| `db_config.yaml` | InfluxDB URL/token/org/bucket |
| `tickers.yaml` | Ticker symbols / names / ISINs to process |
| `StockManager.py` | Orchestrator (multiple inheritance hub) |
| `StockDatasource.py` | Data fetch, CSV I/O, DB write, sys.path patch |
| `StockViewer.py` | Plotly line-chart rendering |
| `db.py` | InfluxDB client wrapper |
| `csv/` | Raw (`<TICKER>.csv`) and prepared (`<TICKER>_mod.csv`) data |
| `yldpipe/config_loader.py` | Full `YamlConfigSupport` / `ConfigLoader` base class |

