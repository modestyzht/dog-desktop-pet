"""Convert a transparent sprite sheet into aligned WebP animation frames.

Example
-------
python scripts/media/process_sprite_sheet.py assets/source/raw/blink-sheet.png \
  --action blink --columns 4 --rows 4

The original sheet stays under assets/source, which is intentionally ignored by
Git. Only the processed animation and the manifest entry are meant to be
published.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]


def resolve_path(path: Path) -> Path:
    return path if path.is_absolute() else ROOT / path


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="input PNG/JPG sprite sheet")
    parser.add_argument("--action", required=True, help="animation name, such as blink")
    parser.add_argument("--columns", type=int, required=True)
    parser.add_argument("--rows", type=int, required=True)
    parser.add_argument("--cell-margin", type=int, default=2, help="pixels to trim from every cell edge")
    parser.add_argument("--alpha-threshold", type=int, default=8, help="small alpha values become transparent")
    parser.add_argument("--output-size", type=int, default=420, help="square output canvas size")
    parser.add_argument("--max-subject-size", type=int, default=360, help="maximum subject dimension")
    parser.add_argument("--quality", type=int, default=90)
    parser.add_argument("--remove-background", action="store_true", help="use rembg for non-transparent sheets")
    return parser


def clean_alpha(image: Image.Image, threshold: int) -> Image.Image:
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    alpha = alpha.point(lambda value: value if value >= threshold else 0)
    rgba.putalpha(alpha)
    return rgba


def main() -> None:
    args = make_parser().parse_args()
    source_path = resolve_path(args.source)
    if not source_path.exists():
        raise SystemExit(f"source image not found: {source_path}")
    if args.columns < 1 or args.rows < 1:
        raise SystemExit("columns and rows must be positive")

    source = Image.open(source_path).convert("RGBA")
    cell_width = source.width / args.columns
    cell_height = source.height / args.rows

    remove = None
    session = None
    if args.remove_background:
        from rembg import new_session, remove as remove_background

        remove = remove_background
        session = new_session("u2netp")

    frames: list[Image.Image] = []
    for row in range(args.rows):
        for column in range(args.columns):
            x0 = round(column * cell_width) + args.cell_margin
            y0 = round(row * cell_height) + args.cell_margin
            x1 = round((column + 1) * cell_width) - args.cell_margin
            y1 = round((row + 1) * cell_height) - args.cell_margin
            frame = source.crop((x0, y0, x1, y1))
            if remove is not None:
                frame = remove(frame, session=session).convert("RGBA")
            frames.append(clean_alpha(frame, args.alpha_threshold))

    # Use one union crop for the whole animation. This keeps the character's
    # position stable when the eyes or tongue move between frames.
    union: tuple[int, int, int, int] | None = None
    for frame in frames:
        bbox = frame.getbbox()
        if bbox is None:
            continue
        if union is None:
            union = bbox
        else:
            union = (
                min(union[0], bbox[0]),
                min(union[1], bbox[1]),
                max(union[2], bbox[2]),
                max(union[3], bbox[3]),
            )
    if union is None:
        raise SystemExit("no visible pixels found in the sprite sheet")

    left, top, right, bottom = union
    subject_width = right - left
    subject_height = bottom - top
    scale = min(args.max_subject_size / max(subject_width, subject_height), 1.0)

    output_dir = ROOT / "assets" / "processed" / "dog" / args.action
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: list[str] = []
    for index, frame in enumerate(frames, start=1):
        cropped = frame.crop((left, top, right, bottom))
        if scale < 1:
            cropped = cropped.resize(
                (round(cropped.width * scale), round(cropped.height * scale)),
                Image.Resampling.LANCZOS,
            )
        canvas = Image.new("RGBA", (args.output_size, args.output_size), (0, 0, 0, 0))
        x = (args.output_size - cropped.width) // 2
        y = args.output_size - cropped.height - 18
        canvas.alpha_composite(cropped, (x, y))
        destination = output_dir / f"{args.action}-{index:04d}.webp"
        canvas.save(destination, "WEBP", quality=args.quality, method=6)
        paths.append(f"dog/{args.action}/{destination.name}")
        print(destination)

    manifest_path = ROOT / "assets" / "processed" / "dog" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    manifest[args.action] = paths
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(manifest_path)


if __name__ == "__main__":
    main()
