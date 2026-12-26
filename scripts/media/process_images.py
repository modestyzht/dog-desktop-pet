from pathlib import Path
import sys
from PIL import Image
from rembg import remove, new_session

root = Path(__file__).resolve().parents[2]
source = root / 'assets' / 'source' / 'raw'
out_dir = root / 'assets' / 'processed' / 'dog'
out_dir.mkdir(parents=True, exist_ok=True)

image_states = {
    'idle': '503fe157d6ff45472e031e8772f72858.jpg',
    'attention': 'ed57fa533526e559bab53cf77fefde2e.jpg',
    'sit': 'c0b742a26815b0cf8b355d63036545b8.jpg',
    'sleep': '1f49de4f8a4e62bccb9161b20a75e4eb.jpg',
    'walk': '78b9bd4f0cb71f7afe2da0dc437d2670.jpg',
    'pet': 'af8515994dd40f299c430a9d5e732eae.jpg',
}

# The small model keeps local setup practical for the first prototype.
session = new_session('u2netp')

def make_frame(source_path: Path, destination: Path) -> None:
    source_image = Image.open(source_path).convert('RGBA')
    cutout = remove(source_image, session=session, alpha_matting=False).convert('RGBA')
    bbox = cutout.getbbox()
    if bbox:
        cutout = cutout.crop(bbox)
    max_side = max(cutout.size)
    scale = min(360 / max_side, 1.0)
    if scale < 1:
        cutout = cutout.resize((round(cutout.width * scale), round(cutout.height * scale)), Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', (420, 420), (0, 0, 0, 0))
    x = (canvas.width - cutout.width) // 2
    y = canvas.height - cutout.height - 18
    canvas.alpha_composite(cutout, (x, y))
    canvas.save(destination, 'WEBP', quality=88, method=6)

manifest = {}
for state, filename in image_states.items():
    source_path = source / filename
    if not source_path.exists():
        print(f'missing {source_path}', file=sys.stderr)
        continue
    state_dir = out_dir / state
    state_dir.mkdir(exist_ok=True)
    destination = state_dir / f'{state}-0001.webp'
    make_frame(source_path, destination)
    manifest[state] = [f'dog/{state}/{destination.name}']
    print(destination)

(out_dir / 'manifest.json').write_text(__import__('json').dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')
