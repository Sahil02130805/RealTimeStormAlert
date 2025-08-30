# Power BI Quick Guide
- Load `data/alert_log.csv` and `data/current_alerts.csv`.
- Create measures:
    - ActiveWarnings = CALCULATE(DISTINCTCOUNT(alert_log[region]), FILTER(alert_log, alert_log[alert_level] = "WARNING"))
    - MaxScore = MAX(alert_log[score])
- Build visuals as described in repository README.
