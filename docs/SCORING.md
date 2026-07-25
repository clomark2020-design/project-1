# Scoring And Replay

Every scan is reproducible for an `as_of` date. The scoring model is a weighted composite:

```text
composite =
  rs_score_percent * 0.35 +
  trend_template_score * 0.25 +
  vcp_score * 0.25 +
  fundamental_score * 0.15
```

## Relative Strength

The RS engine computes weighted returns over 3M, 6M, and 12M windows:

- 3M return: 50%.
- 6M return: 30%.
- 12M return: 20%.

The weighted return is converted into a universe percentile and mapped to a 1-99 score.

## Trend Template

The trend template checks:

- Minimum price.
- Minimum 50-day average volume.
- Close above 50, 150, and 200-day moving averages.
- 50-day average above 150-day average.
- 150-day average above 200-day average.
- 200-day average rising.
- Price at least 30% above 52-week low.
- Price within 25% of 52-week high.

All thresholds are configurable.

## VCP Detection

The VCP detector scans the latest base window for:

- Multiple contractions.
- Contractions tightening over time.
- A valid pivot from recent highs.
- Recent volume below longer baseline volume.

The detector returns notes for failed conditions so analysts can audit borderline setups.
