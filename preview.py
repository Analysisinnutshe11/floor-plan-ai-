import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Arc
import matplotlib.patheffects as pe
import numpy as np

WALL = 0.18

def draw_hatched_wall(ax, x, y, w, h):
    rect = patches.Rectangle((x, y), w, h,
        linewidth=0, facecolor="black", zorder=4)
    ax.add_patch(rect)

def draw_room(ax, x, y, w, h, fill="#ffffff"):
    inner = patches.Rectangle((x+WALL, y+WALL), w-2*WALL, h-2*WALL,
        linewidth=0, facecolor=fill, zorder=2)
    ax.add_patch(inner)
    draw_hatched_wall(ax, x, y, w, WALL)
    draw_hatched_wall(ax, x, y+h-WALL, w, WALL)
    draw_hatched_wall(ax, x, y, WALL, h)
    draw_hatched_wall(ax, x+w-WALL, y, WALL, h)

def draw_door(ax, wall, pos, rx, ry, rw, rh):
    swing = 0.65
    gap = 0.65
    lw = 1.2
    if wall == "bottom":
        ax.plot([pos-gap/2, pos+gap/2], [ry+WALL, ry+WALL], color="white", lw=4, zorder=5)
        ax.plot([pos-gap/2, pos+gap/2], [ry, ry], color="white", lw=6, zorder=5)
        ax.plot([pos, pos], [ry+WALL, ry+WALL+swing], color="black", lw=lw, zorder=6)
        arc = Arc((pos, ry+WALL), swing*2, swing*2, angle=0, theta1=0, theta2=90,
                  color="black", lw=lw, zorder=6)
        ax.add_patch(arc)
    elif wall == "top":
        ax.plot([pos-gap/2, pos+gap/2], [ry+rh-WALL, ry+rh-WALL], color="white", lw=4, zorder=5)
        ax.plot([pos-gap/2, pos+gap/2], [ry+rh, ry+rh], color="white", lw=6, zorder=5)
        ax.plot([pos, pos], [ry+rh-WALL-swing, ry+rh-WALL], color="black", lw=lw, zorder=6)
        arc = Arc((pos, ry+rh-WALL), swing*2, swing*2, angle=0, theta1=180, theta2=270,
                  color="black", lw=lw, zorder=6)
        ax.add_patch(arc)
    elif wall == "left":
        ax.plot([rx, rx+WALL], [pos-gap/2, pos+gap/2], color="white", lw=6, zorder=5)
        ax.plot([rx+WALL, rx+WALL], [pos-gap/2, pos+gap/2], color="white", lw=4, zorder=5)
        ax.plot([rx+WALL, rx+WALL+swing], [pos, pos], color="black", lw=lw, zorder=6)
        arc = Arc((rx+WALL, pos), swing*2, swing*2, angle=0, theta1=90, theta2=180,
                  color="black", lw=lw, zorder=6)
        ax.add_patch(arc)
    elif wall == "right":
        ax.plot([rx+rw-WALL, rx+rw], [pos-gap/2, pos+gap/2], color="white", lw=6, zorder=5)
        ax.plot([rx+rw-WALL, rx+rw-WALL], [pos-gap/2, pos+gap/2], color="white", lw=4, zorder=5)
        ax.plot([rx+rw-WALL-swing, rx+rw-WALL], [pos, pos], color="black", lw=lw, zorder=6)
        arc = Arc((rx+rw-WALL, pos), swing*2, swing*2, angle=0, theta1=0, theta2=90,
                  color="black", lw=lw, zorder=6)
        ax.add_patch(arc)

