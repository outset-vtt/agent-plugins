"""Prepare a lossless WebP upload copy of an approved 8-bit RGB/RGBA PNG."""

import argparse
import hashlib
import io
from pathlib import Path

from PIL import Image, ImageOps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, help="new .webp file")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".webp":
        parser.error("Choose a new .webp output path.")

    with args.source.open("rb") as source:
        # PNG IHDR records the original bit depth. Pillow also opens 16-bit RGB as RGB.
        header = source.read(25)
        source.seek(0)
        with Image.open(source) as image:
            if (image.format != "PNG" or header[24:25] != b"\x08"
                    or image.mode not in ("RGB", "RGBA") or image.n_frames != 1):
                parser.error("This recipe handles single-frame, 8-bit RGB or RGBA PNGs.")
            profile = image.info.get("icc_profile", b"")
            pixels = ImageOps.exif_transpose(image).convert("RGBA")

    for quality, method in [(80, 4), (100, 6)]:
        buffer = io.BytesIO()
        pixels.save(buffer, "WEBP", lossless=True, exact=True, icc_profile=profile,
                    quality=quality, method=method)
        data = buffer.getvalue()
        if len(data) <= 2 * 1024 * 1024:
            break
    else:
        parser.exit(1, "Lossless WebP still exceeds the 2 MiB per-image limit.\n")

    with Image.open(io.BytesIO(data)) as upload:
        if (upload.size != pixels.size or upload.convert("RGBA").tobytes() != pixels.tobytes()
                or upload.info.get("icc_profile", b"") != profile):
            parser.exit(1, "The upload copy did not preserve the approved image.\n")
    try:
        with args.output.open("xb") as output:
            output.write(data)
    except FileExistsError:
        parser.exit(1, f"{args.output} already exists. Choose a new output path.\n")
    print(f"image/webp  {pixels.width}x{pixels.height}  {len(data)} bytes  "
          f"sha256={hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
