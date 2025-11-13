# Original Stretch by JarrettR (https://github.com/JarrettR/Stretch)
# This fork adds Shaper Origin optimizations. Thanks to all past contributors.


import sys


from bs4 import BeautifulSoup

# AI ASSISTANCE NOTICE: The To_SVG_Side() method has been created with AI assistance
# (GitHub Copilot) to generate side-specific SVGs with transform flattening, style
# normalization, and optional mirroring for Shaper Origin optimization. Users should
# verify that flattened transforms and normalized styles work correctly for their PCBs.
    
import json
from .svgpath import parse_path

from .arc import Arc
from .circle import Circle
from .curve import Curve
from .layers import Layers
from .line import Line
from .metadata import Metadata
from .module import Module
from .pad import Pad
from .poly import Poly
from .segment import Segment
from .text import Text
from .via import Via
from .zone import Zone

#https://github.com/KiCad/kicad-source-mirror/blob/93466fa1653191104c5e13231dfdc1640b272777/pcbnew/plugins/kicad/pcb_parser.cpp#L533

# kicad_pcb
# version
# host
# general
# page
# title_block
# layers
# setup
# net
# net_class
# module
# dimension
# gr_line
# gr_arc
# gr_text
# segment
# via
# zone

#Prettifies SVG output, but messes up text field spacing
debug = False