def draw_window(ax, wall, pos, rx, ry, rw, rh, width):
    if wall == "bottom":
        ax.plot([pos-width/2, pos+width/2], [ry, ry], color="white", lw=6, zorder=5)
        for off in [-0.05, 0, 0.05]:
            ax.plot([pos-width/2, pos+width/2], [ry+WALL/2+off, ry+WALL/2+off],
                    color="black", lw=0.8, zorder=6)
    elif wall == "top":
        ax.plot([pos-width/2, pos+width/2], [ry+rh, ry+rh], color="white", lw=6, zorder=5)
        for off in [-0.05, 0, 0.05]:
            ax.plot([pos-width/2, pos+width/2], [ry+rh-WALL/2+off, ry+rh-WALL/2+off],
                    color="black", lw=0.8, zorder=6)
    elif wall == "right":
        ax.plot([rx+rw, rx+rw], [pos-width/2, pos+width/2], color="white", lw=6, zorder=5)
        for off in [-0.05, 0, 0.05]:
            ax.plot([rx+rw-WALL/2+off, rx+rw-WALL/2+off], [pos-width/2, pos+width/2],
                    color="black", lw=0.8, zorder=6)
    elif wall == "left":
        ax.plot([rx, rx], [pos-width/2, pos+width/2], color="white", lw=6, zorder=5)
        for off in [-0.05, 0, 0.05]:
            ax.plot([rx+WALL/2+off, rx+WALL/2+off], [pos-width/2, pos+width/2],
                    color="black", lw=0.8, zorder=6)

