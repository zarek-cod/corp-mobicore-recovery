"""Render a contact sheet using a sample of the original extracted artwork."""

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def font(name, size):
    return ImageFont.truetype(f'C:/Windows/Fonts/{name}.ttf', size)


root = Path(__file__).resolve().parents[1]
static = root / 'laboratory/static-analysis'
manifest = json.loads((static / 'rcc-desktop.json').read_text(encoding='utf-8'))
desktop = root / 'recovered-source/resources/desktop'
assets = {Path(item['resource']).name: desktop / item['file'] for item in manifest['resources']}
setup = root / 'laboratory/extracted/tmp'
samples = [
    ('Desktop', assets['logoappdesktop.png']),
    ('Desktop', assets['wordmark_transparent.png']),
    ('Instalador', setup / 'card_install.bmp'),
    ('Instalador', setup / 'logopcdesktop.bmp'),
]
canvas = Image.new('RGB', (1180, 690), '#eef2f6')
draw = ImageDraw.Draw(canvas)
draw.text((30, 24), 'Corp. MobiCore 1.0.2', fill='#17253a', font=font('segoeuib', 32))
draw.text((30, 71), 'Muestras de recursos extraídos del instalador y del ejecutable',
          fill='#33465c', font=font('segoeui', 21))
for index, (group, path) in enumerate(samples):
    x = 30 + index % 2 * 570
    y = 116 + index // 2 * 275
    with Image.open(path) as original:
        width, height = original.size
        preview = original.convert('RGBA')
    preview.thumbnail((500, 158))
    draw.rounded_rectangle((x, y, x + 550, y + 252), radius=12, fill='white', outline='#c7d0da')
    draw.rectangle((x + 16, y + 15, x + 534, y + 181), fill='#17253a' if index < 2 else '#dce3eb')
    canvas.paste(preview, (x + (550 - preview.width) // 2, y + 15 + (166 - preview.height) // 2), preview)
    draw.text((x + 16, y + 192), f'{group} · {path.name}', fill='#22334a', font=font('segoeuib', 18))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    draw.text((x + 16, y + 221), f'{width} × {height} px  ·  SHA-256 {digest[:16]}…',
              fill='#33465c', font=font('segoeui', 15))
canvas.save(static / 'captura-recursos.png')
