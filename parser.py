import os
import json
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

def parse_brief(brief: str) -> dict:
    prompt = f"""
You are an architectural layout assistant. Parse the following client brief into structured JSON.

Brief: "{brief}"

Return ONLY valid JSON with this exact structure, nothing else:
{{
  "total_area_sqft": <number>,
  "rooms": [
    {{
      "name": "<room name>",
      "area_sqft": <number>,
      "priority": <1=high, 2=medium, 3=low>,
      "adjacency": ["<room it should be near>"]
    }}
  ],
  "constraints": {{
    "natural_light": <true/false>,
    "open_kitchen": <true/false>,
    "plot_shape": "rectangular"
  }}
}}

Rules:
- All room areas must sum to total_area_sqft
- Include bathrooms even if not mentioned (1 per bedroom minimum)
- Typical splits: master bedroom 180sqft, bedroom 150sqft, living 300sqft, kitchen 120sqft, bathroom 50sqft, study 100sqft
- Use snake_case for room names: living_room, master_bedroom, bedroom_2, kitchen, dining, study, master_bathroom, bathroom_2
"""
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


def generate_ai_layout(parsed: dict) -> dict:
    """Ask Claude to generate the actual room coordinates."""
    rooms_summary = "\n".join([
        f"- {r['name']}: {r['area_sqft']} sqft, adjacency: {r['adjacency']}"
        for r in parsed["rooms"]
    ])

    total = parsed["total_area_sqft"]

    prompt = f"""
You are an expert architectural layout engine. 
Generate a realistic, structured floor plan layout for the following rooms.

Total area: {total} sqft
Rooms:
{rooms_summary}

Rules:
1. Plot is rectangular. Assume ~13.5m wide.
2. Use 3 horizontal zones stacked bottom to top:
   - BOTTOM ROW (y=0): Public rooms — living_room, dining (these face the street, get natural light from bottom)
   - MIDDLE ROW: Service rooms — kitchen, study, storage
   - TOP ROW: Private rooms — bedrooms, bathrooms (bathrooms always next to their bedroom)
3. Within each row, rooms sit FLUSH side by side with NO gaps. Rows must span full plot width.
4. All room widths in a row must sum exactly to plot_width (13.5m).
5. Room height = area_m2 / width. 1 sqft = 0.0929 m2.
6. Doors go on the wall facing the adjacent zone (bottom wall for public, bottom wall for service, bottom wall for private).
7. Windows: public rooms get bottom windows, private/service get top windows.
8. Add basic furniture inside each room with x,y coordinates relative to room origin.

Return ONLY valid JSON, no explanation:
{{
  "plot_width": 13.5,
  "plot_height": <total height>,
  "rooms": [
    {{
      "name": "<snake_case>",
      "label": "<Title Case>",
      "zone": "<public|service|private>",
      "x": <float>,
      "y": <float>,
      "width": <float>,
      "height": <float>,
      "area_sqft": <number>,
      "doors": [{{"wall": "bottom", "pos": <x center of door>}}],
      "windows": [{{"wall": "bottom"|"top", "pos": <center>, "width": 1.0}}],
      "furniture": [
        {{"name": "<item>", "x": <float>, "y": <float>, "w": <float>, "h": <float>}}
      ]
    }}
  ]
}}
"""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


if __name__ == "__main__":
    brief = "3BHK, 1500 sq ft, open kitchen, 1 study, maximize natural light"
    parsed = parse_brief(brief)
    layout = generate_ai_layout(parsed)
    print(json.dumps(layout, indent=2))