import json
from pathlib import Path

directory = Path(__file__).resolve().parent / 'sources/root/ocr'
for path in sorted(directory.glob('*.json')):
    rows = sorted(json.loads(path.read_text()), key=lambda row: (round(row['y'] * 100), row['x']))
    path.with_suffix('.txt').write_text('\n'.join(row['text'] for row in rows))
    print(path.stem)
    print(path.with_suffix('.txt').read_text())
