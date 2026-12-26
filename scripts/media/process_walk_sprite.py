from pathlib import Path
import json
from PIL import Image
from rembg import remove, new_session

root = Path(__file__).resolve().parents[2]
source_dir = root / 'assets' / 'source' / 'sprite-splits' / 'f883d3991deefb680f36ace2376e87b2'
output_dir = root / 'assets' / 'processed' / 'dog' / 'walk'
output_dir.mkdir(parents=True, exist_ok=True)
session = new_session('u2netp')
paths = []

for source_path in sorted(source_dir.glob('frame-*.jpg')):
    image = Image.open(source_path).convert('RGBA')
    cutout = remove(image, session=session, alpha_matting=False).convert('RGBA')
    alpha = cutout.getchannel('A').point(lambda value: value if value >= 35 else 0)
    cutout.putalpha(alpha)
    bbox = cutout.getbbox()
    if not bbox:
        continue
    cutout = cutout.crop(bbox)
    scale = min(360 / max(cutout.size), 1.0)
    if scale < 1:
        cutout = cutout.resize((round(cutout.width * scale), round(cutout.height * scale)), Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', (420, 420), (0, 0, 0, 0))
    canvas.alpha_composite(cutout, ((canvas.width - cutout.width) // 2, canvas.height - cutout.height - 18))
    destination = output_dir / f'walk-{len(paths) + 1:04d}.webp'
    canvas.save(destination, 'WEBP', quality=88, method=6)
    paths.append(f'dog/walk/{destination.name}')
    print(destination)

manifest_path = root / 'assets' / 'processed' / 'dog' / 'manifest.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
manifest['walk'] = paths
manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')
