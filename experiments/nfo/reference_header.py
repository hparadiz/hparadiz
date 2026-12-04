"""Fit the supplied header once, then match it to the existing CP437 grid."""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
# The source is copied verbatim from Aku's attachment. Only the header is read.
CROP = (49, 16, 1005, 200)
WIDTH, HEIGHT = 632, 128
SCALE = WIDTH / (CROP[2] - CROP[0])
CELL = (4, 8)
COLS, ROWS = WIDTH//CELL[0], HEIGHT//CELL[1]
PALETTE = ''.join(c for c in bytes(range(32, 256)).decode('cp437') if c.isprintable())


def draw_header(font):
    image = Image.open(ROOT/'tribal-reference.png').convert('L').crop(CROP)
    ink = Image.fromarray(255-np.asarray(image))
    fitted = ink.resize((WIDTH*2, round(ink.height*SCALE*2)), Image.Resampling.LANCZOS)
    canvas = Image.new('L', (WIDTH*2, HEIGHT*2), 0)
    canvas.paste(fitted, (0, 0))
    glyphs = []
    for char in PALETTE:
        glyph = Image.new('L', (8, 16), 0)
        ImageDraw.Draw(glyph).text((0, 12), char, font=font, fill=255, anchor='ls')
        glyphs.append(np.asarray(glyph, dtype=np.float32).ravel()/255)
    glyphs = np.array(glyphs)
    target = np.asarray(canvas, dtype=np.float32)/255
    cells = target.reshape(ROWS, 16, COLS, 8).transpose(0, 2, 1, 3).reshape(-1, 128)
    edge = np.abs(np.diff(target, axis=0, prepend=target[:1])) + np.abs(np.diff(target, axis=1, prepend=target[:, :1]))
    weights = (1+3*edge).reshape(ROWS, 16, COLS, 8).transpose(0, 2, 1, 3).reshape(-1, 128)
    cost = weights @ (glyphs*glyphs).T - 2*(cells*weights) @ glyphs.T
    choices = np.argmin(cost, axis=1).reshape(ROWS, COLS)
    lines = [''.join(PALETTE[i] for i in row) for row in choices]
    (ROOT/'header.txt').write_text('\n'.join(lines)+'\n')
    (ROOT/'header.nfo').write_bytes(('\r\n'.join(lines)+'\r\n').encode('cp437'))
    (ROOT/'header-fit.json').write_text(json.dumps({
        'source': 'tribal-reference.png', 'source_crop': CROP,
        'source_scale': SCALE, 'cell': CELL, 'size': [WIDTH, HEIGHT],
    }, indent=2)+'\n')
    preview = Image.new('RGB', (WIDTH*2, HEIGHT*2), 'white')
    draw = ImageDraw.Draw(preview)
    for row, line in enumerate(lines):
        draw.text((0, row*16+12), line, font=font, fill='#0f0f0f', anchor='ls')
    preview.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS).save(ROOT/'header.png')
    return lines


if __name__ == '__main__':
    # Read the existing font loader without executing the profile build.
    build = ROOT/'build.py'
    namespace = {'__file__': str(build)}
    exec(build.read_text().split('PIXEL_FONT = pixel_font()')[0], namespace)
    for line in draw_header(namespace['pixel_font']()):
        print(line.rstrip())
