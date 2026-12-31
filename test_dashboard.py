"""Unit tests for the Channel Performance Dashboard decision layer.

Run:  python3 -m unittest test_dashboard -v
All data fictional (seed 27). One currency: INR. One source: analysis.py.
"""
import contextlib
import io
import unittest

with contextlib.redirect_stdout(io.StringIO()):
    import analysis as a


class TestReconciliation(unittest.TestCase):
    def test_headline_totals_inr(self):
        self.assertEqual(a.total, {"spend": 3018940, "leads": 1837,
                                   "qualified": 606, "deals": 143,
                                   "revenue": 17388823})
        self.assertAlmostEqual(a.total["revenue"] / a.total["spend"], 5.76, places=2)
        self.assertEqual(round(a.total["spend"] / a.total["deals"]), 21111)

    def test_current_allocation_reproduces_observed(self):
        cur = a.outcome({c: a.by_channel[c]["spend"] for c in a.CHANNELS})
        self.assertAlmostEqual(cur["qualified"], 606, places=6)
        self.assertAlmostEqual(cur["deals"], 143, places=6)
        self.assertAlmostEqual(cur["revenue"], 17388823, places=4)


class TestWilson(unittest.TestCase):
    def test_interval_contains_point_and_widens_for_small_n(self):
        lo, hi = a.wilson(2, 18)
        self.assertLess(lo, 2 / 18)
        self.assertGreater(hi, 2 / 18)
        lo_big, hi_big = a.wilson(200, 1800)
        self.assertLess(hi_big - lo_big, hi - lo)

    def test_known_value_search_qual_rate(self):
        lo, hi = a.wilson(152, 391)
        self.assertAlmostEqual(lo, 0.342, places=3)
        self.assertAlmostEqual(hi, 0.438, places=3)


class TestOptimizer(unittest.TestCase):
    def test_elasticity_clamped_and_raw_shown(self):
        for c in a.CHANNELS:
            e = a.ELASTICITIES[c]
            self.assertGreaterEqual(e["used"], 0.35)
            self.assertLessEqual(e["used"], 0.90)
        self.assertGreater(a.ELASTICITIES["Organic"]["raw"], 0.90)  # clamp bites
        self.assertAlmostEqual(a.ELASTICITIES["Partners"]["used"], 0.396, places=3)

    def test_budget_floors_caps_respected(self):
        alloc, unalloc = a.optimize("qualified")
        self.assertLess(unalloc, 1)
        self.assertAlmostEqual(sum(alloc.values()), a.total["spend"], delta=1)
        for c in a.CHANNELS:
            cap = 1.50 if c == "Organic" else 2.00
            self.assertGreaterEqual(alloc[c], a.by_channel[c]["spend"] * 0.50 - 1)
            self.assertLessEqual(alloc[c], a.by_channel[c]["spend"] * cap + 1)

    def test_qualified_optimum_beats_current(self):
        alloc, _ = a.optimize("qualified")
        out = a.outcome(alloc)
        self.assertAlmostEqual(out["qualified"], 652, delta=1)
        self.assertGreater(out["qualified"], 606)
        # Partners pinned at floor under every objective
        for obj in ("qualified", "deals", "revenue"):
            alloc_o, _ = a.optimize(obj)
            self.assertAlmostEqual(alloc_o["Partners"],
                                   a.by_channel["Partners"]["spend"] * 0.50, delta=1)

    def test_revenue_objective_trades_qualified_for_revenue(self):
        q_alloc, _ = a.optimize("qualified")
        r_alloc, _ = a.optimize("revenue")
        self.assertGreater(a.outcome(r_alloc)["revenue"],
                           a.outcome(q_alloc)["revenue"])
        self.assertLess(a.outcome(r_alloc)["qualified"],
                        a.outcome(q_alloc)["qualified"])

    def test_infeasible_floors_raise(self):
        with self.assertRaises(ValueError):
            a.optimize("qualified", total_budget=1_000_000, min_frac=0.80)


class TestAttributionAndHoldout(unittest.TestCase):
    def test_each_model_redistributes_exactly_total_revenue(self):
        attr = a.attribution()
        for model in ("last", "first", "linear"):
            self.assertAlmostEqual(sum(v[model] for v in attr.values()),
                                   a.total["revenue"], delta=1)

    def test_organic_spread_is_largest(self):
        attr = a.attribution()
        spreads = {c: abs(v["first"] - v["last"]) / v["last"]
                   for c, v in attr.items()}
        self.assertEqual(max(spreads, key=spreads.get), "Organic")
        self.assertAlmostEqual(spreads["Organic"], 0.68, delta=0.01)

    def test_holdout_n_falls_as_mde_grows_and_power_costs(self):
        self.assertGreater(a.holdout_n_per_arm(0.33, 0.05),
                           a.holdout_n_per_arm(0.33, 0.10))
        self.assertGreater(a.holdout_n_per_arm(0.33, 0.10),
                           a.holdout_n_per_arm(0.33, 0.20))
        self.assertGreater(a.holdout_n_per_arm(0.33, 0.10, power=0.90),
                           a.holdout_n_per_arm(0.33, 0.10, power=0.80))
        # +10% lift at 33% baseline: ~3,265/arm -> ~640 days at 10.2 leads/day
        n = a.holdout_n_per_arm(606 / 1837, 0.10)
        self.assertAlmostEqual(n, 3265, delta=5)


