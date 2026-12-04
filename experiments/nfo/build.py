#!/usr/bin/env python3
"""A CP437 NFO and an SVG character shader. No script in the SVG output.

The 6D rotations are compiled into projected edge trajectories. In the image
viewer, SVG filters light the geometry, sample a 4x8 character grid, quantize
the light, and mask CP437 glyph tiles. These are geometry keys, not image frames.
"""
from pathlib import Path
import base64
import io
import math
import re
import struct
import zlib
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
COLS, ROWS = 79, 77
CW, CH = 8, 16
W, H = COLS * CW, ROWS * CH
DW, DH = 472, 304

def pixel_font():
    # Reconstruct the sfnt container from WOFF tables for Pillow. Rasterizing
    # this bitmap-style font at its native size avoids platform LCD fringes.
    source = (ROOT / 'ibm-vga-8x16.woff').read_bytes()
    count = struct.unpack_from('>H', source, 12)[0]
    power = 2**int(math.log2(count))
    header = source[4:8] + struct.pack('>HHHH',count,16*power,int(math.log2(power)),16*count-16*power)
    directory, content, offset = bytearray(),bytearray(),12+16*count
    for i in range(count):
        tag,start,compressed,size,checksum = struct.unpack_from('>4sIIII',source,44+i*20)
        table = source[start:start+compressed]
        if compressed < size: table = zlib.decompress(table)
        directory += struct.pack('>4sIII',tag,checksum,offset,size)
        padded = table + b'\0'*((-len(table))%4)
        content += padded
        offset += len(padded)
    return ImageFont.truetype(io.BytesIO(header+directory+content),16)

PIXEL_FONT = pixel_font()

def data_png(array):
    output = io.BytesIO()
    Image.fromarray(array).save(output, format='PNG')
    return 'data:image/png;base64,' + base64.b64encode(output.getvalue()).decode()

# Displacement field: every output pixel samples the center of its cell.
quantizer = np.zeros((8, 4, 4), dtype=np.uint8)
for y in range(8):
    for x in range(4):
        quantizer[y, x] = [int(128 + (1.5-x)*32), int(128 + (3.5-y)*32), 128, 255]

# Pixel patterns are the shading characters, not changing words or text paths.
glyphs = []
for level in range(5):
    bitmap = np.zeros((8, 4, 4), dtype=np.uint8)
    for y in range(8):
        for x in range(4):
            on = ((x == 1 and y == 5) if level == 0 else
                  ((x % 4 == (y % 2)*2) if level == 1 else
                   ((x+y) % 2 == 0) if level == 2 else
                   ((x % 4 != (y % 2)*2) if level == 3 else True)))
            bitmap[y, x] = [15, 15, 15, 255 if on else 0]
    glyphs.append(data_png(bitmap))

def projection(phase):
    dimensions = 6
    points = np.array([[1 if i & (1 << d) else -1 for d in range(dimensions)]
                       for i in range(1 << dimensions)], dtype=float)
    for a, b, speed in [(0,3,1), (1,4,2), (2,5,3)]:
        angle = phase * speed + (a+1)*.23
        c, s = math.cos(angle), math.sin(angle)
        pa, pb = points[:, a].copy(), points[:, b].copy()
        points[:, a], points[:, b] = c*pa-s*pb, s*pa+c*pb
    points = points[:, :3]  # Orthographic 6D -> 3D after rotating hidden axes in.
    for a, b, angle in [(0,2,.63), (1,2,.42), (0,1,.16)]:
        c, s = math.cos(angle), math.sin(angle)
        pa, pb = points[:, a].copy(), points[:, b].copy()
        points[:, a], points[:, b] = c*pa-s*pb, s*pa+c*pb
    scale = 5.8 / (5.8-points[:, 2])
    screen = points[:, :2] * scale[:, None] * 55
    screen[:, 0] += DW/2
    screen[:, 1] += DH/2
    return screen, points[:, 2]

