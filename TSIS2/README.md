# TSIS 2 вЂ” Paint Application

A desktop drawing app built with Pygame. It includes freehand pencil and eraser, a live-preview line tool, rectangle/circle and the Practice 11 square, right triangle, equilateral triangle, and rhombus outlines, three brush widths, exact-color flood fill, a color picker, live text entry, and timestamped PNG export.

## Run

```bash
python -m pip install -r requirements.txt
python paint.py
```

## Controls

- Choose tools and colors from the toolbar.
- Set brush thickness to 2, 5, or 10 px in the toolbar, or press **1**, **2**, or **3**.
- For line and shape tools, click and drag; the outline previews while dragging.
- Select **Fill** and click a region. Fill matches the exact color of the clicked pixel and is bounded by differently colored pixels.
- Select **Text**, click the canvas, and type. Press **Enter** to commit or **Escape** to cancel.
- Press **Ctrl+S** to save a timestamped PNG under `TSIS2/saves/`.
- Use **Clear canvas** to start over.

The canvas starts white. Pygame is the only runtime dependency; all drawing and pixel operations use its built-in APIs.

