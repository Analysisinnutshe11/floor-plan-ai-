import math

FURNITURE = {
    "living_room":    [{"name": "Sofa",        "w": 2.2, "h": 0.9},
                       {"name": "Coffee Table","w": 1.1, "h": 0.6},
                       {"name": "TV Unit",     "w": 1.8, "h": 0.4}],
    "dining":         [{"name": "Dining Table","w": 1.6, "h": 0.9},
                       {"name": "Chair",       "w": 0.5, "h": 0.5}],
    "kitchen":        [{"name": "Counter",     "w": 2.4, "h": 0.6},
                       {"name": "Stove",       "w": 0.6, "h": 0.6},
                       {"name": "Sink",        "w": 0.5, "h": 0.5}],
    "master_bedroom": [{"name": "King Bed",    "w": 1.8, "h": 2.1},
                       {"name": "Wardrobe",    "w": 1.6, "h": 0.6},
                       {"name": "Side Table",  "w": 0.5, "h": 0.5}],
    "bedroom_2":      [{"name": "Bed",         "w": 1.5, "h": 2.0},
                       {"name": "Wardrobe",    "w": 1.2, "h": 0.6}],
    "bedroom_3":      [{"name": "Bed",         "w": 1.5, "h": 2.0},
                       {"name": "Wardrobe",    "w": 1.2, "h": 0.6}],
    "study":          [{"name": "Desk",        "w": 1.4, "h": 0.6},
                       {"name": "Chair",       "w": 0.5, "h": 0.5},
                       {"name": "Bookshelf",   "w": 1.2, "h": 0.3}],
    "home_office":    [{"name": "Desk",        "w": 1.6, "h": 0.7},
                       {"name": "Chair",       "w": 0.6, "h": 0.6}],
}

BATH_FURNITURE = [
    {"name": "Shower",  "w": 0.9, "h": 0.9},
    {"name": "Vanity",  "w": 0.7, "h": 0.45},
    {"name": "Toilet",  "w": 0.55,"h": 0.75},
]

ZONE_MAP = {
    "living_room": "public", "dining": "public",
    "foyer": "service", "entrance": "service", "entry": "service",
    "kitchen": "service", "study": "service", "home_office": "service",
    "storage": "service", "utility": "service",
    "master_bedroom": "private", "bedroom_2": "private",
    "bedroom_3": "private", "bedroom_4": "private",
    "master_bathroom": "bathroom", "bathroom_2": "bathroom",
    "bathroom_3": "bathroom",
}

BATH_MAP = {
    "master_bedroom": "master_bathroom",
    "bedroom_2": "bathroom_2",
    "bedroom_3": "bathroom_3",
}

BALCONY_ROOMS = ["balcony", "balcony_living", "balcony_master",
                 "balcony_bedroom", "terrace"]

def get_zone(name):
    n = name.lower()
    for k, v in ZONE_MAP.items():
        if k in n: return v
    if "bedroom" in n: return "private"
    if "bathroom" in n: return "bathroom"
    if "balcony" in n: return "balcony"
    return "service"

def sqft_to_m2(sqft): return sqft * 0.0929

def place_furniture(items, rx, ry, rw, rh):
    placed, fx, fy, row_h = [], rx+0.25, ry+0.25, 0
    for item in items:
        fw, fh = item["w"], item["h"]
        if fx + fw > rx + rw - 0.2:
            fx = rx + 0.25
            fy += row_h + 0.15
            row_h = 0
        if fy + fh < ry + rh - 0.2:
            placed.append({"name": item["name"],
                "x": round(fx,2), "y": round(fy,2), "w": fw, "h": fh})
            row_h = max(row_h, fh)
        fx += fw + 0.15
    return placed

def make_room(name, label, zone, x, y, w, h, area,
              doors=None, windows=None, furniture=None,
              open_plan=False, attached_bathroom=None):
    return {
        "name": name, "label": label, "zone": zone,
        "open_plan": open_plan,
        "x": round(x,2), "y": round(y,2),
        "width": round(w,2), "height": round(h,2),
        "area_sqft": area,
        "doors": doors or [],
        "windows": windows or [],
        "furniture": furniture or [],
        "attached_bathroom": attached_bathroom
    }