poses = [projection(i/60*math.tau) for i in range(61)]
edges = [(i, i ^ (1 << j)) for i in range(64) for j in range(6) if i < (i ^ (1 << j))]

def demo_svg():
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{DW}" height="{DH}" viewBox="0 0 {DW} {DH}">',
           '<title>Untitled</title>', '<defs>',
           f'<filter id="ascii-shader" filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse" x="0" y="0" width="{DW}" height="{DH}" color-interpolation-filters="sRGB">',
           '<feMorphology in="SourceAlpha" operator="dilate" radius="1 1.5" result="solid"/>',
           '<feGaussianBlur in="solid" stdDeviation="2" result="height"/>',
           '<feDiffuseLighting in="height" surfaceScale="5" diffuseConstant=".8" lighting-color="#fff" result="diffuse"><feDistantLight azimuth="30" elevation="65"><animate attributeName="azimuth" from="30" to="390" dur="17s" repeatCount="indefinite"/></feDistantLight></feDiffuseLighting>',
           '<feSpecularLighting in="height" surfaceScale="5" specularConstant=".7" specularExponent="12" lighting-color="#fff" result="specular"><feDistantLight azimuth="30" elevation="60"><animate attributeName="azimuth" from="30" to="390" dur="17s" repeatCount="indefinite"/></feDistantLight></feSpecularLighting>',
           '<feComposite in="diffuse" in2="specular" operator="arithmetic" k2=".7" k3=".5" result="lit"/>',
           '<feComposite in="lit" in2="solid" operator="in" result="bounded"/>',
           '<feFlood flood-color="#000" result="black"/>',
           '<feComposite in="bounded" in2="black" operator="over" result="matte"/>',
           f'<feImage xlink:href="{data_png(quantizer)}" x="0" y="0" width="4" height="8" result="cell"/>',
           '<feTile in="cell" result="sampling"/>',
           '<feDisplacementMap in="matte" in2="sampling" scale="8" xChannelSelector="R" yChannelSelector="G" result="sampled"/>',
           '<feColorMatrix in="sampled" type="luminanceToAlpha" result="luminance"/>']
    # Zero intensity is blank. Five nonzero intensity bands select a glyph.
    for i, tile in enumerate(glyphs):
        table = ['0'] * 6
        table[i+1] = '1'
        out += [f'<feComponentTransfer in="luminance" result="band{i}"><feFuncA type="discrete" tableValues="{" ".join(table)}"/></feComponentTransfer>',
                f'<feImage xlink:href="{tile}" x="0" y="0" width="4" height="8" result="glyph{i}"/>',
                f'<feTile in="glyph{i}" result="tiled{i}"/>',
                f'<feComposite in="tiled{i}" in2="band{i}" operator="in" result="ink{i}"/>']
    out += ['<feMerge>' + ''.join(f'<feMergeNode in="ink{i}"/>' for i in range(5)) + '</feMerge>',
            '</filter></defs>', '<g filter="url(#ascii-shader)" fill="none" stroke="#fff" stroke-width="2.2">']
    for a, b in edges:
        paths = []
        opacity = []
        for points, depth in poses:
            x1,y1 = points[a];x2,y2 = points[b]
            paths.append(f'M{x1:.1f},{y1:.1f}L{x2:.1f},{y2:.1f}')
            opacity.append(f'{max(.35, min(1, .75 + (depth[a]+depth[b])*.07)):.2f}')
        out.append(f'<path d="{paths[0]}" opacity="{opacity[0]}"><animate attributeName="d" values="{";".join(paths)}" dur="36s" repeatCount="indefinite"/><animate attributeName="opacity" values="{";".join(opacity)}" dur="36s" repeatCount="indefinite"/></path>')
    out.append('</g></svg>')
    return '\n'.join(out)

demo = demo_svg()
(ROOT / 'hypercube.svg').write_text(demo)
print('hypercube', len(demo.encode()), 'bytes', len(edges), 'edges')

# Fit the attached ornament at one scale without changing profile geometry.
from reference_design import build_design
build_design(PIXEL_FONT, demo, poses, edges)
