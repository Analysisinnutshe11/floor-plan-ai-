import ezdxf

def export_dxf(layout: dict, filename: str = "floor_plan.dxf"):
    doc = ezdxf.new(dxfversion="R2010")
    msp = doc.modelspace()

    # Define layers
    doc.layers.add("WALLS", color=7)        # white/black
    doc.layers.add("LABELS", color=2)       # yellow
    doc.layers.add("DIMENSIONS", color=3)   # green
    doc.layers.add("BOUNDARY", color=1)     # red

    # Draw plot boundary
    pw = layout["plot_width"]
    ph = layout["plot_height"]
    msp.add_lwpolyline(
        [(0,0), (pw,0), (pw,ph), (0,ph), (0,0)],
        dxfattribs={"layer": "BOUNDARY", "lineweight": 50}
    )

    for room in layout["rooms"]:
        x, y = room["x"], room["y"]
        w, h = room["width"], room["height"]
        name = room["name"]
        area = room["area_sqft"]

        # Draw room walls
        msp.add_lwpolyline(
            [(x,y), (x+w,y), (x+w,y+h), (x,y+h), (x,y)],
            dxfattribs={"layer": "WALLS", "lineweight": 30}
        )

        # Add room name label at center
        cx = x + w / 2
        cy = y + h / 2
        msp.add_text(
            name,
            dxfattribs={
                "layer": "LABELS",
                "height": 0.3,
                "insert": (cx, cy + 0.2),
                "halign": 1,
                "valign": 2,
            }
        ).set_placement((cx, cy + 0.2), align=ezdxf.enums.TextEntityAlignment.CENTER)

        # Add area label below name
        msp.add_text(
            f"{area} sqft",
            dxfattribs={
                "layer": "LABELS",
                "height": 0.2,
                "insert": (cx, cy - 0.2),
            }
        ).set_placement((cx, cy - 0.2), align=ezdxf.enums.TextEntityAlignment.CENTER)

        # Add width dimension at bottom of room
        msp.add_linear_dim(
            base=(x, y - 0.8),
            p1=(x, y),
            p2=(x + w, y),
            dimstyle="EZDXF",
            override={"dimtxt": 0.2}
        ).render()

    doc.saveas(filename)
    print(f"✅ DXF saved as {filename}")
    return filename


if __name__ == "__main__":
    from parser import parse_brief
    from layout import generate_layout

    brief = "3BHK, 1500 sq ft, open kitchen, 1 study, maximize natural light"
    parsed = parse_brief(brief)
    layout = generate_layout(parsed)
    export_dxf(layout, "floor_plan.dxf")