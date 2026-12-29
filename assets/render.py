"""Render the illustrated profile loop. Requires Python 3, Pillow and Inkscape."""
from pathlib import Path
from tempfile import TemporaryDirectory
import math
import subprocess
from PIL import Image

ROOT = Path(__file__).resolve().parent
template = (ROOT / "hero-template.svg.in").read_text()
messages = ["Exploring test coverage", "Validating API responses", "Reviewing release risks", "Learning with AI tools"]
frames = []
count = 32
with TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    for i in range(count):
        phase = 2 * math.pi * i / count
        blink = i in (9, 10, 25)
        eyes = 0.12 if blink else 1
        svg = (template.replace("BOB", f"{2 * math.sin(phase):.2f}")
               .replace("EYEY", f"{148 * (1-eyes):.2f}")
               .replace("EYES", str(eyes))
               .replace("DOT", f"{0.65 + 0.35 * math.cos(phase):.2f}")
               .replace("STATUS_TEXT", messages[i // 8])
               .replace("BAR", str(round(18 + 532 * ((i % 8) + 1) / 8))))
        src, png = tmp / "frame.svg", tmp / "frame.png"
        src.write_text(svg)
        subprocess.run(["inkscape", str(src), "--export-filename=" + str(png)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with Image.open(png) as image:
            canvas = Image.new("RGB", image.size, "#10182e")
            canvas.paste(image, mask=image.getchannel("A") if image.mode == "RGBA" else None)
            frames.append(canvas)
    # A shared palette keeps colors stable between frames.
    palette = frames[0].quantize(colors=192, method=Image.Quantize.MEDIANCUT)
    indexed = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
    indexed[0].save(ROOT / "profile-hero.gif", save_all=True, append_images=indexed[1:],
                    duration=140, loop=0, optimize=False, disposal=2)
