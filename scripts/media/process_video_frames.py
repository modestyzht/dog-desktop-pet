from pathlib import Path
import json
import subprocess
from PIL import Image
from rembg import remove, new_session

root = Path(__file__).resolve().parents[2]
source = root / 'assets' / 'source' / 'raw'
cache = root / 'assets' / 'source' / 'video-frames'
out_root = root / 'assets' / 'processed' / 'dog'
cache.mkdir(parents=True, exist_ok=True)

videos = {
    'happy': ('18a87bcb6e43704c3fd04266f063540a.mp4', [0.8, 2.3, 3.8, 5.3]),
    'attention': ('8e4a8eb32a777e20ea0e9c5c76643ad8.mp4', [0.8, 2.3, 3.8, 5.3]),
}

session = new_session('u2netp')
manifest_path = out_root / 'manifest.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else {}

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
    canvas.save(destination, 'WEBP', quality=86, method=6)

for state, (video_name, times) in videos.items():
    video_path = source / video_name
    state_dir = out_root / state
    state_dir.mkdir(exist_ok=True)
    paths = []
    for index, timestamp in enumerate(times, start=1):
        frame_path = cache / f'{state}-{index:02d}.jpg'
        if not frame_path.exists():
            subprocess.run(['ffmpeg', '-y', '-ss', str(timestamp), '-i', str(video_path), '-frames:v', '1', '-q:v', '3', str(frame_path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        output_path = state_dir / f'{state}-{index:04d}.webp'
        make_frame(frame_path, output_path)
        paths.append(f'dog/{state}/{output_path.name}')
        print(output_path)
    manifest[state] = paths

manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')
print(manifest_path)
