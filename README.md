# S&P 500 Technical Screener

A Python-based screening pipeline that ingests daily and hourly OHLCV data for all S&P 500 constituents, computes a layered set of technical indicators, and surfaces potential entry candidates using a proprietary proprietary signal detection model.

Built as a personal research tool. The data pipeline, indicator stack, and screening framework are open. The core pattern-detection logic is proprietary and not included in this release.

---

## What it does

1. **Pulls the current S&P 500 universe** from Wikipedia (auto-updating constituent list)
2. **Fetches OHLCV data** via [yahooquery](https://yahooquery.dpguthrie.com/) — both daily (1 year) and hourly (60 days) timeframes
3. **Computes standard technical indicators** on each ticker:
   - RSI (14-period)
   - 50-day and 200-day Simple Moving Averages
   - Fibonacci retracement proximity (61.8% level)
   - Minervini-style Stage 2 trend filter (50MA > 200MA)
4. **Runs proprietary proprietary signal detection** across price and RSI series to generate `PriceSim` and `RSISim` signals
5. **Produces an `Entry` flag** from the divergence between those signals, weighted by a sensitivity scalar
6. **Saves per-ticker CSVs** to `stock_data/` (daily) and `stock_data_hourly/` (hourly) for downstream analysis

---

## Tech stack

| Library | Purpose |
|---|---|
| `yahooquery` | Market data ingestion |
| `pandas` / `numpy` | Data manipulation |
| `pandas_ta` | Technical indicator computation |
| `pandas.read_html` | S&P 500 constituent list |

Dependencies are auto-installed from `requirements.txt` on first run.

---

## Usage

```bash
pip install -r requirements.txt
python sp500_screener.py
```

Output CSVs are written to `stock_data/` and `stock_data_hourly/`.

---

## Requirements

```
yahooquery
pandas
numpy
pandas_ta
lxml
```

---

## Architecture

```
get_sp500_tickers()
       │
       ▼
fetch_and_save() ──► yahooquery.Ticker.history()
       │
       ▼
compute_indicators()
       ├── RSI, 50MA, 200MA          (standard TA)
       ├── fromLevel                  (Fibonacci proximity)
       ├── Minervi                    (trend filter)
       └── simulate_pattern()  ◄──── [PROPRIETARY — redacted]
               │
               ▼
          Entry signal
               │
               ▼
       CSV output per ticker
```

---

## Notes on the proprietary layer

`simulate_pattern()` detects specific ordinal rank-sequences in rolling windows across price and RSI series. The technique is derived from signal analysis research. The pattern signatures (`PATSIM_LOW`, `PATSIM_RSI`) and divergence sensitivity scalar (`RSI_DIV_SENSE`) are not included in this public release.

The rest of the pipeline is fully functional. If you swap in your own pattern detection logic, the framework will run end-to-end.

For licensing or collaboration inquiries, open an issue or reach out directly.

---

## Author

**Paul Eitel IV**
Network Engineer | Python Automation | Quantitative Screening
[GitHub](https://github.com/grafman56) · [LinkedIn](https://www.linkedin.com/in/YOUR_HANDLE_HERE)
```

---

*This project is for personal research and educational purposes. Nothing here constitutes financial advice.*
