"""Classic lane detection pipeline: Canny -> ROI -> Hough -> lane fitting."""
import cv2
import numpy as np


def detect_lanes(img, debug=False):
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)

    horizon = int(h * 0.42)
    mask = np.zeros_like(edges)
    roi = np.array([[(int(w * 0.05), h), (int(w * 0.42), horizon),
                     (int(w * 0.58), horizon), (int(w * 0.95), h)]])
    cv2.fillPoly(mask, roi, 255)
    edges_roi = cv2.bitwise_and(edges, mask)

    lines = cv2.HoughLinesP(edges_roi, 1, np.pi / 180, threshold=25,
                            minLineLength=30, maxLineGap=40)
    segments = []
    if lines is not None:
        for l in lines.reshape(-1, 4):
            x1, y1, x2, y2 = l
            if x2 == x1:
                continue
            slope = (y2 - y1) / (x2 - x1)
            if abs(slope) < 0.35:  # ignore near-horizontal
                continue
            segments.append((x1, y1, x2, y2))

    def bottom_x(seg):
        x1, y1, x2, y2 = seg
        a = (x2 - x1) / (y2 - y1) if y2 != y1 else 0
        return x1 + a * (h - y1)

    # cluster segments into left/right lane markings by extrapolated bottom-x
    left, right = [], []
    if segments:
        bx = np.array([bottom_x(s) for s in segments])
        order = np.argsort(bx)
        # gap-based split: find the largest gap between sorted intercepts
        gaps = np.diff(bx[order])
        split = order[:np.argmax(gaps) + 1] if len(gaps) else order
        left = [segments[i] for i in split]
        right = [segments[i] for i in order if i not in set(split)]

    def fit(segments):
        if not segments:
            return None
        pts = np.concatenate([[(x1, y1), (x2, y2)] for x1, y1, x2, y2 in segments])
        a, b = np.polyfit(pts[:, 1], pts[:, 0], 1)  # x = a*y + b
        # one outlier-rejection pass, then refit
        resid = np.abs(pts[:, 0] - (a * pts[:, 1] + b))
        keep = resid < max(10.0, resid.mean() + resid.std())
        if keep.sum() >= 2:
            a, b = np.polyfit(pts[keep, 1], pts[keep, 0], 1)
        y_top, y_bot = horizon, h
        return (int(a * y_top + b), y_top, int(a * y_bot + b), y_bot)

    out = img.copy()
    lanes = {"left": fit(left), "right": fit(right)}
    for side, lane in lanes.items():
        if lane:
            cv2.line(out, (lane[0], lane[1]), (lane[2], lane[3]),
                     (0, 0, 255) if side == "left" else (255, 0, 0), 5)
    if lanes["left"] and lanes["right"]:
        poly = np.array([[lanes["left"][0], lanes["left"][1]], [lanes["left"][2], lanes["left"][3]],
                         [lanes["right"][2], lanes["right"][3]], [lanes["right"][0], lanes["right"][1]]])
        overlay = out.copy()
        cv2.fillPoly(overlay, poly, (0, 200, 0))
        out = cv2.addWeighted(overlay, 0.25, out, 0.75, 0)
    result = {"lanes": lanes, "n_raw_lines": 0 if lines is None else len(lines),
              "n_left": len(left), "n_right": len(right)}
    if debug:
        result["edges"] = edges_roi
    return out, result
