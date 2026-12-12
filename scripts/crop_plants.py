#!/usr/bin/env python3
"""Crop individual plants from phenotyping tray images (e.g. PSI RGB or
chlorophyll-fluorescence parameter images).

Each crop box is given as left,upper,right,lower in pixels. Repeat --box for
each plant on the tray.

Example:
    python crop_plants.py Tray_306_FC1_QY_max.png \
        --box 520,10,840,330 --box 300,10,620,330 --outdir crops
"""
import argparse
from pathlib import Path

from PIL import Image


def parse_box(text):
    box = tuple(int(v) for v in text.split(","))
    if len(box) != 4:
        raise argparse.ArgumentTypeError("box must be left,upper,right,lower")
    return box


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("images", nargs="+", help="tray image(s)")
    p.add_argument("--box", type=parse_box, action="append", required=True,
                   help="crop box left,upper,right,lower (repeat per plant)")
    p.add_argument("--outdir", default="crops")
    a = p.parse_args()

    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for path in a.images:
        image = Image.open(path)
        for i, box in enumerate(a.box, start=1):
            crop = image.crop(box)
            name = out / f"{Path(path).stem}_plant{i}.png"
            crop.save(name)
            print(f"Saved {name}")


if __name__ == "__main__":
    main()