class Board(object):

    def __init__(self):
        self.clear()

    def clear(self):
        self.general = ''
        self.paper = ''
        self.title_block = ''


        self.layers = Layers()
        # self.layers = ''
        self.setup = ''
        self.property = ''
        self.net = ''
        self.net_class = ''
        self.gr_arc = []
        self.gr_curve = []
        self.gr_line = []
        self.gr_poly = []
        self.gr_circle = []
        self.gr_rect = []
        self.gr_text = []
        self.gr_dimension = []
        self.module = []
        self.footprint = []
        self.segment = []
        self.arc = []
        self.group = ''
        self.via = []
        self.zone = []
        self.target = ''
        self.metadata = []
        
        
    def From_PCB(self, pcb):
    
        for item in pcb:
            if type(item) is str:
                print(item)
            else:
            
                if item[0] == 'layers':
                    self.layers = Layers()
                    self.layers.From_PCB(item)
                    
                elif item[0] == 'footprint':
                    # This is the new name of modules
                    # KiCad 6 supports "module" as a legacy option
                    # So that's what we will use.
                    module = Module()
                    module.From_PCB(item)
                    self.module.append(module)
                    
                elif item[0] == 'module':
                    module = Module()
                    module.From_PCB(item)
                    self.module.append(module)

                elif item[0] == 'segment':
                    segment = Segment()
                    segment.From_PCB(item)
                    self.segment.append(segment)
                    
                elif item[0] == 'arc':
                    arc = Arc()
                    arc.From_PCB(item)
                    self.arc.append(arc)
                    
                elif item[0] == 'gr_arc':
                    arc = Arc()
                    arc.From_PCB(item)
                    self.gr_arc.append(arc)
                    
                elif item[0] == 'gr_line':
                    line = Line()
                    line.From_PCB(item)
                    self.gr_line.append(line)
                    
                elif item[0] == 'gr_circle':
                    circle = Circle()
                    circle.From_PCB(item)
                    self.gr_circle.append(circle)
                    
                elif item[0] == 'gr_poly':
                    poly = Poly()
                    poly.From_PCB(item)
                    self.gr_poly.append(poly)
                    
                elif item[0] == 'gr_curve':
                    curve = Curve()
                    curve.From_PCB(item)
                    self.gr_curve.append(curve)
                    
                elif item[0] == 'gr_text':
                    text = Text()
                    text.From_PCB(item)
                    self.gr_text.append(text)
                    # tag = BeautifulSoup(self.Convert_Gr_Text_To_SVG(item, i), 'html.parser')
                    # layer = tag.find('text')['layer']
                    # base.svg.find('g', {'inkscape:label': layer}, recursive=False).append(tag)

                elif item[0] == 'zone':
                    zone = Zone()
                    zone.From_PCB(item)
                    self.zone.append(zone)

                elif item[0] == 'via':
                    via = Via()
                    via.From_PCB(item)
                    self.via.append(via)
                    
                else:
                    # Numeric non-integer has to be tricked
                    if item[0] == 'generator_version':
                        item[1] = str(item[1]) + ' '
                    self.metadata.append(item)

                   
    def To_PCB(self):
        pcb = ['kicad_pcb']
        pcb += self.metadata

        pcb.append(self.layers.To_PCB())
        
        for item in self.module:
            pcb.append(item.To_PCB())
        
        for item in self.segment:
            pcb.append(item.To_PCB())
        
        for item in self.arc:
            pcb.append(item.To_PCB())
        
        for item in self.gr_arc:
            pcb.append(item.To_PCB())
        
        for item in self.gr_line:
            pcb.append(item.To_PCB())
        
        for item in self.gr_circle:
            pcb.append(item.To_PCB())
        
        for item in self.gr_poly:
            pcb.append(item.To_PCB())
        
        for item in self.gr_curve:
            pcb.append(item.To_PCB())
        
        for item in self.gr_text:
            pcb.append(item.To_PCB())
        
        for item in self.zone:
            pcb.append(item.To_PCB())

        for item in self.via:
            pcb.append(item.To_PCB())


        # print(pcb)
        return pcb
           
                    
    def To_SVG(self):

        base = BeautifulSoup(base_proto, 'html.parser')

        base.svg.append(BeautifulSoup('<kicad />', 'html.parser'))


        layers = self.layers.To_SVG()
       
        for layer in layers:
            tag = BeautifulSoup(layer, 'html.parser')
            base.svg.append(tag)
                             
        hiddenLayers = []
        for layer in self.layers.layer:
            if 'hide' in layer[2:]:
                hiddenLayers.append(layer[1])

        base.svg.append(BeautifulSoup('<g inkscape:label="Vias" inkscape:groupmode="layer" type="layervia" user="True" />', 'html.parser'))
        base.svg.append(BeautifulSoup('<g inkscape:label="Modules" inkscape:groupmode="layer" type="module" user="True" />', 'html.parser'))
        base.svg.append(BeautifulSoup('<g inkscape:label="Zones" inkscape:groupmode="layer" type="layerzone" user="True" />', 'html.parser'))


        for item in self.segment:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            layer = item.layer
            
            if base.svg.find('g', {'inkscape:label': layer}, recursive=False):
                base.svg.find('g', {'inkscape:label': layer}, recursive=False).append(tag)
            else:
                print(base.svg)
                print('---')
                print(layer)
                print('---')
                print(base.svg.find('g', {'inkscape:label': layer}, recursive=False))
                print(base.svg.find('g', {'inkscape:label': layer}, recursive=True))
                print('--->')
                        
        for item in self.arc:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            layer = item.layer
            base.svg.find('g', {'inkscape:label': layer}, recursive=False).append(tag)
            
        for item in self.module:
            tag = item.To_SVG(hiddenLayers = hiddenLayers)
            # layer = item.layer
            # print(base.svg)
            # print('---')
            # print(base.svg.find('g', {'inkscape:label': 'Modules'}, recursive=False))
            if base.svg.find('g', {'inkscape:label': 'Modules'}, recursive=False):
                base.svg.find('g', {'inkscape:label': 'Modules'}, recursive=False).append(tag)
            else:
                print(base.svg)
                print('---')
                print(base.svg.find('g', {'inkscape:label': 'Modules'}, recursive=False))
                print(base.svg.find('g', {'inkscape:label': 'Modules'}, recursive=True))
                print('--->')

            # try:
            #     base.svg.find('g', {'inkscape:label': 'Modules'}, recursive=False).append(tag)
            # except:
            #     print(base.svg)
            #     print('---')
            #     print(base.svg.find('g', {'inkscape:label': 'Modules'}, recursive=False))

            
        for item in self.gr_poly:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            layer = item.layer
            base.svg.find('g', {'inkscape:label': layer}, recursive=False).append(tag)
            
        for item in self.gr_line:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            layer = item.layer
            base.svg.find('g', {'inkscape:label': layer}, recursive=False).append(tag)
                        
        for item in self.gr_arc:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            layer = item.layer
            base.svg.find('g', {'inkscape:label': layer}, recursive=False).append(tag)
            
        for item in self.gr_curve:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            layer = item.layer
            base.svg.find('g', {'inkscape:label': layer}, recursive=False).append(tag)
            
        for item in self.gr_circle:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            layer = item.layer
            base.svg.find('g', {'inkscape:label': layer}, recursive=False).append(tag)
            
        for item in self.gr_text:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            layer = item.layer
            base.svg.find('g', {'inkscape:label': layer}, recursive=False).append(tag)
        
        for item in self.via:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            base.svg.find('g', {'inkscape:label': 'Vias'}, recursive=False).append(tag)
        
        for item in self.zone:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            base.svg.find('g', {'inkscape:label': 'Zones'}, recursive=False).append(tag)
                
        for item in self.metadata:
            tag = BeautifulSoup(Metadata().To_SVG(item), 'html.parser')
            base.svg.kicad.append(tag)
    
        if debug == True:
            svg = base.prettify("utf-8")
        else:
            svg = base.encode()
        
        return svg


    def To_SVG_Side(self, side, mirror=False):
        """Generate an SVG containing only layers and modules for one side.
        `side` should be 'F' for front or 'B' for back. This produces a
        minimized SVG suitable for further post-processing (e.g. Shaper).
        """
        base = BeautifulSoup(base_proto, 'html.parser')

        # append only the layers that match the requested side
        for item in self.layers.layer:
            name = item[1]
            if not name.startswith(side + '.'):
                continue

            hiddenlayer = ''
            if 'hide' in item[2:]:
                hiddenlayer = "style=display:none "

            parameters = '<g '
            parameters += 'inkscape:label="' + item[1] + '" '
            parameters += 'inkscape:groupmode="layer" '
            parameters += hiddenlayer
            parameters += 'id="layer' + item[0] + '"'
            parameters += ' number="' + item[0] + '"'
            parameters += ' attribs="' + ','.join(item[2:]) + '"'
            parameters += '/>'

            tag = BeautifulSoup(parameters, 'html.parser')
            base.svg.append(tag)

        # create Vias/Modules/Zones containers
        base.svg.append(BeautifulSoup('<g inkscape:label="Vias" inkscape:groupmode="layer" type="layervia" user="True" />', 'html.parser'))
        base.svg.append(BeautifulSoup('<g inkscape:label="Modules" inkscape:groupmode="layer" type="module" user="True" />', 'html.parser'))
        base.svg.append(BeautifulSoup('<g inkscape:label="Zones" inkscape:groupmode="layer" type="layerzone" user="True" />', 'html.parser'))

        hiddenLayers = []
        for layer in self.layers.layer:
            if 'hide' in layer[2:]:
                hiddenLayers.append(layer[1])

        # Append graphics objects, but only those that belong to this side
        for item in self.segment:
            if item.layer.startswith(side + '.'):
                tag = BeautifulSoup(item.To_SVG(), 'html.parser')
                base.svg.find('g', {'inkscape:label': item.layer}, recursive=False).append(tag)

        for item in self.arc:
            if item.layer.startswith(side + '.'):
                tag = BeautifulSoup(item.To_SVG(), 'html.parser')
                base.svg.find('g', {'inkscape:label': item.layer}, recursive=False).append(tag)

        for item in self.module:
            # module's To_SVG sets the 'layer' attribute on the group
            if item.layer.startswith(side + '.'):
                tag = item.To_SVG(hiddenLayers = hiddenLayers)
                if base.svg.find('g', {'inkscape:label': 'Modules'}, recursive=False):
                    base.svg.find('g', {'inkscape:label': 'Modules'}, recursive=False).append(tag)

        for item in self.gr_poly:
            if item.layer.startswith(side + '.'):
                tag = BeautifulSoup(item.To_SVG(), 'html.parser')
                base.svg.find('g', {'inkscape:label': item.layer}, recursive=False).append(tag)

        for item in self.gr_line:
            if item.layer.startswith(side + '.'):
                tag = BeautifulSoup(item.To_SVG(), 'html.parser')
                base.svg.find('g', {'inkscape:label': item.layer}, recursive=False).append(tag)

        for item in self.gr_arc:
            if item.layer.startswith(side + '.'):
                tag = BeautifulSoup(item.To_SVG(), 'html.parser')
                base.svg.find('g', {'inkscape:label': item.layer}, recursive=False).append(tag)

        for item in self.gr_curve:
            if item.layer.startswith(side + '.'):
                tag = BeautifulSoup(item.To_SVG(), 'html.parser')
                base.svg.find('g', {'inkscape:label': item.layer}, recursive=False).append(tag)

        for item in self.gr_circle:
            if item.layer.startswith(side + '.'):
                tag = BeautifulSoup(item.To_SVG(), 'html.parser')
                base.svg.find('g', {'inkscape:label': item.layer}, recursive=False).append(tag)

        for item in self.gr_text:
            if item.layer.startswith(side + '.'):
                tag = BeautifulSoup(item.To_SVG(), 'html.parser')
                base.svg.find('g', {'inkscape:label': item.layer}, recursive=False).append(tag)

        # Vias are included on both sides by default
        for item in self.via:
            tag = BeautifulSoup(item.To_SVG(), 'html.parser')
            base.svg.find('g', {'inkscape:label': 'Vias'}, recursive=False).append(tag)

        for item in self.zone:
            # zones have a layer attribute
            if item.layer.startswith(side + '.'):
                tag = BeautifulSoup(item.To_SVG(), 'html.parser')
                base.svg.find('g', {'inkscape:label': 'Zones'}, recursive=False).append(tag)

        # metadata retained under <kicad>
        for item in self.metadata:
            tag = BeautifulSoup(Metadata().To_SVG(item), 'html.parser')
            base.svg.kicad.append(tag)

        # Compute tight bounding box for all drawable elements (in mm)
        def parse_transform(transform):
            # Returns affine matrix [[a,c,e],[b,d,f]] for x' = a*x + c*y + e
            import re, math
            if not transform:
                return [[1,0,0],[0,1,0]]
            # identity
            M = [[1,0,0],[0,1,0]]
            toks = re.findall(r'(\w+)\([^)]*\)', transform)
            # iterate in order
            for func, args in re.findall(r'(\w+)\(([^)]*)\)', transform):
                parts = [float(x) for x in re.split('[,\s]+', args.strip()) if x!='']
                if func == 'translate':
                    tx = parts[0]
                    ty = parts[1] if len(parts) > 1 else 0.0
                    T = [[1,0,tx],[0,1,ty]]
                elif func == 'rotate':
                    angle = math.radians(parts[0])
                    cos = math.cos(angle)
                    sin = math.sin(angle)
                    if len(parts) > 2:
                        cx = parts[1]
                        cy = parts[2]
                        # translate(cx,cy) * R * translate(-cx,-cy)
                        T1 = [[1,0,cx],[0,1,cy]]
                        R = [[cos,-sin,0],[sin,cos,0]]
                        T2 = [[1,0,-cx],[0,1,-cy]]
                        # compose: T1 * R * T2
                        def mul(A,B):
                            return [[A[0][0]*B[0][0]+A[0][1]*B[1][0], A[0][0]*B[0][1]+A[0][1]*B[1][1], A[0][0]*B[0][2]+A[0][1]*B[1][2]+A[0][2]],
                                    [A[1][0]*B[0][0]+A[1][1]*B[1][0], A[1][0]*B[0][1]+A[1][1]*B[1][1], A[1][0]*B[0][2]+A[1][1]*B[1][2]+A[1][2]]]
                        T = mul(mul(T1,R),T2)
                    else:
                        T = [[cos,-sin,0],[sin,cos,0]]
                elif func == 'scale':
                    sx = parts[0]
                    sy = parts[1] if len(parts)>1 else sx
                    T = [[sx,0,0],[0,sy,0]]
                else:
                    # unknown transform: ignore
                    T = [[1,0,0],[0,1,0]]
                # compose M = T * M
                A = [[T[0][0]*M[0][0]+T[0][1]*M[1][0], T[0][0]*M[0][1]+T[0][1]*M[1][1], T[0][0]*M[0][2]+T[0][1]*M[1][2]+T[0][2]],
                     [T[1][0]*M[0][0]+T[1][1]*M[1][0], T[1][0]*M[0][1]+T[1][1]*M[1][1], T[1][0]*M[0][2]+T[1][1]*M[1][2]+T[1][2]]]
                M = A
            return M

        def apply_matrix(M, x, y):
            x2 = M[0][0]*x + M[0][1]*y + M[0][2]
            y2 = M[1][0]*x + M[1][1]*y + M[1][2]
            return x2, y2

        import math
        # Preprocess SVG: flatten transforms into coordinates, normalize styles,
        # and remove text elements (not needed for CNC).
        def formatf(v):
            return ('%.6f' % v).rstrip('0').rstrip('.')

        for text_tag in base.svg.find_all('text'):
            text_tag.decompose()

        for tag in base.svg.find_all(['path','rect','circle','ellipse','line']):
            # build cumulative transform matrix M for this element
            M = [[1,0,0],[0,1,0]]
            ancestor = tag
            while ancestor is not None and getattr(ancestor, 'name', None) != 'svg':
                if ancestor.has_attr('transform'):
                    T = parse_transform(ancestor['transform'])
                    A = [[T[0][0]*M[0][0]+T[0][1]*M[1][0], T[0][0]*M[0][1]+T[0][1]*M[1][1], T[0][0]*M[0][2]+T[0][1]*M[1][2]+T[0][2]],
                         [T[1][0]*M[0][0]+T[1][1]*M[1][0], T[1][0]*M[0][1]+T[1][1]*M[1][1], T[1][0]*M[0][2]+T[1][1]*M[1][2]+T[1][2]]]
                    M = A
                ancestor = ancestor.parent

            # Apply matrix to element coordinates and remove transform
            try:
                if tag.name == 'path' and tag.has_attr('d'):
                    try:
                        paths = parse_path(tag['d'])
                    except Exception:
                        paths = []
                    if paths:
                        # build a flattened absolute path using segment endpoints
                        pts = []
                        for p in paths:
                            sx, sy = p.start.real, p.start.imag
                            ex, ey = p.end.real, p.end.imag
                            x1,y1 = apply_matrix(M, sx, sy)
                            x2,y2 = apply_matrix(M, ex, ey)
                            if not pts:
                                pts.append((x1,y1))
                            pts.append((x2,y2))

                        if pts:
                            d = 'M ' + ' '.join([formatf(x)+','+formatf(y) if i==0 else 'L '+formatf(x)+','+formatf(y) for i,(x,y) in enumerate(pts)])
                            tag['d'] = d
                    if tag.has_attr('transform'):
                        del tag['transform']

                elif tag.name == 'rect':
                    x = float(tag.get('x',0))
                    y = float(tag.get('y',0))
                    w = float(tag.get('width',0))
                    h = float(tag.get('height',0))
                    corners = [(x,y),(x+w,y),(x,y+h),(x+w,y+h)]
                    tx = [apply_matrix(M, cx, cy) for (cx,cy) in corners]
                    xs = [p[0] for p in tx]
                    ys = [p[1] for p in tx]
                    nx = min(xs); ny = min(ys); nw = max(xs)-nx; nh = max(ys)-ny
                    tag['x'] = formatf(nx)
                    tag['y'] = formatf(ny)
                    tag['width'] = formatf(nw)
                    tag['height'] = formatf(nh)
                    if tag.has_attr('transform'):
                        del tag['transform']

                elif tag.name == 'circle':
                    cx = float(tag.get('cx',0))
                    cy = float(tag.get('cy',0))
                    r = float(tag.get('r',0))
                    # transform center and approximate radius by scaling x-axis
                    cx2,cy2 = apply_matrix(M,cx,cy)
                    sx,sy = apply_matrix(M, cx+r, cy)
                    rx = ((sx-cx2)**2 + (sy-cy2)**2)**0.5
                    tag['cx'] = formatf(cx2)
                    tag['cy'] = formatf(cy2)
                    tag['r'] = formatf(rx)
                    if tag.has_attr('transform'):
                        del tag['transform']

                elif tag.name == 'ellipse':
                    cx = float(tag.get('cx',0))
                    cy = float(tag.get('cy',0))
                    rx = float(tag.get('rx',0))
                    ry = float(tag.get('ry',0))
                    cx2,cy2 = apply_matrix(M,cx,cy)
                    sx,sy = apply_matrix(M, cx+rx, cy)
                    tx,ty = apply_matrix(M, cx, cy+ry)
                    nrx = ((sx-cx2)**2 + (sy-cy2)**2)**0.5
                    nry = ((tx-cx2)**2 + (ty-cy2)**2)**0.5
                    tag['cx'] = formatf(cx2)
                    tag['cy'] = formatf(cy2)
                    tag['rx'] = formatf(nrx)
                    tag['ry'] = formatf(nry)
                    if tag.has_attr('transform'):
                        del tag['transform']

                elif tag.name == 'line':
                    x1 = float(tag.get('x1',0)); y1 = float(tag.get('y1',0))
                    x2 = float(tag.get('x2',0)); y2 = float(tag.get('y2',0))
                    nx1,ny1 = apply_matrix(M,x1,y1)
                    nx2,ny2 = apply_matrix(M,x2,y2)
                    tag['x1'] = formatf(nx1); tag['y1'] = formatf(ny1)
                    tag['x2'] = formatf(nx2); tag['y2'] = formatf(ny2)
                    if tag.has_attr('transform'):
                        del tag['transform']
            except Exception:
                # if any element fails, skip modification and leave it as-is
                pass

            # Normalize style: clear fills, set black stroke and consistent width
            try:
                tag['style'] = 'fill:none;stroke:#000000;stroke-width:0.2mm;stroke-linecap:round;stroke-linejoin:round'
                # remove fill attribute if present
                if tag.has_attr('fill'):
                    del tag['fill']
            except Exception:
                pass
        xmin = ymin = float('inf')
        xmax = ymax = float('-inf')

        # Helper to expand bbox with a set of points after applying transform
        def expand_with_points(points, M):
            nonlocal xmin, xmax, ymin, ymax
            for (x,y) in points:
                x2,y2 = apply_matrix(M,x,y)
                xmin = min(xmin, x2)
                ymin = min(ymin, y2)
                xmax = max(xmax, x2)
                ymax = max(ymax, y2)

        # walk through drawable elements
        for tag in base.svg.find_all(['path','rect','circle','ellipse','line']):
            if tag.has_attr('type') == False and tag.name == 'path':
                continue

            # compute cumulative transform from this tag up to svg root
            M = [[1,0,0],[0,1,0]]
            ancestor = tag
            while ancestor is not None and getattr(ancestor, 'name', None) != 'svg':
                if ancestor.has_attr('transform'):
                    T = parse_transform(ancestor['transform'])
                    # compose: M = T * M
                    A = [[T[0][0]*M[0][0]+T[0][1]*M[1][0], T[0][0]*M[0][1]+T[0][1]*M[1][1], T[0][0]*M[0][2]+T[0][1]*M[1][2]+T[0][2]],
                         [T[1][0]*M[0][0]+T[1][1]*M[1][0], T[1][0]*M[0][1]+T[1][1]*M[1][1], T[1][0]*M[0][2]+T[1][1]*M[1][2]+T[1][2]]]
                    M = A
                ancestor = ancestor.parent

            strokew = 0.0
            # get stroke width if present in style
            if tag.has_attr('style') and 'stroke-width' in tag['style']:
                try:
                    s = tag['style']
                    idx = s.find('stroke-width:')
                    sw = s[idx+13:]
                    if 'mm' in sw:
                        strokew = float(sw.split('mm')[0])
                    else:
                        strokew = float(sw.split(';')[0])
                except:
                    strokew = 0.0

            # compute primitive bbox
            pts = []
            if tag.name == 'path' and tag.has_attr('d'):
                try:
                    paths = parse_path(tag['d'])
                    for p in paths:
                        bx0,bx1,by0,by1 = p.bbox()
                        corners = [(bx0,by0),(bx0,by1),(bx1,by0),(bx1,by1)]
                        pts += corners
                except Exception:
                    continue
            elif tag.name == 'rect':
                x = float(tag.get('x',0))
                y = float(tag.get('y',0))
                w = float(tag.get('width',0))
                h = float(tag.get('height',0))
                corners = [(x,y),(x+w,y),(x,y+h),(x+w,y+h)]
                pts += corners
            elif tag.name == 'circle':
                cx = float(tag.get('cx',0))
                cy = float(tag.get('cy',0))
                r = float(tag.get('r',0))
                corners = [(cx-r,cy-r),(cx+r,cy-r),(cx-r,cy+r),(cx+r,cy+r)]
                pts += corners
            elif tag.name == 'ellipse':
                cx = float(tag.get('cx',0))
                cy = float(tag.get('cy',0))
                rx = float(tag.get('rx',0))
                ry = float(tag.get('ry',0))
                corners = [(cx-rx,cy-ry),(cx+rx,cy-ry),(cx-rx,cy+ry),(cx+rx,cy+ry)]
                pts += corners
            elif tag.name == 'line':
                x1 = float(tag.get('x1',0))
                y1 = float(tag.get('y1',0))
                x2 = float(tag.get('x2',0))
                y2 = float(tag.get('y2',0))
                pts += [(x1,y1),(x2,y2)]

            if len(pts) > 0:
                # expand by stroke half width
                expand_with_points(pts, M)
                if strokew:
                    xmin -= strokew/2.0
                    ymin -= strokew/2.0
                    xmax += strokew/2.0
                    ymax += strokew/2.0

        # If no drawable elements found, fall back to default page size
        if xmin == float('inf'):
            xmin, ymin, xmax, ymax = 0.0, 0.0, 210.0, 297.0

        vb_x = xmin
        vb_y = ymin
        vb_w = xmax - xmin
        vb_h = ymax - ymin

        # apply viewBox and width/height in mm
        base.svg['viewBox'] = f"{vb_x} {vb_y} {vb_w} {vb_h}"
        base.svg['width'] = f"{vb_w}mm"
        base.svg['height'] = f"{vb_h}mm"

        # Optionally mirror (flip horizontally) the contents for back side
        if mirror:
            # translate by (2*vb_x + vb_w) then scale(-1,1) to mirror around vertical axis at vb_x
            try:
                def formatf(v):
                    return ('%.6f' % v).rstrip('0').rstrip('.')
                tx = 2 * float(vb_x) + float(vb_w)
                mirror_group = BeautifulSoup(f'<g transform="translate({formatf(tx)},0) scale(-1,1)" />', 'html.parser').g
                # move all children except defs and metadata into mirror_group
                children = list(base.svg.contents)
                for child in children:
                    try:
                        if getattr(child, 'name', None) in ('defs','metadata'):
                            continue
                        mirror_group.append(child.extract())
                    except Exception:
                        continue
                base.svg.append(mirror_group)
            except Exception:
                pass

        # Minimal cleanup: remove Inkscape namedview and nonessential metadata
        try:
            nv = base.find('sodipodi:namedview')
            if nv:
                nv.decompose()
        except:
            pass
        for attr in ['inkscape:version','sodipodi:docname','xmlns:inkscape','xmlns:sodipodi']:
            if base.svg.has_attr(attr):
                del base.svg[attr]

        if debug == True:
            svg = base.prettify("utf-8")
        else:
            svg = base.encode()

        return svg
        
        
    def From_SVG(self, svg):
        self.layers = Layers()
        self.layers.From_SVG(svg)

        metadata = Metadata()
        self.metadata = metadata.From_SVG(svg)

        for tag in svg.svg.find_all('g'):
            if tag.has_attr('type') == True:
                if tag['type'] == 'layervia':
                    for viatag in tag.find_all('g'):
                        via = Via()
                        via.From_SVG(viatag)
                        self.via.append(via)
                
                elif tag['type'] == "module":
                    for moduletag in tag.find_all('g'):
                        module = Module()
                        module.From_SVG(moduletag)
                        self.module.append(module)
                        
                # Pass on solving this here
                # elif tag['type'] == "layerzone":

                    # for zonetag in tag.find_all('g'):
                    #     paths = parse_path(zonetag['d'])
                    #     zone = Zone()
                    #     zone.From_SVG(zonetag, paths)
                    #     self.zone.append(zone)

        for tag in svg.svg.find_all('text'):
            if tag.has_attr('type') == True:
                if tag['type'] == "gr_text":
                    t = Text()
                    t.From_SVG(tag)
                    self.gr_text.append(t)

        for tag in svg.svg.find_all('path'):
            if tag.has_attr('type') == True:
                
                if tag['type'] == "segment":
                    paths = parse_path(tag['d'])

                    for path in paths:
                        segment = Segment()
                        segment.From_SVG(tag, path)
                        self.segment.append(segment)
                        
                elif tag['type'] == "arc":
                    paths = parse_path(tag['d'])

                    for path in paths:
                        arc = Arc()
                        arc.From_SVG(tag, path)
                        self.arc.append(arc)
                
                
                elif tag['type'] == "gr_line":
                    paths = parse_path(tag['d'])

                    for path in paths:
                        line = Line()
                        line.From_SVG(tag, path)
                        self.gr_line.append(line)
                
                elif tag['type'] == "gr_arc":

                    print(tag)
                    paths = parse_path(tag['d'])

                    for path in paths:
                        arc = Arc()
                        arc.From_SVG(tag, path)
                        self.gr_arc.append(arc)
                
                elif tag['type'] == "gr_curve":
                    paths = parse_path(tag['d'])

                    for path in paths:
                        print(path)
                        curve = Curve()
                        curve.From_SVG(tag)
                        self.gr_curve.append(curve)
                
                elif tag['type'] == "gr_poly":
                    paths = parse_path(tag['d'])
                    poly = Poly()
                    poly.From_SVG(tag)
                    self.gr_poly.append(poly)
                
                elif tag['type'] == "zone":
                    paths = parse_path(tag['d'])
                    zone = Zone()
                    zone.From_SVG(tag, paths)
                    self.zone.append(zone)

       
