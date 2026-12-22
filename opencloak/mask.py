from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HsvRange:
    """Validated OpenCV HSV threshold range (H: 0-179, S/V: 0-255)."""

    h_min: int
    s_min: int
    v_min: int
    h_max: int
    s_max: int
    v_max: int

    def __post_init__(self) -> None:
        if not (0 <= self.h_min <= 179 and 0 <= self.h_max <= 179):
            raise ValueError("Hue must be within [0, 179]")
        if not (0 <= self.s_min <= 255 and 0 <= self.s_max <= 255):
            raise ValueError("Saturation must be within [0, 255]")
        if not (0 <= self.v_min <= 255 and 0 <= self.v_max <= 255):
            raise ValueError("Value must be within [0, 255]")
        if self.s_min > self.s_max or self.v_min > self.v_max:
            raise ValueError("Min saturation/value cannot exceed max")

    def wraps_hue(self) -> bool:
        """Return True when hue crosses 179->0 (e.g. red cloaks)."""
        return self.h_min > self.h_max

    def subranges(self) -> tuple[tuple[tuple[int, int, int], tuple[int, int, int]], ...]:
        """Split hue-wrapping thresholds into standard OpenCV inRange bounds."""
        if not self.wraps_hue():
            return (((self.h_min, self.s_min, self.v_min), (self.h_max, self.s_max, self.v_max)),)
        return (
            ((0, self.s_min, self.v_min), (self.h_max, self.s_max, self.v_max)),
            ((self.h_min, self.s_min, self.v_min), (179, self.s_max, self.v_max)),
        )


def compute_wait_ms(fps: int) -> int:
    """Compute integer cv2.waitKey delay in milliseconds for target FPS."""
    clamped = max(1, min(240, int(fps)))
    return max(1, round(1000.0 / clamped))


def feather_alpha_weights(mask_value: int) -> tuple[float, float]:
    """Return normalized (background_weight, foreground_weight) for an 8-bit alpha value."""
    clamped = max(0, min(255, int(mask_value)))
    alpha = clamped / 255.0
    return (alpha, 1.0 - alpha)


def rgb_to_hsv_pixel(r: int, g: int, b: int) -> tuple[int, int, int]:
    """Convert an RGB pixel (0-255) to OpenCV HSV scale (H: 0-179, S/V: 0-255)."""
    rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
    cmax = max(rf, gf, bf)
    cmin = min(rf, gf, bf)
    delta = cmax - cmin

    if delta == 0.0:
        hue_deg = 0.0
    elif cmax == rf:
        hue_deg = 60.0 * (((gf - bf) / delta) % 6.0)
    elif cmax == gf:
        hue_deg = 60.0 * (((bf - rf) / delta) + 2.0)
    else:
        hue_deg = 60.0 * (((rf - gf) / delta) + 4.0)

    sat = 0.0 if cmax == 0.0 else delta / cmax
    return (round(hue_deg / 2.0) % 180, round(sat * 255.0), round(cmax * 255.0))
