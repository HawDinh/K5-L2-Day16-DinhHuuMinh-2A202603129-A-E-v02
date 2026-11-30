"""Generate a local contact sheet without grouping decisions or visual labels."""

import argparse
import io
from pathlib import Path
from tempfile import mkdtemp
from zipfile import ZipFile

from PIL import Image, ImageDraw

from lab_io import load_inputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, type=Path)
    args = parser.parse_args()
    samples, _, _ = load_inputs()
    if not samples:
        raise ValueError("No eligible samples")

    width, height = 704, 272
    sheet = Image.new("RGB", (2 * width, ((len(samples) + 1) // 2) * height), "white")
    draw = ImageDraw.Draw(sheet)
    with ZipFile(args.zip) as archive:
        for index, (sample, row) in enumerate(sorted(samples.items())):
            with Image.open(io.BytesIO(archive.read(row["source_item_id"]))) as image:
                image.thumbnail((width - 16, height - 20))
                x, y = index % 2 * width, index // 2 * height
                sheet.paste(image, (x + 8, y + 18))
                draw.text((x + 8, y + 2), sample, fill="black")
    path = Path(mkdtemp(prefix="day16-review-")) / "contact-sheet.png"
    sheet.save(path)
    print(path)


if __name__ == "__main__":
    main()