def draw_furniture(ax, furniture):
    for item in furniture:
        fx, fy, fw, fh = item["x"], item["y"], item["w"], item["h"]
        name = item["name"].replace("_", " ").upper()

        if any(k in item["name"].lower() for k in ["bed", "king", "queen"]):
            rect = patches.Rectangle((fx, fy), fw, fh,
                linewidth=0.8, edgecolor="black", facecolor="#e8e8e8", zorder=3)
            ax.add_patch(rect)
            ax.plot([fx, fx+fw], [fy+fh-0.35, fy+fh-0.35], color="black", lw=1.5, zorder=4)
            pillow = patches.Ellipse((fx+fw/2, fy+fh-0.18), fw*0.35, 0.2,
                facecolor="white", edgecolor="black", lw=0.6, zorder=4)
            ax.add_patch(pillow)

        elif "sofa" in item["name"].lower():
            rect = patches.Rectangle((fx, fy), fw, fh,
                linewidth=0.8, edgecolor="black", facecolor="#d8d8d8", zorder=3)
            ax.add_patch(rect)
            for i in range(3):
                cw = fw/3 - 0.04
                c = patches.Rectangle((fx+i*(fw/3)+0.02, fy+0.04), cw, fh-0.08,
                    linewidth=0.5, edgecolor="black", facecolor="#eeeeee", zorder=4)
                ax.add_patch(c)

        elif any(k in item["name"].lower() for k in ["table", "desk", "counter", "sideboard"]):
            rect = patches.Rectangle((fx, fy), fw, fh,
                linewidth=0.8, edgecolor="black", facecolor="white", zorder=3)
            ax.add_patch(rect)
            ax.plot([fx, fx+fw], [fy, fy+fh], color="#bbbbbb", lw=0.5, zorder=4)
            ax.plot([fx, fx+fw], [fy+fh, fy], color="#bbbbbb", lw=0.5, zorder=4)

        elif "bathtub" in item["name"].lower():
            outer = patches.FancyBboxPatch((fx, fy), fw, fh,
                boxstyle="round,pad=0.06",
                linewidth=0.8, edgecolor="black", facecolor="#f0f0f0", zorder=3)
            ax.add_patch(outer)
            inner = patches.Ellipse((fx+fw/2, fy+fh/2), fw*0.65, fh*0.55,
                facecolor="white", edgecolor="black", lw=0.5, zorder=4)
            ax.add_patch(inner)

        elif "shower" in item["name"].lower():
            rect = patches.Rectangle((fx, fy), fw, fh,
                linewidth=0.8, edgecolor="black", facecolor="#f5f5f5", zorder=3)
            ax.add_patch(rect)
            circle = plt.Circle((fx+fw/2, fy+fh/2), min(fw,fh)*0.28,
                facecolor="white", edgecolor="black", lw=0.6, zorder=4)
            ax.add_patch(circle)
            ax.plot([fx+fw/2-0.12, fx+fw/2+0.12], [fy+fh/2, fy+fh/2],
                    color="black", lw=0.6, zorder=5)
            ax.plot([fx+fw/2, fx+fw/2], [fy+fh/2-0.12, fy+fh/2+0.12],
                    color="black", lw=0.6, zorder=5)

        elif "toilet" in item["name"].lower():
            base = patches.FancyBboxPatch((fx, fy), fw, fh*0.5,
                boxstyle="round,pad=0.03",
                linewidth=0.7, edgecolor="black", facecolor="#eeeeee", zorder=3)
            ax.add_patch(base)
            bowl = patches.Ellipse((fx+fw/2, fy+fh*0.75), fw*0.7, fh*0.5,
                facecolor="#f5f5f5", edgecolor="black", lw=0.7, zorder=4)
            ax.add_patch(bowl)

        elif any(k in item["name"].lower() for k in ["wardrobe", "dresser"]):
            rect = patches.Rectangle((fx, fy), fw, fh,
                linewidth=0.8, edgecolor="black", facecolor="#e0e0e0", zorder=3)
            ax.add_patch(rect)
            mid = fx + fw/2
            ax.plot([mid, mid], [fy, fy+fh], color="black", lw=0.5, zorder=4)
            ax.plot([fx+0.05, mid], [fy+fh/2, fy+fh/2],
                    color="black", lw=0.4, linestyle="--", zorder=4)
            ax.plot([mid, fx+fw-0.05], [fy+fh/2, fy+fh/2],
                    color="black", lw=0.4, linestyle="--", zorder=4)

        elif any(k in item["name"].lower() for k in ["counter", "fridge", "stove", "sink"]):
            rect = patches.Rectangle((fx, fy), fw, fh,
                linewidth=0.8, edgecolor="black", facecolor="#e8e8e8", zorder=3)
            ax.add_patch(rect)
            hatch = patches.Rectangle((fx, fy), fw, fh,
                linewidth=0, facecolor="none",
                edgecolor="#aaaaaa", hatch="///", zorder=4)
            ax.add_patch(hatch)

        else:
            rect = patches.Rectangle((fx, fy), fw, fh,
                linewidth=0.7, edgecolor="black", facecolor="#eeeeee", zorder=3)
            ax.add_patch(rect)

        ax.text(fx+fw/2, fy+fh/2, name,
            ha="center", va="center",
            fontsize=4.2, color="#222222", zorder=5,
            fontfamily="monospace")

def draw_dim_line(ax, x1, y1, x2, y2, label, offset=0.6, horizontal=True):
    if horizontal:
        oy = y1 - offset
        ax.annotate("", xy=(x2, oy), xytext=(x1, oy),
            arrowprops=dict(arrowstyle="<->", color="black", lw=0.8))
        ax.text((x1+x2)/2, oy-0.12, label,
            ha="center", va="top", fontsize=6,
            color="black", fontfamily="monospace")
        ax.plot([x1, x1], [y1, oy], "k--", lw=0.4)
        ax.plot([x2, x2], [y1, oy], "k--", lw=0.4)
    else:
        ox = x1 - offset
        ax.annotate("", xy=(ox, y2), xytext=(ox, y1),
            arrowprops=dict(arrowstyle="<->", color="black", lw=0.8))
        ax.text(ox-0.12, (y1+y2)/2, label,
            ha="right", va="center", fontsize=6,
            color="black", fontfamily="monospace", rotation=90)
        ax.plot([x1, ox], [y1, y1], "k--", lw=0.4)
        ax.plot([x1, ox], [y2, y2], "k--", lw=0.4)

