# The Fourth Wall
### Art beyond the surface · 0.1

An offline desktop playground for planning layered engravings. On Windows with Python 3.11+ installed, double-click **Start-Fourth-Wall.cmd** from the extracted project folder. The first launch needs internet if dependencies are missing. The application itself uses no server, account, or downloads.

## Try this first

1. Drag across the monarch to orbit. Scroll to zoom. **Front** aligns all panes and **Reset view** restores the starting angle.
2. Click **Explode** and select the moon. Try **Solo**, then toggle it off. Click a teal dot to hide a pane. Hidden panes keep their physical slot.
3. Choose the amber light, change the base to Ebony, and try a Plum stage. The gold rim indicates the selected pane.
4. Choose **Move art** and drag the monarch. Shift-drag does the same in orbit mode. X increases rightward and Y increases downward. Use the scale, rotation and offset controls for exact placement. Undo with Ctrl+Z and redo with Ctrl+Y.
5. Save with Ctrl+S. A .wall file embeds the artwork and settings. Orbit, solo, zoom and exploded view are temporary viewing aids.

## Your own artwork

**New** starts with ten clear panes. Pick a pane, then use Ctrl+I, double-click its row, or drop artwork on the stage. Multiple files replace consecutive panes in the order returned by the file picker. Verify the order before exporting. One image fits each pane, centered with aspect ratio preserved. Reorder with Forward and Back. Add inserts behind the selection. Use up to 24 panes.

Dark pixels engrave. Threshold changes which tones become marks. Invert handles white linework. Fully transparent pixels stay clear. Artwork outside the rim is clipped. For best results use opaque ink on a clear or white background. Imported artwork is limited to 48 megapixels and stored at up to 3000 pixels on the longest edge. No automatic scene separation or photo stylization is included.

## Print and assemble

**Snapshot** captures the stage as displayed. **Export templates** creates a new timestamped folder with a custom-size PDF, 300 dpi black-on-white PNGs, and a front-to-back order sheet. Visible blank panes get blank pages. Solo does not change export. Mirror individually for back engraving. Check orientation against a sample before cutting.

Print at Actual size (100%) on paper larger than the pane. Disable Fit and measure a test print. A 4 × 6 inch page should measure 4 × 6 inches. Use matching paper settings or place the PNG at that physical size in a print layout. Preview glow and colors are illustrative. The base is a visualization, not a cutting plan.

Stack depth = count × thickness + (count − 1) × gap. Ten ⅛-inch panes with nine ⅛-inch gaps occupy 2⅜ inches before base margins and manufacturing tolerances. Explode increases viewing distances only.

## Engineering notes

- The model keeps inches independent of screen pixels. A common inverse transform drives preview and export at different resolutions.
- The Qt viewport projects parallel planes in depth order. Horizontal orbit is limited to ±82° to avoid ambiguous edge-on dragging. Elevation ranges from 0° to 55°. Tint and glow approximate lighting without ray tracing.
- The interface shares immutable source images between up to 30 undo states. Project files contain JSON and PNGs in a ZIP container.
- Tests run with `python -m pytest -q tests/test_fourth_wall.py`. Launch with `python -m fourth_wall`.
- First coding exercise: add a new base color to WOOD in fourth_wall/model.py. The selector, renderer and project validator all use that mapping.

## Act II / The Engraver (v0.2)

- Select a pane and click **Engrave pane…** below the stage.
- Toggle the grid and ghost layers to line up artwork. Pink represents the immediately preceding visible neighbor, blue the immediately following visible neighbor (adjacent physical slots only).
- Choose Draw or Erase, then drag on the white canvas. Brush diameter is measured in inches.
- Add one or more artwork overlays. Select them individually to change scale, angle, position and threshold. Use Move overlay to drag the selected image. Merge before erasing or drawing over the new artwork.
- Click Apply to flatten the edited pane into a transparent ink image. The edit dialog has its own undo history. The main Undo command restores the original pane if needed. Overlays remain independently editable only within the active dialog. The flattened image is saved with up to 3000 pixels along its longest edge.
- Duplicate makes an independent pane with the same artwork and transforms. Rename identifies layers in print order.
- New offers five blank templates. You can adjust all physical dimensions afterward.
- Base planner displays nominal slot positions for every physical pane, including hidden ones. Adjust clearance and perimeter margin to explore configurations. CSV measurements are in inches. The base is a geometric sketch only, not a validated fabrication plan.

Engineering takeaway: the draft isolates changes from the main scene until Apply. Its ink mask uses the same image transform as the stage and print output. Neighboring layers and guides are only painted on the editing canvas, so they cannot accidentally appear in stencil exports.

The application still uses a simplified orthographic 3D preview and approximate lighting. No new AI models or libraries required.
