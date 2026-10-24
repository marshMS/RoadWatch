import math
import re

from django.test import SimpleTestCase

from reports.charts import column_chart, donut, mini_columns, nice_ticks, ring, sparkline

NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def coordinates(path):
    values = [float(n) for n in NUMBER.findall(path)]
    return list(zip(values[::2], values[1::2]))


class SparklineTests(SimpleTestCase):

    def test_spans_the_width_and_peaks_at_the_top(self):
        line = sparkline([0, 5, 2], width=100, height=40, pad=4)
        points = coordinates(line["line"])
        self.assertEqual(points[0][0], 4)
        self.assertEqual(points[-1][0], 96)
        self.assertEqual(min(y for _, y in points), 4)

    def test_all_zero_series_is_a_flat_baseline(self):
        points = coordinates(sparkline([0, 0, 0], width=100, height=40, pad=4)["line"])
        self.assertEqual({y for _, y in points}, {36})

    def test_area_closes_along_the_bottom(self):
        self.assertTrue(sparkline([1, 2, 3])["area"].endswith("Z"))


class NiceTicksTests(SimpleTestCase):

    def test_round_steps(self):
        self.assertEqual(nice_ticks(7), [0, 2, 4, 6, 8])
        self.assertEqual(nice_ticks(43), [0, 20, 40, 60])
        self.assertEqual(nice_ticks(0), [0, 1])


class ColumnChartTests(SimpleTestCase):

    def setUp(self):
        self.chart = column_chart([[4, 0, 8], [2, 3, 6]], width=300, height=160)

    def bars(self):
        return [bar for group in self.chart["groups"] for bar in group["bars"]]

    def test_one_group_per_label(self):
        self.assertEqual(len(self.chart["groups"]), 3)

    def test_zero_values_draw_nothing(self):
        self.assertEqual(len(self.bars()), 5)

    def test_bars_are_at_most_24px_wide(self):
        wide = column_chart([[1] * 2, [1] * 2], width=2000, height=160)
        widths = [bar["width"] for group in wide["groups"] for bar in group["bars"]]
        self.assertLessEqual(max(widths), 24)

    def test_bars_grow_from_the_baseline(self):
        baseline = f"{self.chart['baseline']:g}"
        for bar in self.bars():
            self.assertRegex(bar["path"], rf"^M[\d.]+,{baseline} ")
            self.assertTrue(bar["path"].endswith(f"V{baseline} Z"))

    def test_ticks_cover_the_tallest_bar(self):
        self.assertGreaterEqual(self.chart["ticks"][-1]["value"], 8)


class MiniColumnsTests(SimpleTestCase):

    def test_one_column_per_nonzero_value(self):
        self.assertEqual(len(mini_columns([0, 2, 1, 0])), 2)


class DonutTests(SimpleTestCase):

    def test_segments_share_the_circle_with_gaps(self):
        chart = donut([1, 0, 3], radius=50, gap=2)
        self.assertEqual([s["index"] for s in chart["segments"]], [0, 2])
        drawn = sum(float(s["dasharray"].split()[0]) for s in chart["segments"])
        self.assertAlmostEqual(drawn + 2 * 2, 2 * math.pi * 50, places=1)

    def test_single_segment_is_a_full_ring(self):
        segment = donut([5], radius=50)["segments"][0]
        self.assertAlmostEqual(float(segment["dasharray"].split()[0]), 2 * math.pi * 50, places=1)

    def test_empty_data_draws_nothing(self):
        self.assertEqual(donut([0, 0])["segments"], [])


class RingTests(SimpleTestCase):

    def test_fills_its_share_of_the_circle(self):
        filled = float(ring(25, radius=40)["dasharray"].split()[0])
        self.assertAlmostEqual(filled, 2 * math.pi * 40 / 4, places=1)

    def test_unknown_rate_draws_an_empty_track(self):
        self.assertIsNone(ring(None)["dasharray"])
