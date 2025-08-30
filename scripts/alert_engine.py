#!/usr/bin/env python3
"""
Alert engine for Real-Time Storm Alert Platform.

Reads NDJSON from `data/stream.ndjson`, applies rules & scoring, and writes:
- `data/alert_log.csv`
- `data/current_alerts.csv` (latest alert per region)
Also prints console alerts to simulate push notifications.
"""
import json, csv, pathlib, time, math
from datetime import datetime

BASE = pathlib.Path(__file__).resolve().parents[1]
SRC = BASE / "data" / "stream.ndjson"
ALERT_LOG = BASE / "data" / "alert_log.csv"
CURRENT = BASE / "data" / "current_alerts.csv"

# configurable thresholds
THRESHOLDS = {
    "wind_gust_kmh": {"watch": 70, "warning": 95},
    "rain_rate_mmph": {"watch": 30, "warning": 50},
    "pressure_hpa": {"watch": 980, "warning": 965},  # lower is worse
    "lightning_density_per_km2": {"watch": 1.2, "warning": 2.0},
}

def score_event(m):
    # Higher score = worse conditions
    score = 0.0
    score += max(0, (m["wind_gust_kmh"] - THRESHOLDS["wind_gust_kmh"]["watch"])) * 0.5
    score += max(0, (m["rain_rate_mmph"] - THRESHOLDS["rain_rate_mmph"]["watch"])) * 0.4
    score += max(0, (THRESHOLDS["pressure_hpa"]["watch"] - m["pressure_hpa"])) * 0.6
    score += max(0, (m["lightning_density_per_km2"] - THRESHOLDS["lightning_density_per_km2"]["watch"])) * 5.0
    return round(score, 2)

def classify(m):
    # Determine alert level from thresholds
    warn = (
        m["wind_gust_kmh"] > THRESHOLDS["wind_gust_kmh"]["warning"] or
        m["rain_rate_mmph"] > THRESHOLDS["rain_rate_mmph"]["warning"] or
        m["pressure_hpa"] < THRESHOLDS["pressure_hpa"]["warning"] or
        m["lightning_density_per_km2"] > THRESHOLDS["lightning_density_per_km2"]["warning"]
    )
    if warn: return "WARNING"
    watch = (
        m["wind_gust_kmh"] > THRESHOLDS["wind_gust_kmh"]["watch"] or
        m["rain_rate_mmph"] > THRESHOLDS["rain_rate_mmph"]["watch"] or
        m["pressure_hpa"] < THRESHOLDS["pressure_hpa"]["watch"] or
        m["lightning_density_per_km2"] > THRESHOLDS["lightning_density_per_km2"]["watch"]
    )
    return "WATCH" if watch else "NORMAL"

def main():
    # init CSVs
    if not ALERT_LOG.exists():
        with open(ALERT_LOG, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["event_ts","region","station_id","storm_cell_id","alert_level","score",
                             "wind_gust_kmh","rain_rate_mmph","pressure_hpa","lightning_density_per_km2","lat","lon"])
    with open(CURRENT, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["region","last_event_ts","alert_level","score"])

    last_per_region = {}

    with open(SRC, "r") as stream, open(ALERT_LOG, "a", newline="") as log:
        log_writer = csv.writer(log)
        for line in stream:
            e = json.loads(line)
            m = e["measurements"]
            level = classify(m)
            score = score_event(m)
            region = e["meta"]["region"]
            row = [
                e["event_ts"], region, e["meta"]["station_id"], e["meta"]["storm_cell_id"],
                level, score, m["wind_gust_kmh"], m["rain_rate_mmph"], m["pressure_hpa"],
                m["lightning_density_per_km2"], m["lat"], m["lon"]
            ]
            log_writer.writerow(row)
            log.flush()

            prev = last_per_region.get(region, {"alert_level":"NORMAL","score":0})
            if level != prev["alert_level"] or score != prev["score"]:
                print(f"[{e['event_ts']}] {region} -> {level} (score {score})")
            last_per_region[region] = {"last_event_ts": e["event_ts"], "alert_level": level, "score": score}

            # refresh current alerts file
            with open(CURRENT, "w", newline="") as cur:
                writer = csv.writer(cur)
                writer.writerow(["region","last_event_ts","alert_level","score"])
                for r, v in sorted(last_per_region.items()):
                    writer.writerow([r, v["last_event_ts"], v["alert_level"], v["score"]])
            time.sleep(0.02)

if __name__ == "__main__":
    main()
