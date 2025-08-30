# Real-Time Storm Alert Platform (Mini Project)

This repository simulates an end-to-end **Real-Time Storm Alert Platform**: from data capture to visualization.

## Contents
- `data/sample_stream.csv` — synthetic weather observations.
- `scripts/ingest_simulator.py` — converts CSV into NDJSON stream (`data/stream.ndjson`).
- `scripts/alert_engine.py` — reads the stream and produces alerts (`data/alert_log.csv`, `data/current_alerts.csv`).
- `powerbi/` — guidance to build a Power BI report on top of the CSV outputs.

## Quickstart
```bash
# 1) Create NDJSON stream
python scripts/ingest_simulator.py

# 2) Run alert engine (in a second terminal or after step 1)
python scripts/alert_engine.py
```

The engine prints alert transitions to the console and updates CSV outputs continuously.

## Power BI Integration
1. Open **Power BI Desktop** → *Get Data* → *Text/CSV* → select `data/alert_log.csv` and `data/current_alerts.csv`.
2. Set **Data category** for `lat` and `lon` columns to *Latitude* / *Longitude*.
3. Build visuals:
   - Card: *Active WARNING regions (count)*.
   - Clustered column: *Top regions by max score (last 6 hours)*.
   - Line chart: *Score over time* for a selected region.
   - Map: *Current alerts by region* (use lat/lon).
4. Refresh to see updates (or enable *Auto page refresh* with a 1–5 sec interval).

## Architecture (Simulated)
- **Capture**: Weather stations / satellites / lightning networks (simulated by CSV).
- **Ingest**: API/Kafka → here we write NDJSON to file.
- **Process**: Rule-based alerting & scoring (Python).
- **Store**: CSVs (could be Delta Lake / Parquet in a real setup).
- **Serve/Visualize**: Power BI / web dashboard.

## Extensibility
- Replace simulator with real APIs (OpenWeatherMap, NOAA, IMD) via scheduled pulls or webhooks.
- Use Kafka + Spark/Flink for scalable streaming.
- Persist to a lakehouse (Databricks, BigQuery, Snowflake) with partitioned Parquet.
- Trigger SMS/Push via Twilio/FCM when level escalates to WARNING.
