from copy import deepcopy
import unittest

from scripts.height_trial import estimate, shifted_document


def measurements(offset):
    return [dict(frame=f's01f{f:02}', offset_m=offset) for f in range(6) for _ in range(10)]


class HeightTrialTest(unittest.TestCase):
    def test_fit_excludes_validation_frames(self):
        rows = measurements(0.6)
        for r in rows[-20:]:
            r['offset_m'] = 0.9
        result = estimate(rows, [measurements(0.1) for _ in range(3)])
        self.assertAlmostEqual(result['proposed_dz_m'], -0.5)
        self.assertAlmostEqual(result['validation_after']['median_offset_m'], 0.4)
        self.assertEqual(result['status'], 'trial_candidate')

    def test_common_bias_and_sparse_peers_do_not_trigger(self):
        self.assertEqual(estimate(measurements(0.6), [measurements(0.6)] * 3)['status'], 'not_triggered')
        self.assertEqual(estimate(measurements(0.6), [measurements(0.1)] * 2)['status'], 'insufficient_evidence')

    def test_shift_preserves_other_fields_boxes_and_source(self):
        doc = {'meta': {'source': 'test'}, 'frames': {'s01f00': [
            dict(label='Car', z=1.0, score=None, pp_id=7), dict(label='Truck', z=2.0)]}}
        original = deepcopy(doc)
        result, count = shifted_document(doc, 'Car', -0.4)
        self.assertEqual(doc, original)
        self.assertEqual(count, 1)
        self.assertAlmostEqual(result['frames']['s01f00'][0]['z'], 0.6)
        result['frames']['s01f00'][0]['z'] = 1.0
        self.assertEqual(result, original)


if __name__ == '__main__':
    unittest.main()
