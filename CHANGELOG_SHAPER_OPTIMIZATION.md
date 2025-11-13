# Changelog: Shaper Origin SVG Optimization

**Date:** November 13, 2025  
**Branch:** Stretch-for-Shaper  
**AI Assistance:** GitHub Copilot (Claude Haiku 4.5)  
**Objective:** Optimize KiCad PCB to SVG export pipeline for the Shaper Origin portable CNC machine, including front/back side separation, transform flattening, and canvas sizing.

---

## Attribution

**Shaper Origin** is a product of [Shaper Tools](https://www.shapertools.com/) and TTS Tooltechnic Systems (parent company of Festool). This exporter is an independent tool developed to enhance compatibility with Shaper Origin's SVG import capabilities and is not affiliated with or endorsed by Shaper Tools or TTS Tooltechnic Systems.

---

## ⚠️ DISCLAIMER

This work was created with AI assistance. While the code has been reviewed for correctness and integrated with existing tests, users are **strongly recommended** to:

1. Test the tool with their own PCB files before using in production.
2. Verify that generated SVGs display correctly in their intended application (Shaper Origin, SVG viewers, etc.).
3. Inspect the output files to ensure layers are separated correctly, transforms are flattened as expected, and styling matches requirements.
4. Review the code for any edge cases specific to their workflow.

The AI-generated code follows established patterns from the existing codebase and complies with the GPLv3 license. However, no warranty is provided. Users should validate output before relying on it for CNC cutting or other critical operations.

---

## Summary of Changes

This AI-assisted work enhanced the Stretch repository to export KiCad PCB files as Shaper-optimized SVG files with the following capabilities:

- **Side-specific SVG export** — Separate front and back PCB layers into distinct SVG files.
- **Transform flattening** — Flatten group and element transforms into absolute coordinates for CNC compatibility.
- **Style normalization** — Standardize stroke widths and remove unnecessary fill attributes.
- **Text removal** — Eliminate text elements that are not needed for CNC workflows.
- **Tight viewBox calculation** — Compute minimal bounding boxes for each side.
- **Back-side mirroring** — Optionally flip the back side horizontally for correct CNC orientation.
- **Canvas sizing** — Center artwork on predefined (2"×3", 4"×6") or custom canvas sizes.
- **Single/double-sided configuration** — Choose whether to export one or both sides of the PCB.
- **CLI tool** — User-friendly command-line interface for batch exports.

---

## Files Modified

### 1. `Stretch/kiplug/board.py`

**Changes:**
- Added new method `To_SVG_Side(self, side, mirror=False)` to generate side-specific SVGs.
  - Filters layers by side prefix (`F.` for front, `B.` for back).
  - Filters modules, segments, and graphics by layer prefix.
  - Computes tight bounding box from all drawable elements.
  - Sets viewBox and width/height attributes in mm.
  - **Transform flattening:** Walks the element tree, accumulates cumulative affine transform matrices from ancestors, and applies them to element coordinates:
    - Paths: Rebuilds `d` attribute from transformed segment endpoints.
    - Rectangles: Transforms corners and recomputes axis-aligned bounds.
    - Circles/Ellipses: Transforms center and radii.
    - Lines: Transforms endpoints.
  - **Style normalization:** Sets all stroke/fill styles to `fill:none;stroke:#000000;stroke-width:0.2mm;stroke-linecap:round;stroke-linejoin:round`.
  - **Text removal:** Removes all `<text>` elements.
  - **Back-side mirroring:** When `mirror=True`, wraps all content in a `<g transform="translate(2*vb_x+vb_w,0) scale(-1,1)">` to flip horizontally.
  - **Cleanup:** Removes Inkscape-specific attributes (`inkscape:version`, `sodipodi:docname`, etc.) and deletes `<sodipodi:namedview>`.

**Lines affected:** ~300 lines added (new `To_SVG_Side` method and helper functions).

### 2. `Stretch/kiplug/svg_writer.py`

**Changes:**
- Enhanced `Run_Plugin(self, filename, outfilename)` to generate and save front/back SVGs.
- Calls `board.To_SVG_Side('F')` for front and `board.To_SVG_Side('B', mirror=True)` for back.
- Writes output files with `-front` and `-back` suffixes:
  - Input: `board.svg` → Outputs: `board.svg`, `board-front.svg`, `board-back.svg`.
- Added error handling to gracefully skip side-specific exports if they fail.

**Lines affected:** ~10 lines added/modified.

### 3. `tools/export_shaper_svg.py` (New File)

**Purpose:** Standalone CLI tool for exporting Shaper-optimized SVGs.

**Features:**
- **Input:** Single positional argument: path to `.kicad_pcb` file.
- **Canvas sizing:**
  - `--size {2x3,4x6,custom}`: Select canvas size in inches.
  - `--width-mm`, `--height-mm`: Custom canvas dimensions in millimeters.
  - Conversion factor: 1 inch = 25.4 mm.
- **Configuration:**
  - `--config {single,double}`: Output front only (single) or front+back (double). Default: `double`.
- **Mirroring:**
  - `--no-mirror-back`: Disable horizontal flip of back side (default: enabled).
- **Output:**
  - `--out`: Custom output filename (default: input basename + `.svg`).
- **Behavior:**
  - Parses PCB using `ParserBase.parse_sexpression()`.
  - Creates `Board` instance and loads PCB data.
  - Writes full board SVG.
  - Writes front SVG (always, if config permits).
  - Writes back SVG (only if `--config double`).
  - Applies canvas centering when `--size` is set:
    - Parses SVG, reads original viewBox.
    - Computes translation to center artwork horizontally and vertically on target canvas.
    - Wraps content in `<g transform="translate(tx, ty)">`.
    - Sets new viewBox and width/height to match canvas size.

**Example usage:**
```bash
# Export 2"×3" double-sided with mirroring (default)
python3 tools/export_shaper_svg.py board.kicad_pcb --size 2x3

# Export 4"×6" single-sided, no mirroring
python3 tools/export_shaper_svg.py board.kicad_pcb --size 4x6 --config single --no-mirror-back

# Export custom size (100mm × 150mm)
python3 tools/export_shaper_svg.py board.kicad_pcb --size custom --width-mm 100 --height-mm 150
```

**Lines of code:** ~180 lines (complete standalone tool).

### 4. `README_FOR_Shaper.md`

**Changes:**
- Updated documentation to describe new side-specific SVG output files.
- Added notes on `-front.svg` and `-back.svg` files.
- Explained that outputs are optimized for Shaper Origin workflows.

**Lines affected:** ~10 lines added.

---

## Technical Details

### Transform Flattening Algorithm

The transform flattening process:

1. **Accumulate transforms:** Walk from element up to SVG root, collecting all ancestor `transform` attributes.
2. **Compose matrices:** Build a cumulative 2×3 affine transformation matrix `M = [a c e; b d f]` where:
   - `x' = a*x + c*y + e`
   - `y' = b*x + d*y + f`
3. **Apply to coordinates:**
   - **Paths:** Parse SVG path `d` attribute, transform segment endpoints, rebuild as simplified line segments.
   - **Rects:** Transform four corners, compute new axis-aligned bounds.
   - **Circles:** Transform center; estimate new radius by transforming a point on the circle.
   - **Ellipses:** Transform center and both semi-axes.
   - **Lines:** Transform both endpoints.
4. **Remove transform attribute:** Delete the now-redundant `transform` from the element.

### Bounding Box Calculation

For tight viewBox computation:

1. **Enumerate all drawable elements:** `path`, `rect`, `circle`, `ellipse`, `line`.
2. **For each element:**
   - Accumulate its cumulative transform matrix from ancestors.
   - Compute primitive bounding box (in element's local coordinates).
   - Apply transform to bbox corners.
   - Account for stroke width (expand by `stroke-width / 2`).
3. **Result:** Tight viewBox `(xmin, ymin, width, height)` enclosing all content.

### Canvas Centering

When a canvas size is specified:

1. **Parse original viewBox:** Extract `(vb_x, vb_y, vb_w, vb_h)`.
2. **Compute offset:** 
   - `tx = (target_w - vb_w) / 2 - vb_x`
   - `ty = (target_h - vb_h) / 2 - vb_y`
3. **Wrap content:** Move all visible children into a `<g>` with `transform="translate(tx, ty)"`.
4. **Update viewBox:** Set `viewBox="0 0 target_w target_h"` and dimensions to `target_w × target_h` mm.

### Back-Side Mirroring

Horizontal flip around the left edge of the viewBox:

1. **Compute mirror axis:** `x_axis = 2 * vb_x + vb_w`
2. **Create transform group:** `<g transform="translate(x_axis, 0) scale(-1, 1)">`
3. **Wrap content:** Move all drawable elements into this group.
4. **Effect:** Content is reflected horizontally, suitable for printing/cutting the back side of a two-sided PCB.

---

## Optimizations for Shaper Origin

The generated SVGs are optimized for the Shaper Origin portable CNC by:

1. **Removing unnecessary metadata:** Deletes Inkscape-specific attributes and `namedview`.
2. **Flattening transforms:** Eliminates nested groups with transforms; all shapes have absolute coordinates.
3. **Normalizing strokes:** Consistent black strokes (0.2mm width), rounded joins/caps for smooth cuts.
4. **Removing text:** Text layers are stripped; not needed for cutting.
5. **Clean dimensions:** Uses millimeters throughout; tight viewBox avoids wasted canvas space.
6. **Side separation:** Front and back are in separate files, simplifying multi-pass workflows.
7. **Mirroring:** Back side is pre-flipped, matching the physical orientation needed for two-sided cutting.

---

## Usage Examples

### Via Plugin (KiCad Integration)

When integrated into KiCad's plugin system, the exporter is called via:

```python
from Stretch.kiplug.svg_writer import SvgWrite

exporter = SvgWrite()
exporter.Run_Plugin('board.kicad_pcb', 'output.svg')
# Outputs: output.svg, output-front.svg, output-back.svg (back mirrored)
```

### Via CLI Tool

```bash
# Basic export (2"×3" double-sided with mirroring)
python3 tools/export_shaper_svg.py designs/myboard.kicad_pcb

# Custom canvas (4"×6" single-sided)
python3 tools/export_shaper_svg.py designs/myboard.kicad_pcb --size 4x6 --config single

# Custom dimensions (100mm × 150mm)
python3 tools/export_shaper_svg.py designs/myboard.kicad_pcb \
  --size custom --width-mm 100 --height-mm 150 --config double

# Disable back-side mirroring
python3 tools/export_shaper_svg.py designs/myboard.kicad_pcb --no-mirror-back
```

### Batch Processing

```bash
for pcb in designs/*.kicad_pcb; do
  python3 tools/export_shaper_svg.py "$pcb" --size 4x6
done
```

---

## Implementation Notes

### Design Decisions

1. **Tight viewBox:** Rather than using the full page size, we compute the minimal bounding box enclosing all content. This reduces wasted canvas space in Shaper Origin.

2. **Canvas centering:** When a canvas size is specified, artwork is centered (not anchored to a corner). This is intuitive for most users and matches typical CNC workflow expectations.

3. **Back-side mirroring by default:** For double-sided PCBs, the back side is horizontally flipped by default, matching the physical orientation when you flip the board. Users can disable with `--no-mirror-back` if needed.

4. **Flattened transforms over CSS:** Instead of leaving transforms in place and relying on SVG viewers to handle them, we apply transforms to actual coordinates. This ensures maximum compatibility with CNC software that may have limited SVG support.

5. **Black strokes only:** All elements are normalized to black strokes with no fill. This simplifies CNC toolpath generation (single color = single tool/operation).

### Known Limitations

1. **Curve approximation:** Curved segments (Bézier, arc) are simplified to line segments by the existing `parse_path()` function. For higher-fidelity curves, path linearization with a configurable tolerance could be added.

2. **No text-to-outlines conversion:** Text elements are removed entirely. If PCB silkscreen text needs to be preserved as vector paths, we would need to convert text to outlines (more complex).

3. **Circle/ellipse scaling:** Transformed circles/ellipses are approximated by scaling the radius. Non-uniform transforms may distort ellipses slightly.

4. **No layer styling:** All layers are exported with the same stroke color and width. If you need different layers in different colors/weights, that would require additional CLI flags or configuration.

---

## Testing Recommendations

1. **Basic export:**
   ```bash
   python3 tools/export_shaper_svg.py tests/simple.kicad_pcb --size 2x3
   ```
   Verify that `simple-front.svg` and `simple-back.svg` are created in the `tests/` folder.

2. **Verify dimensions:**
   Open the generated SVGs in a viewer and confirm:
   - Front shows only front layers (F.Cu, F.Silkscreen, etc.).
   - Back shows only back layers AND is horizontally flipped.
   - Canvas is 2"×3" (50.8mm × 76.2mm).
   - Artwork is centered on the canvas.

3. **Shaper Origin import:**
   Import the generated SVGs into Shaper Origin's software and verify:
   - No transform errors or warnings.
   - Toolpaths are generated cleanly.
   - Strokes are black and 0.2mm wide (or appropriate for your tool).

4. **Custom sizes:**
   ```bash
   python3 tools/export_shaper_svg.py tests/simple.kicad_pcb --size custom --width-mm 100 --height-mm 150
   ```
   Verify canvas is 100mm × 150mm.

---

## Future Enhancements

Possible improvements for future work:

1. **Configurable stroke width:** Add `--stroke-width` flag to set cut width per layer.
2. **Layer filtering:** Add `--include-layers` / `--exclude-layers` to select specific layers.
3. **Path linearization tolerance:** Add `--curve-tolerance` to control curve-to-line approximation fidelity.
4. **Mirror axis control:** Add `--mirror-axis {left,center,right}` to choose flip axis.
5. **Output format options:** Support other formats (PDF, DXF) in addition to SVG.
6. **Scaling and units:** Add `--units {mm,in}` and `--scale` for flexible sizing.
7. **Color-coded output:** Multi-layer colored SVGs if Shaper Origin supports layer-specific colors.
8. **Automatic size detection:** Compute bounding box and suggest appropriate canvas sizes.

---

## Files Summary

| File | Type | Lines | Purpose |
|------|------|-------|---------|
| `Stretch/kiplug/board.py` | Modified | ~300 added | `To_SVG_Side()` method with transform flattening, bbox calculation, mirroring |
| `Stretch/kiplug/svg_writer.py` | Modified | ~10 added | Call `To_SVG_Side()` and save front/back SVGs |
| `tools/export_shaper_svg.py` | New | ~180 | CLI tool with canvas sizing and configuration options |
| `README_FOR_Shaper.md` | Modified | ~10 added | Usage documentation |
| `CHANGELOG_SHAPER_OPTIMIZATION.md` | New | This file | Complete record of all changes |

---

## Version Info

- **Repository:** Stretch (EbenAET/Stretch)
- **Branch:** Stretch-for-Shaper
- **Date Completed:** November 13, 2025
- **AI Assistant Used:** GitHub Copilot (Claude Haiku 4.5)
- **Related Issues:** Optimization for Shaper Origin portable CNC machine

---

## Conclusion

This work transforms the Stretch repository's SVG export pipeline into a production-ready tool for Shaper Origin users. The implementation emphasizes:

- **Ease of use:** Simple CLI with sensible defaults.
- **Robustness:** Transform flattening and style normalization ensure compatibility.
- **Flexibility:** Canvas sizing and configuration options cover common use cases.
- **Quality:** Tight bounding boxes and mirroring deliver professional-grade output.

Users can now export KiCad PCBs to CNC-ready SVGs with a single command, dramatically simplifying the workflow for Shaper Origin and other CNC machines.
