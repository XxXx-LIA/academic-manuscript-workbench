import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills" / "academic-manuscript-layout" / "scripts" / "layout_calculator.py"
)


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False)


class LayoutCalculatorTest(unittest.TestCase):
    def calculate(self, *args):
        result = run(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_a4_two_columns_and_resized_gutter(self):
        dimensions = ("columns", "--page", "210", "--left", "15", "--right", "15")
        self.assertEqual(self.calculate(*dimensions, "--gap", "5")["column_width_mm"], 87.5)
        self.assertEqual(self.calculate(*dimensions, "--gap", "10")["column_width_mm"], 85)
        self.assertEqual(self.calculate("columns", "--page", "210", "--left", "25",
                                        "--right", "25", "--count", "1")["column_width_mm"], 160)

    def test_multipanel_outer_boxes_include_gutters_and_padding(self):
        grid = ("grid", "--width", "180", "--height", "130", "--gap-x", "6", "--gap-y", "6")
        result = self.calculate(*grid)
        self.assertEqual((result["panel_width_mm"], result["panel_height_mm"]), (87, 62))
        result = self.calculate(*grid, "--outer-x", "2", "--outer-y", "1")
        self.assertEqual((result["panel_width_mm"], result["panel_height_mm"]), (85, 61))

    def test_insertion_scaling_and_raster_minimum(self):
        result = self.calculate("artwork", "--source-width", "190", "--placed-width", "160",
                                "--font", "9", "--line", "1.25", "--dpi", "500")
        self.assertAlmostEqual(result["placed_font_pt"], 7.5789)
        self.assertAlmostEqual(result["placed_line_pt"], 1.0526)
        self.assertEqual(result["minimum_width_px"], 3150)
        artwork = ("artwork", "--source-width", "180", "--placed-width", "180",
                   "--height", "130", "--dpi", "1000", "--width-px", "7087", "--height-px", "5119")
        result = self.calculate(*artwork)
        self.assertEqual((result["minimum_width_px"], result["minimum_height_px"]), (7087, 5119))
        self.assertGreaterEqual(result["effective_horizontal_dpi"], 1000)
        self.assertGreaterEqual(result["effective_vertical_dpi"], 1000)

    def test_invalid_geometry_refuses_to_calculate(self):
        result = run("columns", "--page", "100", "--left", "49", "--right", "49", "--gap", "5")
        self.assertEqual(result.returncode, 2)
        self.assertIn("page width must exceed margins and column gaps", result.stderr)
        result = run("grid", "--width", "100", "--height", "NaN")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
