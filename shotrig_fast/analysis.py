"""Image plate analysis for ShotRig Fast.

This module intentionally uses lightweight heuristics (no ML / no external deps).
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class PlateAnalysisResult:
    average_luminance: float
    contrast: float
    average_r: float
    average_g: float
    average_b: float
    saturation: float
    light_dir_x: float
    light_dir_y: float
    brightest_quadrant: str
    preset: str
    confidence: float
    top_warmth: float
    bottom_warmth: float


def _luminance(r: float, g: float, b: float) -> float:
    return (0.2126 * r) + (0.7152 * g) + (0.0722 * b)


def _saturation(r: float, g: float, b: float) -> float:
    max_c = max(r, g, b)
    min_c = min(r, g, b)
    if max_c <= 1e-6:
        return 0.0
    return (max_c - min_c) / max_c


def _classify(lum: float, contrast: float, warmth: float, sat: float) -> tuple[str, float]:
    """Simple rule-based preset classifier with confidence estimate."""
    # warmth > 0 means warm, <0 cool.
    if lum > 0.65 and contrast < 0.22:
        return "OVERCAST", 0.78
    if lum > 0.6 and contrast >= 0.22 and warmth >= -0.03:
        return "SUNNY", 0.7
    if warmth > 0.08 and 0.2 < lum < 0.65:
        return "SUNSET", 0.75
    if lum < 0.25 and sat > 0.18:
        return "NIGHT_STYLIZED", 0.76
    if contrast < 0.24:
        return "INDOOR_SOFT", 0.63
    return "INDOOR_SOFT", 0.45


def analyze_image(image) -> PlateAnalysisResult:
    """Analyze a Blender image datablock and return practical rig-driving values.

    The function samples at stride intervals for speed so it remains responsive.
    """
    if image is None:
        raise ValueError("No image selected for analysis.")
    if not image.has_data:
        image.reload()
    if not image.has_data:
        raise ValueError("Image has no pixel data.")

    width, height = image.size
    if width == 0 or height == 0:
        raise ValueError("Image has invalid dimensions.")

    pixels = image.pixels
    stride = max(1, int(math.sqrt((width * height) / 35000)))

    total = 0
    sum_r = sum_g = sum_b = 0.0
    sum_l = sum_l2 = 0.0
    sum_s = 0.0

    quadrants = {
        "TOP_LEFT": 0.0,
        "TOP_RIGHT": 0.0,
        "BOTTOM_LEFT": 0.0,
        "BOTTOM_RIGHT": 0.0,
    }
    top_warm = top_count = 0.0
    bottom_warm = bottom_count = 0.0

    for y in range(0, height, stride):
        for x in range(0, width, stride):
            idx = ((y * width) + x) * 4
            r, g, b = pixels[idx], pixels[idx + 1], pixels[idx + 2]
            lum = _luminance(r, g, b)
            sat = _saturation(r, g, b)
            warm = r - b

            sum_r += r
            sum_g += g
            sum_b += b
            sum_l += lum
            sum_l2 += lum * lum
            sum_s += sat
            total += 1

            if y >= height / 2:
                if x < width / 2:
                    quadrants["TOP_LEFT"] += lum
                else:
                    quadrants["TOP_RIGHT"] += lum
                top_warm += warm
                top_count += 1
            else:
                if x < width / 2:
                    quadrants["BOTTOM_LEFT"] += lum
                else:
                    quadrants["BOTTOM_RIGHT"] += lum
                bottom_warm += warm
                bottom_count += 1

    if total == 0:
        raise ValueError("Could not sample image pixels.")

    avg_r = sum_r / total
    avg_g = sum_g / total
    avg_b = sum_b / total
    avg_lum = sum_l / total
    avg_sat = sum_s / total

    variance = max(0.0, (sum_l2 / total) - (avg_lum * avg_lum))
    contrast = math.sqrt(variance)

    brightest_quadrant = max(quadrants, key=quadrants.get)

    # Convert brightest quadrant into rough light vector in XY plane.
    dir_map = {
        "TOP_LEFT": (-0.6, 0.7),
        "TOP_RIGHT": (0.6, 0.7),
        "BOTTOM_LEFT": (-0.6, -0.7),
        "BOTTOM_RIGHT": (0.6, -0.7),
    }
    light_dir_x, light_dir_y = dir_map[brightest_quadrant]

    warmth = avg_r - avg_b
    preset, confidence = _classify(avg_lum, contrast, warmth, avg_sat)

    top_warmth = top_warm / max(1.0, top_count)
    bottom_warmth = bottom_warm / max(1.0, bottom_count)

    return PlateAnalysisResult(
        average_luminance=avg_lum,
        contrast=contrast,
        average_r=avg_r,
        average_g=avg_g,
        average_b=avg_b,
        saturation=avg_sat,
        light_dir_x=light_dir_x,
        light_dir_y=light_dir_y,
        brightest_quadrant=brightest_quadrant,
        preset=preset,
        confidence=confidence,
        top_warmth=top_warmth,
        bottom_warmth=bottom_warmth,
    )
