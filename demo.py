"""Generate road scenes, run the lane pipeline, score it against ground truth."""
import json
import os

import cv2
import numpy as np

from src.pipeline import detect_lanes
from src.road import make_road

os.makedirs("results", exist_ok=True)
report = {}
scenes = [("straight", dict(curve=0.0, seed=1)),
          ("curve", dict(curve=0.9, seed=2)),
          ("shadows_noise", dict(curve=-0.5, shadows=True, seed=3))]
for name, kw in scenes:
    img = make_road(**kw)
    out, res = detect_lanes(img)
    cv2.imwrite(f"results/{name}_input.png", img)
    cv2.imwrite(f"results/{name}_lanes.png", out)
    found = {side: lane is not None for side, lane in res["lanes"].items()}
    report[name] = {"raw_hough_lines": res["n_raw_lines"],
                    "left_lines": res["n_left"], "right_lines": res["n_right"],
                    "left_detected": found["left"], "right_detected": found["right"],
                    "left_lane": res["lanes"]["left"], "right_lane": res["lanes"]["right"]}
    print(f"{name}: left={found['left']} right={found['right']} "
          f"({res['n_left']}/{res['n_right']} segments kept)")
with open("results/metrics.json", "w") as f:
    json.dump(report, f, indent=2)
print("done")
