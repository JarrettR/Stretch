# Original Stretch by JarrettR (https://github.com/JarrettR/Stretch)
# This fork adds Shaper Origin optimizations. Thanks to all past contributors.

import io, os
import sys

from bs4 import BeautifulSoup


import json
import math
import cmath

from datetime import datetime

import io, os
import sys

from bs4 import BeautifulSoup


import json
import math
import cmath

# AI ASSISTANCE NOTICE: The Run_Plugin method has been enhanced with AI assistance
# (GitHub Copilot) to generate Shaper-optimized front/back SVG files. Users are
# recommended to verify output files match expected behavior before production use.

#Running KiCad Linux vs. standalone requires different imports
# try:
    # # from .stretch import Board
    # from .parser_base import ParserBase
    # from .sexpressions_parser import parse_sexpression
    # from .sexpressions_writer import SexpressionWriter
# except:
    # # from stretch import Board
    # from parser_base import ParserBase
    # from sexpressions_parser import parse_sexpression
    # from sexpressions_writer import SexpressionWriter


# import stretch
# from .board import Board

# try:
#     from .board import Board
# except:
#     from board import Board


class SvgWrite(object):
    def __init__(self):
        print(os.path.dirname(os.path.realpath(__file__)) )
        currentdir = os.path.dirname(os.path.realpath(__file__))
        testdir = os.path.dirname(os.path.dirname(currentdir))
        self.filename_in = os.path.join(currentdir, 'tests', 'complex.kicad_pcb')
        # self.filename_in = os.path.join(currentdir, 'tests', 'simple.kicad_pcb')
        self.filename_json = os.path.join(testdir, 'tests', 'out.json')
        self.filename_svg = os.path.join(currentdir, 'tests', 'out.svg')
        self.filename_base = os.path.join(currentdir, 'tests', 'base.svg')
        
        self.hiddenLayers = []


    def Load(self, filename = None):
        
        # try:
            # from .sexpressions_parser import parse_sexpression
        # except:
            # from sexpressions_parser import parse_sexpression
        from .parser_base import ParserBase

        if filename is None:
            filename = self.filename_in

        with io.open(filename, 'r', encoding='utf-8') as f:
            sexpression = ParserBase().parse_sexpression(f.read())
        return sexpression

    def Convert(self, obj, save = False):
        js = json.dumps(obj)
        if save:
            with open(self.filename_json, 'w') as f:
                f.write(js)
        return js

    def Save(self, svg, filename = None):
        if filename is None:
            filename = self.filename_svg

        # dt = datetime.now()
        # ts = datetime.timestamp(dt)
        # timestamp = str(int(ts))

        # filename = filename + timestamp

        with open(filename, 'wb') as f:
            f.write(svg)

    def Print_Headings(self, dic):
        for item in dic:
            if type(item) is str:
                print(item)
            else:
                print(item[0])

    def Run_Standalone(self):
        # dic = self.Load()
        
        #Save JSON file, for development
        #self.Convert(dic, True)

        # with open(self.filename_base, "r") as f:
        #     contents = f.read()
        #     base = BeautifulSoup(contents, 'html.parser')
        

        board = Board()
        board.clear()
        board.From_PCB(dic)
        
        svg = board.To_SVG()

        self.Save(svg)

   
    def Run_Plugin(self, filename, outfilename):
        from .board import Board
        dic = self.Load(filename)
        # dic = self.Convert(dic, True)

        outfile = os.path.join(os.path.dirname(filename), outfilename)

        board = Board()
        board.From_PCB(dic)
        # Generate full board SVG (legacy) and also separate front/back files
        svg = board.To_SVG()
        self.Save(svg, outfile)

        # Also write Shaper-friendly front/back SVGs
        try:
            front_svg = board.To_SVG_Side('F')
            back_svg = board.To_SVG_Side('B', mirror=True)

            base, ext = os.path.splitext(outfile)
            front_file = base + '-front' + ext
            back_file = base + '-back' + ext

            self.Save(front_svg, front_file)
            self.Save(back_svg, back_file)
        except Exception as e:
            print('Could not generate side-specific SVGs:', e)


if __name__ == '__main__':
    e = SvgWrite()
    e.Run_Standalone()