import unittest
from datetime import date, timedelta

from app.data.fixtures import sample_fundamentals, sample_prices, sample_symbols
from app.schemas import BacktestRequest, PriceBar
from app.services.backtest import run_backtest
from app.services.climax_base import detect_climax_base
from app.services.data_quality import validate_price_history
from app.services.ranking import rank_candidates
from app.services.relative_strength import calculate_rs
from app.services.sepa import evaluate_trend_template
from app.services.vcp import detect_vcp


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.symbols = sample_symbols()
        self.prices = sample_prices()
        self.fundamentals = sample_fundamentals()

    def test_price_fixture_quality(self):
        for bars in self.prices.values():
            self.assertEqual(validate_price_history(bars), [])

    def test_trend_template_returns_auditable_checks(self):
        result = evaluate_trend_template(self.prices["SUNPHARMA"])
        self.assertIn("close_above_200ma", result.checks)
        self.assertGreaterEqual(result.score, 0)
        self.assertLessEqual(result.score, 1)

    def test_relative_strength_score_range(self):
        result = calculate_rs("SUNPHARMA", self.prices, date(2026, 1, 23))
        self.assertGreaterEqual(result.rs_score, 1)
        self.assertLessEqual(result.rs_score, 99)

    def test_vcp_detection_is_auditable(self):
        result = detect_vcp("SUNPHARMA", self.prices["SUNPHARMA"])
        self.assertIsInstance(result.notes, list)
        self.assertGreaterEqual(result.score, 0)

    def test_ranking_orders_candidates(self):
        candidates = rank_candidates(self.symbols, self.prices, self.fundamentals)
        scores = [candidate.composite_score for candidate in candidates]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_backtest_response_has_metrics(self):
        candidates = rank_candidates(self.symbols, self.prices, self.fundamentals)
        request = BacktestRequest(start=date(2026, 1, 1), end=date(2026, 1, 31))
        result = run_backtest(request, {"2026-01-01": candidates})
        self.assertIn("trade_count", result.metrics)


    def test_climax_base_breakout_detection(self):
        bars: list[PriceBar] = []
        start = date(2025, 10, 1)

        # 20 quiet pre-climax bars, low volume, drifting flat.
        price = 90.0
        for i in range(20):
            bars.append(
                PriceBar(
                    symbol="TESTCO",
                    date=start + timedelta(days=i),
                    open=price,
                    high=price + 1,
                    low=price - 1,
                    close=price + 0.2,
                    volume=100_000,
                )
            )
            price += 0.2

        # The volume-climax bar: big bullish expansion on ~20x average volume.
        climax_day = start + timedelta(days=20)
        bars.append(
            PriceBar(symbol="TESTCO", date=climax_day, open=95, high=112, low=94, close=110, volume=2_000_000)
        )

        # 14 base bars: holds support, range contracts, volume dries up.
        base_ranges = [(100, 108)] * 5 + [(102, 106)] * 5 + [(103, 105)] * 4
        for i, (lo, hi) in enumerate(base_ranges):
            bars.append(
                PriceBar(
                    symbol="TESTCO",
                    date=climax_day + timedelta(days=i + 1),
                    open=lo + 1,
                    high=hi,
                    low=lo,
                    close=(lo + hi) / 2,
                    volume=30_000,
                )
            )

        # Breakout bar: closes above the base's highest high (108) with volume.
        bars.append(
            PriceBar(
                symbol="TESTCO",
                date=climax_day + timedelta(days=len(base_ranges) + 1),
                open=106,
                high=113,
                low=105,
                close=112,
                volume=250_000,
            )
        )

        result = detect_climax_base("TESTCO", bars)
        self.assertTrue(result.detected)
        self.assertEqual(result.climax_date, climax_day)
        self.assertGreaterEqual(result.climax_volume_ratio, 3.0)
        self.assertAlmostEqual(result.resistance, 108.0)
        self.assertTrue(result.breakout_today)
        self.assertLess(result.stop_loss, result.resistance)

    def test_climax_base_rejects_broken_support(self):
        bars: list[PriceBar] = []
        start = date(2025, 10, 1)
        price = 90.0
        for i in range(20):
            bars.append(
                PriceBar(
                    symbol="TESTCO",
                    date=start + timedelta(days=i),
                    open=price,
                    high=price + 1,
                    low=price - 1,
                    close=price + 0.2,
                    volume=100_000,
                )
            )
            price += 0.2

        climax_day = start + timedelta(days=20)
        bars.append(
            PriceBar(symbol="TESTCO", date=climax_day, open=95, high=112, low=94, close=110, volume=2_000_000)
        )

        # Base breaks back below the climax bar's defended support -- should fail.
        for i in range(10):
            bars.append(
                PriceBar(
                    symbol="TESTCO",
                    date=climax_day + timedelta(days=i + 1),
                    open=95,
                    high=97,
                    low=80,
                    close=85,
                    volume=40_000,
                )
            )

        result = detect_climax_base("TESTCO", bars)
        self.assertFalse(result.detected)
        self.assertIn("support_broken_during_base", result.notes)


if __name__ == "__main__":
    unittest.main()