def preview_layout(layout: dict, save_path: str = "preview.png"):
    fig, ax = plt.subplots(1, figsize=(20, 18))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    pw = layout["plot_width"]
    ph = layout["plot_height"]

    # Outer boundary
    outer = patches.Rectangle((0, 0), pw, ph,
        linewidth=6, edgecolor="black",
        facecolor="#fafafa", zorder=0)
    ax.add_patch(outer)

    for room in layout["rooms"]:
        x, y = room["x"], room["y"]
        w, h = room["width"], room["height"]

        # ── Corridor ──────────────────────────────────────────────────────
        if room["zone"] == "corridor":
            rect = patches.Rectangle((x, y), w, h,
                linewidth=0, facecolor="#eeeeee", zorder=1)
            ax.add_patch(rect)
            ax.text(x+w/2, y+h/2, "CORRIDOR",
                ha="center", va="center",
                fontsize=6, color="#999999",
                fontfamily="monospace", zorder=6)
            ax.plot([x, x+w], [y, y], "k-", lw=4, zorder=3)
            ax.plot([x, x+w], [y+h, y+h], "k-", lw=4, zorder=3)
            for door in room.get("doors", []):
                draw_door(ax, door["wall"], door["pos"], x, y, w, h)
            continue

        # ── Balcony — protrudes OUTSIDE bottom wall ────────────────────────
        if "balcony" in room["name"].lower():
            bx, by = room["x"], room["y"]
            bw, bh = room["width"], room["height"]
            PROTRUDE = 1.8
            # Opening in main wall
            ax.plot([bx, bx+bw], [by, by], color="white", lw=8, zorder=5)
            # Protruding rectangle below
            bal = patches.Rectangle((bx, by-PROTRUDE), bw, PROTRUDE,
                linewidth=2.5, edgecolor="black",
                facecolor="white", linestyle="--", zorder=3)
            ax.add_patch(bal)
            # Hatched railing at bottom
            railing = patches.Rectangle((bx, by-PROTRUDE), bw, 0.15,
                linewidth=1, edgecolor="black",
                facecolor="black", zorder=4)
            ax.add_patch(railing)
            ax.text(bx+bw/2, by-PROTRUDE/2,
                "BALCONY",
                ha="center", va="center",
                fontsize=7, fontweight="bold",
                fontfamily="monospace", zorder=6)
            ax.text(bx+bw/2, by-PROTRUDE/2-0.3,
                f"{room['area_sqft']} sq ft",
                ha="center", va="center",
                fontsize=5.5, color="#666666",
                fontfamily="monospace", zorder=6)
            continue

        fill = {"public": "#ffffff", "private": "#ffffff",
                "service": "#ffffff", "bathroom": "#f8f8f8"}.get(room["zone"], "white")
        open_plan = room.get("open_plan", False)

        if open_plan:
            inner = patches.Rectangle((x+WALL, y+WALL), w-2*WALL, h-2*WALL,
                linewidth=0, facecolor="#fafff8", zorder=2)
            ax.add_patch(inner)
            draw_hatched_wall(ax, x, y, w, WALL)
            draw_hatched_wall(ax, x, y+h-WALL, w, WALL)
            draw_hatched_wall(ax, x, y, WALL, h)
            draw_hatched_wall(ax, x+w-WALL, y, WALL, h)
            ax.plot([x+w, x+w], [y, y+h],
                color="#aaaaaa", lw=1.2, linestyle="--", zorder=4)
        else:
            draw_room(ax, x, y, w, h, fill=fill)

        # Labels
        ax.text(x+w/2, y+h/2+0.2,
            room["label"].upper(),
            ha="center", va="center",
            fontsize=7, fontweight="bold",
            color="black", fontfamily="monospace", zorder=6)
        ax.text(x+w/2, y+h/2-0.15,
            f"{w:.1f}' × {h:.1f}'",
            ha="center", va="center",
            fontsize=6, color="#444444",
            fontfamily="monospace", zorder=6)
        ax.text(x+w/2, y+h/2-0.45,
            f"{room['area_sqft']} sq ft" if room['area_sqft'] > 0 else "",
            ha="center", va="center",
            fontsize=5.5, color="#666666",
            fontfamily="monospace", zorder=6)

        for door in room.get("doors", []):
            draw_door(ax, door["wall"], door["pos"], x, y, w, h)
        for win in room.get("windows", []):
            draw_window(ax, win["wall"], win["pos"], x, y, w, h, win["width"])

        draw_furniture(ax, room.get("furniture", []))

        # Attached bathroom
        if room.get("attached_bathroom"):
            b = room["attached_bathroom"]
            bx, by, bw, bh = b["x"], b["y"], b["width"], b["height"]
            draw_room(ax, bx, by, bw, bh, fill="#f0f0f0")
            ax.text(bx+bw/2, by+bh/2+0.15,
                b["label"].upper(),
                ha="center", va="center",
                fontsize=5.5, fontweight="bold",
                color="black", fontfamily="monospace", zorder=6)
            ax.text(bx+bw/2, by+bh/2-0.15,
                f"{b['area_sqft']} sq ft",
                ha="center", va="center",
                fontsize=5, color="#666666",
                fontfamily="monospace", zorder=6)
            for door in b.get("doors", []):
                draw_door(ax, door["wall"], door["pos"], bx, by, bw, bh)
            for win in b.get("windows", []):
                draw_window(ax, win["wall"], win["pos"], bx, by, bw, bh, win["width"])
            draw_furniture(ax, b.get("furniture", []))

    # Overall dimensions
    draw_dim_line(ax, 0, 0, pw, 0, f"{pw:.1f} m", offset=0.9, horizontal=True)
    draw_dim_line(ax, 0, 0, 0, ph, f"{ph:.1f} m", offset=0.9, horizontal=False)

    # Bottom row dims
    for room in layout["rooms"]:
        if room["y"] < 0.1 and room["zone"] not in ["corridor"] and "balcony" not in room["name"]:
            draw_dim_line(ax, room["x"], -0.9,
                room["x"]+room["width"], -0.9,
                f"{room['width']:.1f}m", offset=0.4, horizontal=True)

    # North arrow
    ax.annotate("", xy=(pw+0.5, 1.2), xytext=(pw+0.5, 0.4),
        arrowprops=dict(arrowstyle="-|>", color="black", lw=2))
    ax.text(pw+0.5, 0.1, "N", ha="center",
        fontsize=13, fontweight="bold", fontfamily="monospace")

    # Title block
    ax.axhline(-1.8, color="black", lw=1.5, xmin=0.02, xmax=0.98)
    ax.axhline(-2.8, color="black", lw=0.8, xmin=0.02, xmax=0.98)
    ax.text(pw/2, -2.2, "FLOOR PLAN",
        ha="center", fontsize=14,
        fontweight="bold", fontfamily="monospace")
    ax.text(pw/2, -2.65,
        f"TOTAL AREA: {sum(r['area_sqft'] for r in layout['rooms'])} SQ FT  |  SCALE 1:100  |  GENERATED BY CLAUDE AI",
        ha="center", fontsize=7, color="#555555", fontfamily="monospace")
    ax.text(pw/2, -3.1, "— ROAD —",
        ha="center", fontsize=8, color="#888888", fontfamily="monospace")

    ax.set_xlim(-1.8, pw+2.0)
    ax.set_ylim(-4.5, ph+1.5)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(save_path, dpi=220,
        bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"✅ Preview saved as {save_path}")
    return save_path


if __name__ == "__main__":
    from parser import parse_brief
    from layout import generate_layout
    brief = "3BHK, 1500 sq ft, open kitchen, balcony, maximize natural light"
    parsed = parse_brief(brief)
    layout = generate_layout(parsed)
    preview_layout(layout)