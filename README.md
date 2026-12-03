# Lane Detection with Classic Computer Vision

A complete lane-detection pipeline built with raw OpenCV primitives — no
deep learning: Gaussian blur, Canny edges, region-of-interest masking,
probabilistic Hough transform, then segment clustering by extrapolated bottom
intercept and robust line fitting with outlier rejection. A synthetic road
scene generator (perspective projection, curves, shadows, sensor noise) makes
the whole demo reproducible with zero downloads.

## Results

Left and right lane markings detected in all three test scenes:

| Scene | Hough segments kept (L/R) | Both lanes found |
|---|---|---|
| Straight | 7 / 11 | yes |
| Curve | 20 / 8 | yes |
| Shadows + noise | 15 / 16 | yes |

| straight | curve | shadows + noise |
|---|---|---|
| ![straight](results/straight_lanes.png) | ![curve](results/curve_lanes.png) | ![shadows](results/shadows_noise_lanes.png) |

Edge map after ROI masking (straight scene):

![edges](results/straight_edges.png)

Known limitation, by design: lanes are fit as straight lines (x = a*y + b), so
on the curved scene the fit is a chord of the true curve. A quadratic fit or
sliding window would handle stronger curvature.

## Usage

```bash
pip install -r requirements.txt
python demo.py   # generates 3 scenes, detects lanes, writes results/
```

## Layout

- `src/road.py` — synthetic road scene generator (curve, shadows, noise knobs)
- `src/pipeline.py` — the detection pipeline (Canny -> ROI -> Hough -> cluster -> robust fit)
- `demo.py` — end-to-end run with per-scene metrics

## License

MIT — see [LICENSE](LICENSE).
