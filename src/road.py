"""Synthetic road scene generator (perspective lanes, curves, shadows, noise)."""
import cv2
import numpy as np


def make_road(width=800, height=500, curve=0.0, shadows=False, seed=0):
    rng = np.random.default_rng(seed)
    img = np.zeros((height, width, 3), dtype=np.uint8)
    horizon = int(height * 0.42)
    img[:horizon] = (220, 190, 150)  # sky (BGR)
    img[horizon:] = (60, 60, 60)     # asphalt
    cx = width // 2
    vp_x = cx + int(curve * 80)

    def lane_x(y, offset_frac):
        t = (y - horizon) / (height - horizon)
        spread = width * offset_frac * t
        curve_shift = curve * (1 - t) ** 2 * width * 0.25
        return int(vp_x + (cx - vp_x) * t + spread + curve_shift)

    # dashed lane markings
    for y in range(horizon + 6, height, 2):
        t = (y - horizon) / (height - horizon)
        thick = max(1, int(1 + 6 * t))
        dash_on = (y // max(4, int(18 * t + 4))) % 2 == 0
        for off, dashed in ((-0.18, False), (0.0, True), (0.18, False)):
            if dashed and not dash_on:
                continue
            x = lane_x(y, off)
            img[y:y + 1, max(0, x - thick):x + thick] = (240, 240, 240)

    if shadows:  # tree-like shadows across the road
        for _ in range(6):
            y0 = rng.integers(horizon + 10, height - 40)
            x0 = rng.integers(0, width - 200)
            overlay = img.copy()
            cv2.ellipse(overlay, (x0 + 100, y0 + 20), (int(rng.integers(60, 140)), 18),
                        0, 0, 360, (30, 30, 30), -1)
            img = cv2.addWeighted(overlay, 0.55, img, 0.45, 0)

    noise = rng.normal(0, 4, img.shape)
    return np.clip(img.astype(float) + noise, 0, 255).astype(np.uint8)
