#!/usr/bin/env python3
"""Draw exercise illustrations and turn them into finished, numbered pictures.

  illustrate.py draw   SHEET.png "PROMPT" [--reference IMG] [--aspect 21:9] [--size 2K]
  illustrate.py edit   IN.png OUT.png "ONE CHANGE" [--aspect 16:9] [--size 1K]
  illustrate.py clean  IN.png OUT.png X0 Y0 X1 Y1     remove orange inside a box (fractions 0 to 1)
  illustrate.py finish SHEET.png OUT.webp PHASES [--row top|bottom]

draw and edit call the paid Gemini API and read the key from GEMINI_API_KEY.
"""
import argparse, base64, json, os, sys, urllib.error, urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-3-pro-image")
REFERENCE = Path(__file__).resolve().parent.parent / "assets" / "style-reference.png"
STYLE = """Draw a NEW picture in EXACTLY the drawing style of the attached image (ignore its exercise and poses, copy only the style): clean hand-inked physiotherapy illustration, crisp even dark slate outlines, white skin, a few fine muscle lines, flat light grey hair, blank face without eyes, nose drawing or mouth, bare chest, teal shorts, light grey sports shoes, pale teal ground shadow. The same athletic man in every figure. Apparatus in plain greys. Pure white background. No text, no numbers, no arrows, no frames, no dividing lines. Wide empty white space between the figures; figures never touch. Natural anatomy: two arms, two legs, five fingers. In one row all figures have the same size, the same camera view and the man faces the same direction. ONE soft watercolour orange patch (#F4A27C) ONLY on the muscle named below and nowhere else.
"""
KEEP = "Keep the drawing style, the man, his size and his position. Pure white background, no text. Change only this: "


def generate(image, out, text, aspect, size):
    data = base64.b64encode(Path(image).read_bytes()).decode()
    body = {"contents": [{"parts": [{"text": text}, {"inlineData": {"mimeType": "image/png", "data": data}}]}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect, "imageSize": size}}}
    headers = {"Content-Type": "application/json"}
    if os.environ.get("GEMINI_API_KEY"):  # optional: a proxy may add the key instead
        headers["x-goog-api-key"] = os.environ["GEMINI_API_KEY"]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), headers), timeout=180) as r:
            answer = json.load(r)
    except urllib.error.HTTPError as e:
        hint = {401: " Set GEMINI_API_KEY.", 403: " Set GEMINI_API_KEY.", 429: " Run fewer calls at once."}.get(e.code, "")
        sys.exit(f"Gemini API error {e.code}.{hint}\n{e.read().decode(errors='replace')[:500]}")
    parts = (answer.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
    images = [p["inlineData"]["data"] for p in parts if "inlineData" in p and not p.get("thought")]
    if not images:
        sys.exit("No image returned. Shorten or rephrase the prompt.")
    Path(out).write_bytes(base64.b64decode(images[-1]))


def clean(src, out, x0, y0, x1, y1):
    a = np.asarray(Image.open(src).convert("RGB")).astype(float)
    h, w = a.shape[:2]
    box = np.zeros((h, w), bool)
    box[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = True
    orange = box & (a[..., 0] - a[..., 2] > 14) & (a[..., 0] > 120)
    orange = box & (np.asarray(Image.fromarray((orange * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5))) > 0)
    light = np.clip((a[..., 0] - 70) / 110, 0, 1)[..., None]  # ink lines under the orange stay dark
    a[orange] = (254 * light + np.array([60.0, 68, 88]) * (1 - light))[orange]
    Image.fromarray(a.astype("uint8")).save(out)


def finish(sheet, out, phases, row=None):
    a = np.asarray(Image.open(sheet).convert("RGB")).copy()
    a[a.min(2) > 238] = 255
    if row:  # two exercises on one sheet: cut in the widest empty band near the middle
        h = len(a)
        ink = (a.min(2) < 225).sum(1)[int(h * .36):int(h * .64)]
        if ink.min() > 0:
            print("WARNING: the cut between the rows touches ink, check the result", file=sys.stderr)
        empty = np.where(ink == ink.min())[0]
        band = max(np.split(empty, np.where(np.diff(empty) > 1)[0] + 1), key=len)
        cut = int(h * .36) + int(band.mean())
        a = a[:cut] if row == "top" else a[cut:]
    ink = a.min(2) < 225
    x, y = np.where(ink.sum(0) > 1)[0], np.where(ink.sum(1) > 1)[0]
    if not len(x):
        sys.exit("The sheet is empty.")
    gaps = np.diff(x)
    i = np.sort(np.argsort(gaps)[len(gaps) - (phases - 1):])  # the widest gaps separate the figures
    if phases > 1 and gaps[i].min() < 8:
        print("WARNING: narrow gap between figures, check the result", file=sys.stderr)
    a = a[max(0, y[0] - 10):y[-1] + 12]
    figures = [Image.fromarray(a[:, max(0, l - 6):r + 7]) for l, r in zip([x[0], *x[i + 1]], [*x[i], x[-1]])]
    k = min(1, 640 / max(f.width for f in figures))
    figures = [f.resize((int(f.width * k), int(f.height * k)), Image.LANCZOS) for f in figures]
    top = 66 if phases > 1 else 0
    page = Image.new("RGB", (sum(f.width + 60 for f in figures), figures[0].height + top), "white")
    d, left = ImageDraw.Draw(page), 30
    for n, f in enumerate(figures, 1):
        page.paste(f, (left, top))
        if top:
            m = left + f.width / 2
            d.ellipse((m - 24, 8, m + 24, 56), fill=(38, 50, 64))
            d.text((m, 32), str(n), font=ImageFont.load_default(30), fill="white", anchor="mm")
        left += f.width + 60
    page.save(out, quality=90)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    c = s.add_parser("draw"); c.add_argument("out"); c.add_argument("prompt")
    c.add_argument("--reference", default=REFERENCE); c.add_argument("--aspect", default="21:9"); c.add_argument("--size", default="2K")
    c = s.add_parser("edit"); c.add_argument("src"); c.add_argument("out"); c.add_argument("prompt")
    c.add_argument("--aspect", default="16:9"); c.add_argument("--size", default="1K")
    c = s.add_parser("clean"); c.add_argument("src"); c.add_argument("out"); c.add_argument("box", type=float, nargs=4)
    c = s.add_parser("finish"); c.add_argument("sheet"); c.add_argument("out")
    c.add_argument("phases", type=int, choices=range(1, 7)); c.add_argument("--row", choices=["top", "bottom"])
    a = p.parse_args()
    if a.cmd == "draw": generate(a.reference, a.out, STYLE + a.prompt, a.aspect, a.size)
    elif a.cmd == "edit": generate(a.src, a.out, KEEP + a.prompt, a.aspect, a.size)
    elif a.cmd == "clean": clean(a.src, a.out, *a.box)
    else: finish(a.sheet, a.out, a.phases, a.row)


if __name__ == "__main__":
    main()