def generate_layout(parsed: dict) -> dict:
    rooms      = parsed["rooms"]
    total_area = parsed["total_area_sqft"]
    total_m2   = sqft_to_m2(total_area)
    PW         = round(math.sqrt(total_m2 * (4/3)), 2)
    CORRIDOR_H = 0.9
    BALCONY_D  = 1.4
    BATH_RATIO = 0.36

    # Categorize rooms from parsed input
    def find(keyword):
        return [r for r in rooms if keyword in r["name"].lower()]

    public_rooms   = [r for r in rooms if get_zone(r["name"]) == "public"]
    private_rooms  = [r for r in rooms if get_zone(r["name"]) == "private"]
    bathroom_rooms = {r["name"]: r for r in rooms if get_zone(r["name"]) == "bathroom"}
    service_rooms  = [r for r in rooms if get_zone(r["name"]) == "service"]
    balcony_rooms  = [r for r in rooms if get_zone(r["name"]) == "balcony"
                      or any(b in r["name"].lower() for b in BALCONY_ROOMS)]

    living_rooms  = sorted(find("living"), key=lambda r:-r["area_sqft"])
    dining_rooms  = sorted(find("dining"), key=lambda r:-r["area_sqft"])
    kitchen_rooms = sorted(find("kitchen"), key=lambda r:-r["area_sqft"])
    entrance_rooms= [r for r in service_rooms if any(
                     k in r["name"].lower() for k in ["entrance","foyer","entry"])]
    study_rooms   = find("study") + find("home_office")
    other_service = [r for r in service_rooms
                     if r not in entrance_rooms and r not in study_rooms
                     and r not in kitchen_rooms]

    master_bedrooms = sorted(find("master_bedroom"), key=lambda r:-r["area_sqft"])
    other_bedrooms  = sorted([r for r in private_rooms
                               if "master" not in r["name"].lower()],
                              key=lambda r:-r["area_sqft"])

    placed   = []
    balconies= []
    y        = 0

    # ── BOTTOM ROW: Entrance | Living | Dining | Kitchen ──────────────────
    # Dynamically size each based on area
    bottom_row = entrance_rooms[:1] + living_rooms + dining_rooms + kitchen_rooms
    if bottom_row:
        total_sqft = sum(r["area_sqft"] for r in bottom_row)
        total_m2_row = sqft_to_m2(total_sqft)
        row_h = max(round(total_m2_row / PW, 2), 3.8)
        scale = PW / total_sqft

        x = 0
        for i, room in enumerate(bottom_row):
            w = round(PW - x, 2) if i == len(bottom_row)-1 \
                else round(room["area_sqft"] * scale, 2)
            h = row_h
            name = room["name"]
            zone = get_zone(name)
            is_entrance = any(k in name.lower() for k in ["entrance","foyer","entry"])
            is_kitchen  = "kitchen" in name.lower()
            is_living   = "living" in name.lower()
            is_open     = is_living or "dining" in name.lower()

            windows = [{"wall": "bottom", "pos": round(x+w/2,2), "width": min(w*0.5,1.4)}] \
                      if not is_entrance else []
            doors   = [{"wall": "bottom", "pos": round(x+w/2,2)}] if is_entrance else \
                      [{"wall": "top",    "pos": round(x+w/2,2)}] if is_kitchen else []

            furn_key = name.lower() if name.lower() in FURNITURE else \
                       next((k for k in FURNITURE if k in name.lower()), None)
            furniture = place_furniture(FURNITURE[furn_key], x, y, w, h) \
                        if furn_key else []

            if is_entrance:
                furniture = [
                    {"name": "Shoe Rack", "x": round(x+0.2,2), "y": round(y+0.2,2), "w": 1.0, "h": 0.4},
                    {"name": "Console",   "x": round(x+0.2,2), "y": round(y+0.9,2), "w": 1.2, "h": 0.4},
                ]

            placed.append(make_room(
                name, name.replace("_"," ").title(), zone,
                x, y, w, h, room["area_sqft"],
                doors=doors, windows=windows,
                furniture=furniture, open_plan=is_open
            ))

            # Living room balcony — protrudes south
            if is_living and balcony_rooms:
                bal_w = round(w * 0.65, 2)
                bal_x = round(x + w * 0.15, 2)
                balconies.append({
                    "name": "balcony_living", "label": "Balcony",
                    "x": bal_x, "y": 0,
                    "width": bal_w, "depth": BALCONY_D,
                    "direction": "south",
                    "connects_to": "living_room"
                })

            x += w
        y += row_h

    # ── CORRIDOR ──────────────────────────────────────────────────────────
    corridor_y = y
    corridor_doors = []
    if bottom_row:
        # Door from corridor down to living room
        lr = next((r for r in placed if "living" in r["name"]), None)
        if lr:
            corridor_doors.append({"wall": "bottom",
                "pos": round(lr["x"] + lr["width"]/2, 2)})
        # Door from corridor down to kitchen
        kr = next((r for r in placed if "kitchen" in r["name"]), None)
        if kr:
            corridor_doors.append({"wall": "bottom",
                "pos": round(kr["x"] + kr["width"]/2, 2)})

    placed.append(make_room(
        "corridor", "Corridor", "corridor",
        0, y, PW, CORRIDOR_H, area=0,
        doors=corridor_doors
    ))
    y += CORRIDOR_H

    # ── TOP ROW: Study | Master Bedroom | Bedroom 2 ... ───────────────────
    top_row_rooms = study_rooms + master_bedrooms + other_bedrooms + other_service
    if top_row_rooms:
        total_sqft = sum(r["area_sqft"] for r in top_row_rooms)
        total_m2_row = sqft_to_m2(total_sqft)
        row_h = max(round(total_m2_row / PW, 2), 4.2)
        scale = PW / total_sqft

        x = 0
        for i, room in enumerate(top_row_rooms):
            w = round(PW - x, 2) if i == len(top_row_rooms)-1 \
                else round(room["area_sqft"] * scale, 2)
            h = row_h
            name  = room["name"]
            zone  = get_zone(name)
            is_master = "master_bedroom" in name.lower()
            is_study  = "study" in name.lower() or "office" in name.lower()

            windows = [{"wall": "top", "pos": round(x+w/2,2), "width": min(w*0.45,1.2)}]
            doors   = [{"wall": "bottom", "pos": round(x+w/2,2)}]

            furn_key = name.lower() if name.lower() in FURNITURE else \
                       next((k for k in FURNITURE if k in name.lower()), None)

            attached = None
            if is_master:
                # Attached bathroom top-right corner
                bath_w  = round(w * BATH_RATIO, 2)
                bath_h  = round(min(1.9, h * 0.42), 2)
                bath_x  = round(x + w - bath_w, 2)
                bath_y  = round(y + h - bath_h, 2)
                bath_furn = place_furniture(BATH_FURNITURE, bath_x, bath_y, bath_w, bath_h)
                attached = make_room(
                    "master_bathroom", "Master Bathroom", "bathroom",
                    bath_x, bath_y, bath_w, bath_h, area=50,
                    doors=[{"wall": "left", "pos": round(bath_y + bath_h/2, 2)}],
                    windows=[{"wall": "top", "pos": round(bath_x + bath_w/2, 2), "width": 0.6}],
                    furniture=bath_furn
                )
                placed.append(attached)
                # Furniture only in non-bath zone
                furniture = place_furniture(
                    FURNITURE.get("master_bedroom", []),
                    x, y, w - bath_w - 0.2, h
                ) if "master_bedroom" in FURNITURE else []

                # Master bedroom balcony — protrudes north
                if len(balcony_rooms) > 1 or (balcony_rooms and not balconies):
                    bal_w = round((w - bath_w) * 0.6, 2)
                    bal_x = round(x + (w - bath_w) * 0.2, 2)
                    balconies.append({
                        "name": "balcony_master", "label": "Balcony",
                        "x": bal_x, "y": round(y + h, 2),
                        "width": bal_w, "depth": BALCONY_D,
                        "direction": "north",
                        "connects_to": "master_bedroom"
                    })
            else:
                furniture = place_furniture(FURNITURE[furn_key], x, y, w, h) \
                            if furn_key else []

            placed.append(make_room(
                name, name.replace("_"," ").title(), zone,
                x, y, w, h, room["area_sqft"],
                doors=doors, windows=windows,
                furniture=furniture,
                open_plan=False,
                attached_bathroom=attached
            ))
            x += w
        y += row_h

    return {
        "plot_width": PW,
        "plot_height": round(y, 2),
        "rooms": placed,
        "balconies": balconies
    }


if __name__ == "__main__":
    import json
    from parser import parse_brief
    brief = "2BHK, 1000 sq ft, master bedroom with attached bathroom and balcony, living room with dining and home entrance, open kitchen, study room near master bedroom, common corridor, balcony to living room"
    parsed = parse_brief(brief)
    layout = generate_layout(parsed)
    print(json.dumps(layout, indent=2))