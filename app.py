"""Gradio app: classic lane detection (Canny -> ROI -> Hough -> robust fit)."""
import cv2
import numpy as np
import gradio as gr

from src.pipeline import detect_lanes
from src.road import make_road


def process(img_rgb):
    bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
    out, res = detect_lanes(bgr)
    found = {k: v is not None for k, v in res["lanes"].items()}
    msg = (f"Left lane: {'found' if found['left'] else 'not found'} ({res['n_left']} segments) | "
           f"Right lane: {'found' if found['right'] else 'not found'} ({res['n_right']} segments) | "
           f"{res['n_raw_lines']} raw Hough lines")
    return cv2.cvtColor(out, cv2.COLOR_BGR2RGB), msg


def synthetic(curve, shadows, seed):
    img = cv2.cvtColor(make_road(curve=float(curve), shadows=bool(shadows), seed=int(seed)), cv2.COLOR_BGR2RGB)
    return (img, *process(img))


def uploaded(img):
    if img is None:
        raise gr.Error("Upload a road image (works best with a forward-facing dashcam view).")
    return process(img)


with gr.Blocks(title="Lane detection") as demo:
    gr.Markdown("# Lane detection with classic computer vision\nGenerate a synthetic road scene, or upload your own dashcam image.")
    with gr.Tab("Synthetic road"):
        with gr.Row():
            c = gr.Slider(-1, 1, value=0.0, step=0.1, label="Curvature"); sh = gr.Checkbox(label="Shadows + noise")
            sd = gr.Number(value=1, precision=0, label="Seed"); b = gr.Button("Generate and detect", variant="primary")
        with gr.Row():
            a = gr.Image(label="Input"); o = gr.Image(label="Detected lanes")
        m = gr.Textbox(label="Result"); b.click(synthetic, [c, sh, sd], [a, o, m])
    with gr.Tab("Your image"):
        i = gr.Image(type="numpy", label="Road image"); b2 = gr.Button("Detect", variant="primary")
        o2 = gr.Image(label="Detected lanes"); m2 = gr.Textbox(label="Result"); b2.click(uploaded, i, [o2, m2])

if __name__ == "__main__":
    demo.launch()