class TestIncrementalityReadout(unittest.TestCase):
    def test_incremental_roas_below_reported_and_band_brackets(self):
        ro = a.incrementality_readout()
        for channel, r in ro["channels"].items():
            # Diminishing returns: next rupee < average rupee.
            self.assertLess(r["incremental_roas"], r["reported_roas"], channel)
            self.assertLessEqual(r["band_lo"], r["incremental_roas"], channel)
            self.assertLessEqual(r["incremental_roas"], r["band_hi"], channel)
            self.assertTrue(r["confidence"], channel)

    def test_decisions_scale_hold_cut(self):
        ro = a.incrementality_readout()
        self.assertEqual(
            {c: r["decision"] for c, r in ro["channels"].items()},
            {"Search Ads": "Scale", "Webinars": "Scale",
             "Social Ads": "Hold", "Organic": "Hold", "Partners": "Cut"})

    def test_hurdles_derive_from_blended_roas(self):
        ro = a.incrementality_readout()
        self.assertAlmostEqual(ro["blended_roas"], 17388823 / 3018940, places=9)
        self.assertAlmostEqual(ro["scale_hurdle"], 0.70 * ro["blended_roas"])
        self.assertAlmostEqual(ro["cut_hurdle"], 0.50 * ro["blended_roas"])
        # Scale calls must clear the hurdle pessimistically; Cut must
        # fail it even optimistically.
        for r in ro["channels"].values():
            if r["decision"] == "Scale":
                self.assertGreaterEqual(r["band_lo"], ro["scale_hurdle"])
                self.assertLess(r["spread"], 0.25)
            if r["decision"] == "Cut":
                self.assertLess(r["band_hi"], ro["cut_hurdle"])

    def test_lift_math_matches_response_curve(self):
        ro = a.incrementality_readout(step=0.20)
        web = ro["channels"]["Webinars"]
        e = a.ELASTICITIES["Webinars"]["used"]
        self.assertAlmostEqual(web["lift_pct"], 1.20 ** e - 1, places=9)
        self.assertAlmostEqual(web["extra_spend"],
                               a.by_channel["Webinars"]["spend"] * 0.20)
        self.assertAlmostEqual(
            web["incremental_roas"],
            web["lift_revenue"] / web["extra_spend"], places=9)
        # Partners is the marginal trap: weakest incremental return.
        inc = {c: r["incremental_roas"] for c, r in ro["channels"].items()}
        self.assertEqual(min(inc, key=inc.get), "Partners")
        self.assertAlmostEqual(inc["Partners"], 1.75, delta=0.02)

    def test_readout_does_not_restate_locked_totals(self):
        a.incrementality_readout()
        self.assertEqual(a.total, {"spend": 3018940, "leads": 1837,
                                   "qualified": 606, "deals": 143,
                                   "revenue": 17388823})


class TestAnomalyActions(unittest.TestCase):
    def test_all_twelve_flags_have_action_owner_causes(self):
        flags = a.anomalies()
        self.assertEqual(len(flags), 12)
        for f in flags:
            act = a.anomaly_action(f)
            self.assertIn(act["severity"], ("Critical", "High", "Medium"))
            self.assertTrue(act["owner"])
            self.assertGreaterEqual(len(act["causes"]), 3)
            self.assertTrue(any(k in act["action"] for k in
                                ("Pause", "Investigate", "scale")))


class TestForecast(unittest.TestCase):
    def test_interval_contains_point_and_is_wide_for_revenue(self):
        fc = a.forecast([a.by_month[m]["revenue"] for m in a.MONTHS])
        self.assertLessEqual(fc["lo"], fc["point"])
        self.assertLessEqual(fc["point"], fc["hi"])
        self.assertEqual(fc["lo"], 0.0)  # interval admits it does not know
        self.assertGreater(fc["mape"], 0.50)
        self.assertLess(fc["r2"], 0.05)

    def test_backtest_is_held_out_oct_to_dec(self):
        fc = a.forecast([a.by_month[m]["qualified"] for m in a.MONTHS])
        self.assertEqual([b["month"] for b in fc["backtest"]],
                         ["2026-10", "2026-11", "2026-12"])
        self.assertAlmostEqual(fc["mape"], 0.224, delta=0.01)


if __name__ == "__main__":
    unittest.main()
