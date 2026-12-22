from __future__ import annotations

import unittest

from opencloak import HsvRange, compute_wait_ms, feather_alpha_weights, rgb_to_hsv_pixel


class OpenCloakTests(unittest.TestCase):
    def test_standard_and_wrapping_hsv_ranges(self) -> None:
        green = HsvRange(35, 80, 40, 85, 255, 255)
        self.assertFalse(green.wraps_hue())
        self.assertEqual(len(green.subranges()), 1)

        red = HsvRange(170, 120, 70, 10, 255, 255)
        self.assertTrue(red.wraps_hue())
        self.assertEqual(len(red.subranges()), 2)

    def test_invalid_hsv_range_raises(self) -> None:
        with self.assertRaises(ValueError):
            HsvRange(-1, 0, 0, 100, 255, 255)
        with self.assertRaises(ValueError):
            HsvRange(10, 200, 0, 20, 100, 255)

    def test_wait_ms_and_alpha_weights(self) -> None:
        self.assertEqual(compute_wait_ms(30), 33)
        self.assertEqual(compute_wait_ms(-5), 1000)
        bg, fg = feather_alpha_weights(255)
        self.assertAlmostEqual(bg, 1.0)
        self.assertAlmostEqual(fg, 0.0)

    def test_rgb_to_hsv_pixel_primary_colors(self) -> None:
        self.assertEqual(rgb_to_hsv_pixel(255, 0, 0), (0, 255, 255))
        self.assertEqual(rgb_to_hsv_pixel(0, 255, 0), (60, 255, 255))
        self.assertEqual(rgb_to_hsv_pixel(0, 0, 255), (120, 255, 255))


if __name__ == "__main__":
    unittest.main()
