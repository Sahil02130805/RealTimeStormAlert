#!/usr/bin/env python3
"""
Ingestion simulator for Real-Time Storm Alert Platform.

- Tails `data/sample_stream.csv` and emits messages as if they were streaming.
- Writes newline-delimited JSON (NDJSON) to `data/stream.ndjson`.
- Sleep is shortened so you can see "real time" in a few minutes.
"""
import csv, json, time, pathlib
from datetime import datetime

BASE = pathlib.Path(__file__).resolve().parents[1]
SRC = BASE / "data" / "sample_stream.csv"
SINK = BASE / "data" / "stream.ndjson"

def main():
    with open(SRC, "r") as f, open(SINK, "w") as out:
        reader = csv.DictReader(f)
        for row in reader:
            # Convert numeric fields
            for k in ["lat","lon","wind_gust_kmh","rain_rate_mmph","pressure_hpa","lightning_density_per_km2"]:
                row[k] = float(row[k])
            payload = {
                "event_ts": row["event_ts"],
                "meta": {"station_id": row["station_id"], "region": row["region"], "storm_cell_id": row["storm_cell_id"]},
                "measurements": {
                    "lat": row["lat"], "lon": row["lon"],
                    "wind_gust_kmh": row["wind_gust_kmh"],
                    "rain_rate_mmph": row["rain_rate_mmph"],
                    "pressure_hpa": row["pressure_hpa"],
                    "lightning_density_per_km2": row["lightning_density_per_km2"],
                },
                "severity_hint": row["severity_hint"]
            }
            out.write(json.dumps(payload) + "\n")
            out.flush()
            time.sleep(0.05)  # accelerate "real-time"
    print(f"Wrote NDJSON stream to {SINK}")

if __name__ == "__main__":
    main()
