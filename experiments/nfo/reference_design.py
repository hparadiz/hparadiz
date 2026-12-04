"""Compose only the attached ornament, at the header's single fixed scale."""
from pathlib import Path
from html import escape
import base64
import json
import re
import numpy as np
from PIL import Image, ImageDraw
from reference_header import CROP, SCALE, PALETTE

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 632, 1376
FACTOR = 2


def build_design(font, demo, poses, edges):
    source = Image.fromarray(255-np.asarray(Image.open(ROOT/'tribal-reference.png').convert('L')))
    canvas = np.zeros((HEIGHT*FACTOR, WIDTH*FACTOR), dtype=np.uint8)
    placements = []


    def place(name, box, x, y, clip=None):
        # Every crop uses the identical source-to-page scale, in both axes.
        crop = source.crop(box)
        size = (round(crop.width*SCALE*FACTOR), round(crop.height*SCALE*FACTOR))
        image = np.asarray(crop.resize(size, Image.Resampling.LANCZOS))
        x, y = round(x*FACTOR), round(y*FACTOR)
        l, t, r, b = (0, 0, WIDTH*FACTOR, HEIGHT*FACTOR)
        if clip is not None: l, t, r, b = [round(v*FACTOR) for v in clip]
        l, t, r, b = max(l, x), max(t, y), min(r, x+size[0]), min(b, y+size[1])
        canvas[t:b, l:r] = np.maximum(canvas[t:b, l:r], image[t-y:b-y, l-x:r-x])
        placements.append({'part': name, 'crop': box, 'scale': SCALE,
                           'position': [x/FACTOR, y/FACTOR], 'clip': clip})


    place('header', CROP, 0, 0)
    left_box, right_box = (39, 200, 270, 1246), (783, 200, 1018, 1246)
    body_height = (left_box[3]-left_box[1])*SCALE
    for number, y in enumerate((128, 128+body_height)):
        place(f'left-{number}', left_box, 80-(left_box[2]-left_box[0])*SCALE,
              y, (0, 128, 80, 1192))
        place(f'right-{number}', right_box, 552, y, (552, 128, 632, 1192))
    middle_box = (150, 674, 901, 986)
    place('divider', middle_box, (WIDTH-(middle_box[2]-middle_box[0])*SCALE)/2, 640)
    footer_box = (40, 1234, 1018, 1404)
    place('footer', footer_box, (WIDTH-(footer_box[2]-footer_box[0])*SCALE)/2, 1192)

    glyphs = []
    for char in PALETTE:
        bitmap = Image.new('L', (8, 16), 0)
        ImageDraw.Draw(bitmap).text((0, 12), char, font=font, fill=255, anchor='ls')
        glyphs.append(np.asarray(bitmap, dtype=np.float32).ravel()/255)
    glyphs = np.array(glyphs)


    def fit(ink, cols, rows):
        target = np.asarray(ink.resize((cols*8, rows*16), Image.Resampling.LANCZOS), dtype=np.float32)/255
        cells = target.reshape(rows, 16, cols, 8).transpose(0, 2, 1, 3).reshape(-1, 128)
        edges = np.abs(np.diff(target, axis=0, prepend=target[:1])) + np.abs(np.diff(target, axis=1, prepend=target[:, :1]))
        weights = (1+3*edges).reshape(rows, 16, cols, 8).transpose(0, 2, 1, 3).reshape(-1, 128)
        choices = np.empty(len(cells), dtype=np.uint16)
        for start in range(0, len(cells), 2048):
            cell, weight = cells[start:start+2048], weights[start:start+2048]
            cost = weight @ (glyphs*glyphs).T - 2*(cell*weight) @ glyphs.T
            choices[start:start+len(cell)] = np.argmin(cost, axis=1)
        return [''.join(PALETTE[i] for i in row) for row in choices.reshape(rows, cols)]


    ink = Image.fromarray(canvas)
    fine = fit(ink, 158, 172)
    grid = [list(row) for row in fit(ink, 79, 86)]
    copy = []


    def write(row, text, col=None):
        if col is None: col = (79-len(text))//2
        grid[row][col:col+len(text)] = text
        copy.append((row, col, text))


    write(8, 'a k u   /   h e n r y   p a r a d i z')
    write(12, '.::  W O R K S   I N   P R O G R E S S  ::.')
    write(14, 'Engineer....: Henry Paradiz    System..: Gentoo / KDE', 12)
    write(15, 'Work........: SRE @ Etsy       Base....: Southern CA', 12)
    write(16, 'Code........: Rust / C / PHP   Writing.: technex.us', 12)
    write(18, '─ · ─────────────────────────────────────────── · ─')
    write(60, '.::  C U R R E N T   B U I L D S  ::.')
    write(62, 'ARTEMIS BASE  Lunar terrain, light, machines, a base.', 12)
    write(63, 'NAVI          Memory, a body, perception and a voice.', 12)
    write(64, 'LINUX         eBPF tools, kernels, KDE, phone auth.', 12)
    write(65, 'DIVERGENCE    The PHP framework that runs my blog.', 12)
    write(66, 'EVEMON', 12)
    write(67, 'Also: radio experiments, rendering, music, hardware.', 12)
    write(69, 'I like making my computers do exactly what I want.', 12)
    write(71, 'github.com/hparadiz   /   technex.us')
    write(84, '- -- ---[ still having fun building things ]--- -- -')

    # Keep the existing static and animated cube verbatim.
    points, depth = poses[0]
    for a, b in edges:
        length = max(2, int(np.linalg.norm(points[a]-points[b])))
        for t in np.linspace(0, 1, length):
            point = points[a]*(1-t)+points[b]*t
            x, y = int(point[0]/8)+10, int(point[1]/16)+20
            if 10<=x<69 and 20<=y<39:
                shade = max(0, min(4, int(2+depth[a]*(1-t)+depth[b]*t)))
                grid[y][x] = '.░▒▓█'[shade]
    lines = [''.join(row).rstrip() for row in grid]
    (ROOT/'hparadiz.txt').write_text('\n'.join(lines)+'\n')
    (ROOT/'hparadiz.nfo').write_bytes(('\r\n'.join(lines)+'\r\n').encode('cp437'))
    (ROOT/'tribal-art.txt').write_text('\n'.join(fine)+'\n')
    (ROOT/'tribal-placement.json').write_text(json.dumps(placements, indent=2)+'\n')
    font_data = base64.b64encode((ROOT/'ibm-vga-8x16.woff').read_bytes()).decode()
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="nfo-title nfo-description">',
           '<title id="nfo-title">Henry Paradiz — HPARADIZ.NFO</title>',
           '<desc id="nfo-description">An ornate monochrome NFO with an animated abstract form. Henry Paradiz, SRE at Etsy, builds Artemis Base, Navi, Linux tools, and Divergence.</desc>',
           '<metadata>Ornament converted directly from the supplied image. IBM VGA font by VileR, https://int10h.org/oldschool-pc-fonts/, CC BY-SA 4.0.</metadata>',
           f'<style>@font-face{{font-family:NFO;src:url(data:font/woff;base64,{font_data}) format("woff")}}text{{font-family:NFO,monospace;font-weight:400;white-space:pre}}</style>',
           f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#fff"/>',
           '<g id="ornament" fill="#0f0f0f" font-size="8" aria-hidden="true">']
    for row, line in enumerate(fine):
        if line.strip(): out.append(f'<text x="0" y="{row*8+6}" textLength="632" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(line)}</text>')
    out.append('</g><g id="profile-copy" fill="#0f0f0f" font-size="16">')
    for row, col, line in copy:
        out.append(f'<text x="{col*8}" y="{row*16+12}" textLength="{len(line)*8}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(line)}</text>')
    out.append('</g>')
    out.append(demo.replace('width="472" height="304"', 'x="80" y="320" width="472" height="304"', 1))
    out.append('</svg>')
    full = '\n'.join(out)
    (ROOT/'hparadiz.svg').write_text(full)
    (ROOT/'hparadiz-still.svg').write_text(re.sub(r'<animate\b[^>]*/>', '', full))
    preview = (ROOT/'preview.template.html').read_text()
    for token, name in [('MOTION_SVG', 'hparadiz.svg'), ('STILL_SVG', 'hparadiz-still.svg')]:
        preview = preview.replace(token, base64.b64encode((ROOT/name).read_bytes()).decode())
    (ROOT/'preview.html').write_text(preview)
    print('All pieces use source scale', SCALE, '; original content and cube coordinates retained.')
