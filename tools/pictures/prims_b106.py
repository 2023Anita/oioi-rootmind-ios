"""Extra objects for words batch 106 (audit chunk 6 redraws). All names prefixed b106_.
Imported at the end of prims_obj.py."""
from __future__ import annotations
from prims import prim, P
from ink import fill_ink


@prim("b106_panel")
def b106_panel(cv, it):
    """Opaque front panel (judge's bench, desk, counter) that hides what is behind it.
    pts: [x0, y0, x1, y1] canvas rect; col: wash colour; lines: decorative y offsets."""
    x0, y0, x1, y1 = it["pts"]
    rect = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    fill_ink(cv, rect, "paper", smooth=False)
    cv.wash(rect, col=it.get("col", "gold"), opacity=it.get("opacity", 0.55), smooth=False)
    cv.stroke(rect + [rect[0]], w=it.get("w", 4.4), smooth=False)
    for dy in it.get("lines", []):
        cv.stroke([(x0 + 14, y0 + dy), (x1 - 14, y0 + dy)], w=2)
