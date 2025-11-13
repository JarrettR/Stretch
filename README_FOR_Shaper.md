# Shaper Origin SVG Exporter

Export KiCad PCB designs to SVG files optimized for the **Shaper Origin portable CNC**.

**What you get:**
- ✓ Separate front and back side SVGs (properly mirrored for two-sided cutting)
- ✓ CNC-ready formatting with flattened transforms and normalized strokes
- ✓ Optional canvas sizing for standard material dimensions
- ✓ Centered artwork on custom or preset canvas sizes

**Attribution:** Shaper Origin is a product of Shaper Tools and TTS Tooltechnic Systems. This exporter is an independent tool.

---

## Quick Start (30 seconds)

```bash
python3 tools/export_shaper_svg.py your_board.kicad_pcb --size 4x6
```

**Output:**
- `your_board-front.svg` — Load into Shaper Origin, cut
- `your_board-back.svg` — Flip material, load, cut

---

## Contents

1. [Installation](#installation)
2. [Basic Usage](#basic-usage)
3. [Common Options](#common-options)
4. [Examples](#examples)
5. [Workspace Setup](#workspace-setup)
6. [Complete Workflow](#workflow)
7. [Understanding Output](#understanding-output)
8. [Troubleshooting](#troubleshooting)
9. [Advanced](#advanced-usage)
10. [Attribution & Disclaimer](#attribution--disclaimer)

---

## Installation

### What You Need

- **Python 3.6+** (tested on 3.8+)
- **Git** (to clone the repo)
- **KiCad** (to create `.kicad_pcb` files)

### Install in 3 Steps

**Step 1:** Get the code
```bash
git clone https://github.com/EbenAET/Stretch.git
cd Stretch
```

**Step 2:** Install Python library
```bash
pip install beautifulsoup4
```

**Step 3:** Verify
```bash
python3 tools/export_shaper_svg.py --help
```

✓ Success if you see the help menu.

---

## Basic Usage

### Minimal Example

```bash
python3 tools/export_shaper_svg.py board.kicad_pcb
```

Creates:
- `board-front.svg` — Front side (ready to cut)
- `board-back.svg` — Back side, mirrored (ready to cut)

### With Canvas Size

Specify your material dimensions:

```bash
python3 tools/export_shaper_svg.py board.kicad_pcb --size 4x6
```

Options: `2x3` or `4x6` (inches) — or use `custom` with custom dimensions

---

## Basic Usage

### Minimal Command

```bash
python3 tools/export_shaper_svg.py board.kicad_pcb
```

**Output files:**
| File | Purpose |
|------|---------|
| `board-front.svg` | Front side (ready to cut) |
| `board-back.svg` | Back side, auto-mirrored (ready to cut) |

### With Canvas Size

```bash
python3 tools/export_shaper_svg.py board.kicad_pcb --size 2x3
```

Available sizes: `2x3` (inches) or `4x6` (inches) or `custom`

---

## Common Options

### Canvas Size (Material Dimensions)

Artwork automatically centers on the canvas:

| Command | Size (mm) |
|---------|-----------|
| `--size 2x3` | 50.8 × 76.2 |
| `--size 4x6` | 101.6 × 152.4 |
| `--size custom --width-mm 100 --height-mm 150` | 100 × 150 |

**Example:**
```bash
python3 tools/export_shaper_svg.py board.kicad_pcb --size 2x3
```

### Single or Double Sided

```bash
--config single      # Front side only (no back file)
--config double      # Both front and back (default)
```

### Back-Side Mirroring

```bash
# Default behavior: back side is mirrored for physical alignment with flipped material
# This is what you want for 2-sided CNC work

# To disable mirroring (advanced):
--no-mirror-back
```

### Custom Output Name

```bash
python3 tools/export_shaper_svg.py board.kicad_pcb --out custom_name.svg
# Creates: custom_name-front.svg, custom_name-back.svg
```

---

## Examples

### Example 1: 2-sided board on 4×6" material

```bash
python3 tools/export_shaper_svg.py designs/my_pcb.kicad_pcb --size 4x6
```

Output:
- `my_pcb-front.svg` ← Cut this first
- `my_pcb-back.svg` ← Flip material, cut this second

### Example 2: Single-sided board, custom size

```bash
python3 tools/export_shaper_svg.py simple_board.kicad_pcb \
  --size custom --width-mm 100 --height-mm 150 --config single
```

Output:
- `simple_board-front.svg` only

### Example 3: Batch process multiple files

```bash
for pcb in designs/*.kicad_pcb; do
  python3 tools/export_shaper_svg.py "$pcb" --size 2x3
  echo "✓ $(basename $pcb)"
done
```

---

## Workspace Setup

### One-Time Setup: Create a Reusable Cutting Workspace

Before cutting any PCB blank, prepare your Shaper Origin workspace. Once set up, the workspace can be reused for all blanks of the same size.

### Materials Needed

- **Consumable wood spoilboard** (MDF, plywood, or softwood)
- **Shaper Tape** (or equivalent double-sided adhesive tape)
- **PCB blank** (your material to cut)
- **Carbide PCB engraving bits** (for cutting traces and features)
- **1/8" chuck** (to hold engraving bits in Shaper Origin)
- **Double-sided tape or fasteners** (optional, to secure blank in place)
- **Shaper Origin CNC machine**

### Step-by-Step Workspace Creation

#### 1. Attach Shaper Tape to Spoilboard

**Purpose:** Anchor the spoilboard to your work surface so it doesn't shift during cutting.

- Clean your work surface thoroughly
- Cut Shaper Tape to length if needed
- Attach tape to the bottom side of your spoilboard
- Press firmly to ensure full contact
- Allow tape adhesive to set per manufacturer guidelines

#### 2. Cut a Depression for Your PCB Size

**Purpose:** Create a reusable pocket that holds your PCB blank in exactly the right position every time.

- Determine your PCB blank dimensions (e.g., 2×3 inches, 4×6 inches)
- Create or use an SVG template that matches your blank size
- Load this template into Shaper Origin
- Set tool and depth to create a shallow depression (0.5 - 1mm depth typically works well)
- Cut the depression to match your blank's outer dimensions
- Test-fit your blank in the depression

**Tip:** The depression should be slightly deeper than your blank is thick, so the blank sits flush with the spoilboard surface for cutting.

#### 3. Place Your PCB Blank in the Depression

**Purpose:** Position the blank so it stays fixed during cutting operations.

**Method A: Double-Sided Tape (Recommended for most cases)**
- Clean the blank surface with rubbing alcohol
- Attach small pieces of double-sided tape to the blank bottom
- Place the blank in its depression
- Press down firmly to secure

**Method B: Physical Fasteners (For sensitive blanks)**
- Use clamps, corner brackets, or pins around the blank edges
- Ensure fasteners don't interfere with planned cut paths
- Verify blank can't move under tool pressure

**Method C: Depression Fit Alone (If depression is very tight)**
- For very precise depressions, friction alone may hold the blank
- Test by gently trying to move the blank by hand
- If it shifts, add tape or fasteners

### Workspace Maintenance

Once your workspace is created and your blank is secured:

✓ **Reuse for same-size blanks:** Load any new blank of the same size into the depression and secure it
✓ **Preserve the workspace:** Keep the spoilboard and depression intact between cuts
✓ **Replace when worn:** If the depression becomes damaged or enlarged, or if the blank starts slipping, create a new workspace

### Workspace Preservation Tips

- Cover the workspace when not in use to protect the tape and depression
- Store the spoilboard flat (don't bend or twist it)
- Mark the blank size on your workspace (e.g., "2×3 inches") for future reference
- Take a photo of your setup for quick reference on next use

---

## Workflow

### Complete 9-Step Guide: KiCad → Shaper Origin

**Step 1: Set Up Your Workspace** *(one-time)*
- Attach Shaper Tape to spoilboard
- Create depression in spoilboard matching your PCB blank size
- Secure blank in depression with tape or fasteners
- (See [Workspace Setup](#workspace-setup) for details)

**Step 2: Design in KiCad**
- Create your PCB layout normally
- Use front (F.*) and back (B.*) layers as needed

**Step 3: Export to SVG**
```bash
python3 tools/export_shaper_svg.py your_board.kicad_pcb --size 4x6
```

**Step 4: Inspect the output**
- Open `your_board-front.svg` in any image or SVG viewer
- Verify:
  - ✓ All layers are present and correct
  - ✓ Artwork fits on your material
  - ✓ No unwanted text appears

**Step 5: Cut the front side**
- Open Shaper Origin software
- Import `your_board-front.svg`
- Configure tool, speed, and depth
- Start cutting

**Step 6: Flip and cut the back**
- Physically flip your material
- Import `your_board-back.svg` (already mirrored for correct alignment)
- Set tool parameters
- Cut the back side

**Step 7: Remove blank from workspace**
- Carefully remove the cut PCB from the depression
- Clean any tape residue if needed

**Step 8: Finish**
- Clean, sand, or apply finish to your cut PCB
- ✓ Cut side 1 complete!

**Step 9: Reuse workspace (optional)**
- For next PCB of same size: secure new blank in same depression
- Repeat from Step 2
- Replace workspace spoilboard only when depression becomes worn

---

## Understanding Output

### Files Generated

| File | Contains | Purpose |
|------|----------|---------|
| `-front.svg` | Front layers (F.*) | Load into Shaper first |
| `-back.svg` | Back layers (B.*), mirrored | Load after flipping material |

The back SVG is **horizontally flipped** so it aligns correctly when you physically flip your material.

### Canvas Centering

When you specify canvas size, artwork automatically centers. Benefits:
- No wasted edge material
- Consistent placement for batch production
- Easy to add registration marks if needed

### Transform Flattening

All SVG transforms (rotations, scales, moves) are flattened into actual coordinates. This means:
- Better CNC software compatibility
- Faster import in Shaper Origin
- Simpler, smaller SVG files

### Stroke Normalization

All lines are standardized to:
- **Color:** Black (#000000)
- **Width:** 0.2mm (can be customized)
- **Line ends:** Rounded (smooth cuts)
- **Line corners:** Rounded (smooth cuts)

---

## Troubleshooting

### Error: "Module not found" or "No module named bs4"

**Fix:**
```bash
pip install beautifulsoup4
```

### No output files created

**Checklist:**
- ✓ Does your `.kicad_pcb` file exist?
- ✓ Do you have write permission in the directory?
- ✓ Is the file a valid KiCad PCB (not a schematic)?

**Test:**
```bash
python3 tools/export_shaper_svg.py /path/to/file.kicad_pcb
```

### SVG looks wrong in viewer

**Possible causes:**
- Canvas size doesn't match your material → adjust `--size`
- Back side not mirroring → check you didn't use `--no-mirror-back`
- Artwork off-center → normal; use `--size` to add margin

### Shaper Origin won't import the SVG

**Check:**
- Open SVG in Shaper Origin software to see any error messages
- Ensure artwork fits within your material bounds
- Check stroke width is appropriate for your cutting tool
- Try importing the full board SVG first (without `-front`/`-back`)

### Text appears in SVG output

Text is intentionally removed during export (CNC cuts outlines, not text).

**If you need text:**
- Add it in Shaper Origin's software after import, or
- Use a different SVG tool, or
- Edit the SVG file in a text editor before importing

---

## Advanced Usage

### Custom Stroke Width

Edit `Stretch/kiplug/board.py` and find:
```python
tag['style'] = 'fill:none;stroke:#000000;stroke-width:0.2mm;stroke-linecap:round;stroke-linejoin:round'
```

Change `stroke-width:0.2mm` to your desired value (`0.5mm`, `1mm`, etc.), then re-run exporter.

### Use as a KiCad Plugin

To integrate into KiCad's UI:

1. Copy `tools/export_shaper_svg.py` to your KiCad plugins folder
2. Create a KiCad action plugin wrapper (see KiCad documentation)
3. Export directly from KiCad's menus

See [README.md](README.md) for plugin setup details.

### Processing Many Files

```bash
# Export all PCBs in folder with 2×3" canvas
for pcb in designs/*.kicad_pcb; do
  python3 tools/export_shaper_svg.py "$pcb" --size 2x3 --config double
done
```

### Disable Back-Side Mirroring

By default, the back side is flipped horizontally. For special workflows:

```bash
python3 tools/export_shaper_svg.py board.kicad_pcb --no-mirror-back
```

Use only if handling mirroring separately.

---

## Attribution & Disclaimer

### Original Author & Project

**Stretch** was originally created by **JarrettR** and is available at https://github.com/JarrettR/Stretch

This fork (Stretch-for-Shaper) extends the original Stretch project with optimizations and features specifically for the **Shaper Origin portable CNC**. All modifications are released under the same GPLv3 license as the original project.

**Credit to JarrettR** for the foundational SVG↔KiCad PCB conversion framework that makes this exporter possible.

**Thanks also to all past contributors to the Stretch project.**

### About Shaper Origin

**Shaper Origin** is a product of:
- **Shaper Tools**
- **TTS Tooltechnic Systems** (parent company of Festool)

This exporter is an **independent tool** created to enhance SVG compatibility.

### AI Assistance Notice

This exporter was created with AI assistance (GitHub Copilot, Claude Haiku 4.5).

### ⚠️ Important Disclaimer

While the code has been reviewed and integrated, **test before production use**:

**Testing Checklist:**
- ✓ Verify exporter works with your own PCB files
- ✓ Open `-front.svg` and `-back.svg` in a viewer and check:
  - Layers are separated by side (F.* vs B.*)
  - Back side is mirrored correctly
  - Canvas size matches your material
  - Artwork is centered
- ✓ Import SVGs into Shaper Origin software and verify:
  - No import errors
  - Toolpaths generate correctly
  - Stroke width works for your tool
- ✓ Check custom canvas sizes and single-side exports work as expected

### References

- **[Stretch (Original Project)](https://github.com/JarrettR/Stretch)** by JarrettR
- [Shaper Tools](https://www.shapertools.com/)
- [Shaper Origin Support](https://support.shapertools.com/)
- [SVG Cut Type Encoding](https://support.shapertools.com/hc/en-us/articles/115002721473-cut-type-encoding)
- [Stretch Project README](README.md)
- [Technical Changelog](CHANGELOG_SHAPER_OPTIMIZATION.md)