base_proto = '''
    <?xml version="1.0" encoding="UTF-8" standalone="no"?>
<!-- Created with Inkscape (http://www.inkscape.org/) -->

<svg
   xmlns:dc="http://purl.org/dc/elements/1.1/"
   xmlns:cc="http://creativecommons.org/ns#"
   xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
   xmlns:svg="http://www.w3.org/2000/svg"
   xmlns="http://www.w3.org/2000/svg"
   xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
   xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
   width="210mm"
   height="297mm"
   viewBox="0 0 210 297"
   version="1.1"
   id="svg8290"
   inkscape:version="0.92.4 (5da689c313, 2019-01-14)"
   sodipodi:docname="base.svg">
  <defs
     id="defs8284" />
  <sodipodi:namedview
     id="base"
     pagecolor="#000000"
     bordercolor="#666666"
     borderopacity="1.0"
     inkscape:pageopacity="0.0"
     inkscape:pageshadow="2"
     inkscape:zoom="0.7"
     inkscape:cx="-8.4507329"
     inkscape:cy="782.79942"
     inkscape:document-units="mm"
     inkscape:current-layer="svg8290"
     showgrid="false"
     inkscape:window-width="1920"
     inkscape:window-height="1137"
     inkscape:window-x="-8"
     inkscape:window-y="32"
     inkscape:window-maximized="1" />
  <metadata
     id="metadata1">
    <rdf:RDF>
      <cc:Work
         rdf:about="">
        <dc:format>image/svg+xml</dc:format>
        <dc:type
           rdf:resource="http://purl.org/dc/dcmitype/StillImage" />
        <dc:title />
      </cc:Work>
    </rdf:RDF>
  </metadata>
</svg>
'''