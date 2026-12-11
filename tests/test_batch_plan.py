"""Regression checks for the precommitted audit thresholds, without VF data."""

from copy import deepcopy
from types import SimpleNamespace
import unittest

import numpy as np

from src.batch_checks import (batch_rule_base, batch_rule_size, batch_rule_yaw,
                              batch_rule_centroid, measure_classes)


def normal_stats():
    return {
        "Car": {"eligible": True, "median_dimensions": dict(l=4.42, w=1.8, h=1.55),
                "outside_rate_by_edge": dict(l=0.0, w=0.0, h=0.0),
                "ground": dict(eligible=True, median_offset=0.0, same_sign_rate=0.0),
                "centroid": dict(eligible=True, norm=0.05, aligned_rate=0.1)},
        "Cyclist": {"yaw": dict(eligible=True, opposed_rate=0.1)},
    }


class BatchPlanTest(unittest.TestCase):
    def context(self):
        return SimpleNamespace(stats=normal_stats(), peers=[normal_stats() for _ in range(5)])

    def test_independent_faults_trigger_their_planned_type(self):
        cases = [
            ("Car", "ground", dict(median_offset=0.6, same_sign_rate=0.9), batch_rule_base, "L-Z"),
            ("Car", "centroid", dict(norm=0.6, aligned_rate=0.8), batch_rule_centroid, "L-XY"),
            ("Cyclist", "yaw", dict(opposed_rate=0.9), batch_rule_yaw, "L-YAW"),
        ]
        for cls, metric, values, rule, kind in cases:
            with self.subTest(kind=kind):
                ctx = self.context()
                ctx.stats[cls][metric].update(values)
                result = rule([], ctx)
                self.assertTrue(result["flag"])
                self.assertEqual(result["type"], kind)
        ctx = self.context()
        ctx.stats["Car"]["median_dimensions"]["l"] = 3.2
        ctx.stats["Car"]["outside_rate_by_edge"]["l"] = 0.8
        self.assertEqual(batch_rule_size([], ctx)["type"], "L-SIZE")

    def test_common_ground_bias_is_not_a_lot_specific_fault(self):
        ctx = self.context()
        ctx.stats["Car"]["ground"].update(median_offset=0.6, same_sign_rate=0.9)
        ctx.peers = [deepcopy(ctx.stats) for _ in range(5)]
        self.assertFalse(batch_rule_base([], ctx)["flag"])

    def test_missing_local_or_peer_evidence_is_explicit(self):
        ctx = self.context()
        ctx.stats["Car"]["ground"].update(eligible=False, median_offset=None)
        result = batch_rule_base([], ctx)
        self.assertFalse(result["flag"])
        self.assertEqual(result["evidence"]["status"], "insufficient_evidence")
        ctx = self.context()
        ctx.peers = ctx.peers[:2]
        for rule in (batch_rule_base, batch_rule_size, batch_rule_yaw, batch_rule_centroid):
            self.assertEqual(rule([], ctx)["evidence"]["status"], "insufficient_evidence")

    def test_strict_ground_threshold_and_direction_requirement(self):
        ctx = self.context()
        ctx.stats["Car"]["ground"].update(median_offset=0.30, same_sign_rate=1.0)
        self.assertFalse(batch_rule_base([], ctx)["flag"])
        ctx.stats["Car"]["ground"].update(median_offset=0.6, same_sign_rate=0.59)
        self.assertFalse(batch_rule_base([], ctx)["flag"])

    def test_sparse_cloud_and_no_neighbors_do_not_count_as_passing_samples(self):
        class SparseContext:
            def ground_z(self, box):
                return None

            def points_in(self, box):
                return np.empty((0, 4))

            def neighbors(self, box, radius):
                return []

        boxes = [dict(label="Cyclist", frame=f"s01f{i % 3:02}", x=0, y=0, z=0,
                      l=2, w=0.7, h=1.7, yaw=0, box_id=f"p{i}") for i in range(20)]
        stats = measure_classes(boxes, SparseContext())["Cyclist"]
        self.assertTrue(stats["eligible"])
        for metric in ("ground", "centroid", "yaw"):
            self.assertEqual(stats[metric]["n"], 0)
            self.assertFalse(stats[metric]["eligible"])
        self.assertIsNone(stats["yaw"]["opposed_rate"])
        self.assertIsNone(stats["ground"]["median_offset"])


if __name__ == "__main__":
    unittest.main()
