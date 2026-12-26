from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[2]
jobs = [
    ('f883d3991deefb680f36ace2376e87b2.jpg', 4, 3, 24),
    ('0c01ce47574aa0f306682234b66f388e.jpg', 3, 3, 14),
]

for name, columns, rows, margin in jobs:
    source = root / 'assets' / 'source' / 'raw' / name
    image = Image.open(source).convert('RGB')
    width, height = image.size
    left, top = margin, margin
    right, bottom = width - margin, height - margin
    cell_width = (right - left) / columns
    cell_height = (bottom - top) / rows
    output_dir = root / 'assets' / 'source' / 'sprite-splits' / Path(name).stem
    output_dir.mkdir(parents=True, exist_ok=True)
    thumbnails = []

    for row in range(rows):
        for column in range(columns):
            x0 = round(left + column * cell_width) + 5
            y0 = round(top + row * cell_height) + 5
            x1 = round(left + (column + 1) * cell_width) - 5
            y1 = round(top + (row + 1) * cell_height) - 5
            crop = image.crop((x0, y0, x1, y1))
            crop.save(output_dir / f'frame-{row * columns + column + 1:02d}.jpg', quality=95)
            thumbnail = crop.copy()
            thumbnail.thumbnail((220, 220))
            thumbnails.append(thumbnail)

    contact = Image.new('RGB', (columns * 220, rows * 220), 'white')
    for index, thumbnail in enumerate(thumbnails):
        contact.paste(thumbnail, ((index % columns) * 220, (index // columns) * 220))
    contact.save(root / 'assets' / 'source' / 'sprite-splits' / f'{Path(name).stem}-contact.jpg', quality=92)
