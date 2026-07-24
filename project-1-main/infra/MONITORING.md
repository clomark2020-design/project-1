# Monitoring And Validation

## Data Quality Checks

- Duplicate symbol-date prices.
- OHLC range violations.
- Missing adjusted close after corporate actions.
- Negative or absent volume.
- Stale sector classification.
- Fundamental periods out of order.

## Audit Expectations

Each score should preserve:

- Source data snapshot date.
- Configuration version.
- Factor scores.
- Rule pass/fail flags.
- Actor or scheduled job that created the scan.

## Alert Reliability

Alert providers should record:

- Trigger payload.
- Destination.
- Provider response.
- Retry count.
- Final delivery status.
