#!/usr/bin/env python3
"""Export Shaper-optimized SVGs from a KiCad PCB file.

Usage:
    python tools/export_shaper_svg.py path/to/board.kicad_pcb [--out outname.svg] [--no-mirror-back]

Writes: out.svg, out-front.svg, out-back.svg next to input file (or in current dir when --out used).

===============================================================================
ATTRIBUTION:
Shaper Origin is a product of Shaper Tools and TTS Tooltechnic Systems 
(parent company of Festool). This tool is an independent exporter developed 
to enhance compatibility with Shaper Origin's SVG import capabilities and is 
not affiliated with or endorsed by Shaper Tools or TTS Tooltechnic Systems.

===============================================================================
AI ASSISTANCE NOTICE:
This tool was created with the assistance of GitHub Copilot (Claude Haiku 4.5)
to generate Shaper Origin-compatible SVG exports. The generated code has been
reviewed but users are STRONGLY RECOMMENDED to:
  1. Test the tool with your own PCB files before production use
  2. Verify that generated SVGs match your expectations
  3. Check that front/back separation and mirroring work correctly for your workflow
  4. Inspect the output in Shaper Origin's software before cutting
This tool is provided under the same GPLv3 license as the Stretch project.
===============================================================================
"""
import os
import sys
import argparse

# allow importing kiplug package (folder `Stretch`) when running from repo root
sys.path.insert(0, 'Stretch')

from kiplug.parser_base import ParserBase
from kiplug.board import Board
from bs4 import BeautifulSoup


def main():
    p = argparse.ArgumentParser(description='Export Shaper-friendly SVGs from a KiCad PCB')
    p.add_argument('pcb', help='Input .kicad_pcb file path')
    p.add_argument('--out', help='Base output filename (defaults to input basename + .svg)', default=None)
    # Python 3.9+ supports BooleanOptionalAction; fall back if not available
    try:
        p.add_argument('--mirror-back', action=argparse.BooleanOptionalAction, default=True,
                       help='Mirror (flip horizontally) the back-side SVG (default: True)')
    except Exception:
        # fallback: use --no-mirror-back to disable
        p.add_argument('--no-mirror-back', dest='mirror_back', action='store_false', default=True,
                       help='Do not mirror the back-side SVG')

    p.add_argument('--size', choices=['2x3','4x6','custom'], default=None,
                   help='Canvas size: 2x3 inches, 4x6 inches, or custom')
    p.add_argument('--width-mm', type=float, default=None, help='Custom canvas width in mm (used when --size custom)')
    p.add_argument('--height-mm', type=float, default=None, help='Custom canvas height in mm (used when --size custom)')
    p.add_argument('--config', choices=['single','double'], default='double', help='PCB configuration: single or double side')

    args = p.parse_args()

    pcb_path = args.pcb
    if not os.path.isfile(pcb_path):
        print('ERROR: input file not found:', pcb_path)
        sys.exit(2)

    if args.out:
        outfile = args.out
        outdir = os.path.dirname(outfile) or os.getcwd()
    else:
        base = os.path.splitext(os.path.basename(pcb_path))[0]
        outdir = os.path.dirname(pcb_path) or '.'
        outfile = os.path.join(outdir, base + '.svg')

    # parse PCB
    with open(pcb_path, 'r', encoding='utf-8') as f:
        sexp = ParserBase().parse_sexpression(f.read())

    board = Board()
    board.From_PCB(sexp)

    # full board
    svg_full = board.To_SVG()
    with open(outfile, 'wb') as f:
        f.write(svg_full)
    print('Wrote', outfile)

    # Determine target canvas size in mm if requested
    target_w = target_h = None
    if args.size == '2x3':
        # 2" x 3" -> convert to mm (1 in = 25.4 mm)
        target_w = 2.0 * 25.4
        target_h = 3.0 * 25.4
    elif args.size == '4x6':
        target_w = 4.0 * 25.4
        target_h = 6.0 * 25.4
    elif args.size == 'custom':
        if args.width_mm is None or args.height_mm is None:
            print('ERROR: --size custom requires --width-mm and --height-mm')
            sys.exit(2)
        target_w = float(args.width_mm)
        target_h = float(args.height_mm)

    def apply_canvas(svg_bytes, tgt_w, tgt_h):
        # Parse SVG, read original viewBox, wrap content to center in target canvas
        soup = BeautifulSoup(svg_bytes, 'html.parser')
        svg = soup.find('svg')
        if svg is None:
            return svg_bytes
        # read original viewBox or width/height
        vb = svg.get('viewBox')
        if vb:
            parts = [float(x) for x in vb.split()]
            vb_x, vb_y, vb_w, vb_h = parts
        else:
            # fallback to width/height attributes (assume  px->mm already set in To_SVG_Side)
            vb_x, vb_y = 0.0, 0.0
            vb_w = float(svg.get('width', tgt_w))
            if str(vb_w).endswith('mm'):
                vb_w = float(str(vb_w)[:-2])
            vb_h = float(svg.get('height', tgt_h))
            if str(vb_h).endswith('mm'):
                vb_h = float(str(vb_h)[:-2])

        # compute translation to center original content in target canvas
        tx = (tgt_w - vb_w) / 2.0 - vb_x
        ty = (tgt_h - vb_h) / 2.0 - vb_y

        # create a wrapper group with the translate
        wrapper = soup.new_tag('g')
        wrapper['transform'] = f'translate({tx},{ty})'

        # move existing children (except defs and metadata) into wrapper
        children = list(svg.contents)
        for child in children:
            if getattr(child, 'name', None) in ('defs','metadata'):
                continue
            try:
                wrapper.append(child.extract())
            except Exception:
                continue

        svg.append(wrapper)

        # set new viewBox and width/height
        svg['viewBox'] = f'0 0 {tgt_w} {tgt_h}'
        svg['width'] = f'{tgt_w}mm'
        svg['height'] = f'{tgt_h}mm'

        return str(soup).encode('utf-8')

    # front
    if args.config in ('double','single'):
        front_svg = board.To_SVG_Side('F', mirror=False)
        if target_w and target_h:
            front_svg = apply_canvas(front_svg, target_w, target_h)
        front_file = os.path.splitext(outfile)[0] + '-front.svg'
        with open(front_file, 'wb') as f:
            f.write(front_svg)
        print('Wrote', front_file)

    # back (mirror controlled by flag)
    if args.config == 'double':
        mirror_flag = getattr(args, 'mirror_back', True)
        back_svg = board.To_SVG_Side('B', mirror=mirror_flag)
        if target_w and target_h:
            back_svg = apply_canvas(back_svg, target_w, target_h)
        back_file = os.path.splitext(outfile)[0] + '-back.svg'
        with open(back_file, 'wb') as f:
            f.write(back_svg)
        print('Wrote', back_file)


if __name__ == '__main__':
    main()
