"""Fit the reference ornament to CP437 glyphs at two character resolutions."""
import numpy as np
from PIL import Image, ImageDraw

PALETTE = ''.join(ch for ch in bytes(range(32, 256)).decode('cp437') if ch.isprintable())


def draw_divider(font, source):
    rgba = np.asarray(Image.open(source).convert('RGBA'), dtype=np.float32)
    coverage = rgba[:, :, 3] * (1 - rgba[:, :, :3].mean(axis=2) / 255)
    ink = Image.fromarray(coverage.astype(np.uint8))
    glyphs = []
    for ch in PALETTE:
        glyph = Image.new('L', (8, 16), 0)
        ImageDraw.Draw(glyph).text((0, 12), ch, font=font, fill=255, anchor='ls')
        glyphs.append(np.asarray(glyph, dtype=np.float32).ravel() / 255)
    glyphs = np.array(glyphs)
    def fit(cols, rows, reverse=False, image=ink):
        target = np.asarray(image.resize((cols * 8, rows * 16), Image.Resampling.LANCZOS), dtype=np.float32) / 255
        cells = target.reshape(rows, 16, cols, 8).transpose(0, 2, 1, 3).reshape(-1, 128)
        shapes = np.concatenate([glyphs, 1-glyphs]) if reverse else glyphs
        codes = [ord(ch) for ch in PALETTE]
        if reverse:codes += [-ord(ch) for ch in PALETTE]
        # Reverse-video glyphs cut white counters and channels out of black ink.
        # Give boundary pixels extra weight so both sides of a thin cut survive.
        edges = np.abs(np.diff(target, axis=0, prepend=target[:1])) + np.abs(np.diff(target, axis=1, prepend=target[:, :1]))
        weights = (1 + 3*edges).reshape(rows, 16, cols, 8).transpose(0, 2, 1, 3).reshape(-1, 128)
        costs = weights @ (shapes*shapes).T - 2*(cells*weights) @ shapes.T
        choices = np.argmin(costs, axis=1).reshape(rows, cols)
        return [[codes[i] for i in row] for row in choices]

    fine = fit(171, 42, reverse=True)
    # Size the existing drawing by its ink bounds, not transparent margins.
    patterns = {ord(ch): glyph.reshape(16, 8) for ch, glyph in zip(PALETTE, glyphs)}
    pixels = np.zeros((42*16, 171*8), dtype=np.uint8)
    for y, row in enumerate(fine):
        for x, code in enumerate(row):
            mask = patterns[abs(code)]
            if code<0:mask=1-mask
            pixels[y*16:(y+1)*16, x*8:(x+1)*8] = mask*255
    ys, xs = np.nonzero(pixels)
    bounds = int(xs.min()), int(ys.min()), int(xs.max()+1), int(ys.max()+1)
    left, top, right, bottom = bounds
    display_height = (bottom-top) * 632 / (right-left)
    rows = int(np.ceil(display_height/16))
    coarse_canvas = Image.new('L', (632, rows*16), 0)
    drawing = Image.fromarray(pixels[top:bottom, left:right])
    coarse_canvas.paste(drawing.resize((632, round(display_height)), Image.Resampling.LANCZOS))
    coarse = [''.join(chr(code) for code in row) for row in fit(79, rows, image=coarse_canvas)]
    return coarse, fine, bounds
