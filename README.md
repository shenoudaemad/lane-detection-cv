# Lane Detection · كشف حارات بالرؤية الكلاسيكية

<div dir="rtl">

**خط أنابيب كشف حارات بالكامل بأدوات OpenCV الأساسية، من غير تعلّم عميق، على مشاهد طريق صناعية قابلة لإعادة الإنتاج.**

![Lane Detection · كشف حارات بالرؤية الكلاسيكية](results/straight_lanes.png)

- الحارتين اتكشفوا في المشاهد التلاتة: مستقيم، ومنحنى، وظلال مع ضوضاء.
- Canny ثم قناع منطقة الاهتمام ثم Hough ثم تجميع المقاطع بخط التقاطع السفلي ثم ملاءمة خط متينة مع استبعاد الشواذ.
- مولّد مشاهد الطريق صناعي، فالنتايج بتتكرر من غير أي تحميل بيانات.

## جرّبه في 30 ثانية

```bash
git clone https://github.com/shenoudaemad/lane-detection-cv
cd lane-detection-cv
./run_app.sh
```

على ويندوز: `run_app.bat`. الأمر بيعمل بيئة بايثون، ويسطّب المطلوب، ويشغّل التطبيق، وتفتح الرابط اللي بيطبعه. من غير أي مفتاح ولا حساب.

## الحدود

الخطوط بتتملا كخطوط مستقيمة، ففي المنحنى بتطلع وتر من المنحنى الحقيقي. محتاج ملاءمة تربيعية أو نافذة منزلقة للمنحنيات الأقوى.

الصور الباقية (results/straight_lanes.png` و `results/curve_lanes.png` و `results/shadows_noise_lanes.png) والنتايج الكاملة في `results/`.

</div>

---

# Lane Detection with Classic Computer Vision (English)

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

## Run the app (ready to use)

Generate synthetic road scenes (curvature, shadows, noise) or upload your own dashcam image and see the detected lanes.

```bash
git clone https://github.com/shenoudaemad/lane-detection-cv
cd lane-detection-cv
./run_app.sh          # Windows: double-click run_app.bat
```

That creates a virtualenv, installs the requirements and starts the app. Open the printed
address (usually http://127.0.0.1:7860) in your browser. Or do it by hand:

```bash
pip install -r requirements.txt
python app.py
```

Needs Python 3.9+. The app is a [Gradio](https://gradio.app) UI in [`app.py`](app.py).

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
