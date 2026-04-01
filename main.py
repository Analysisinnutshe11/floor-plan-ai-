import streamlit as st
from parser import parse_brief
from layout import generate_layout
from exporter import export_dxf
from preview import preview_layout
import json

st.set_page_config(page_title="AI Floor Plan Generator", layout="wide")

st.title("🏠 AI Floor Plan Generator")
st.markdown("*SMB Catalyst × IIT Bombay - Case B Demo by Purva Jadhav*")

st.divider()

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Client Brief")
    brief = st.text_area(
        "Describe the floor plan:",
        value="3BHK, 1500 sq ft, open kitchen, 1 study, maximize natural light",
        height=150
    )
    generate_btn = st.button("⚡ Generate Floor Plan", type="primary", use_container_width=True)

    if generate_btn:
        with st.spinner("Parsing brief with Claude AI..."):
            try:
                parsed = parse_brief(brief)
                st.success("✅ Brief parsed!")

                with st.expander("Parsed Requirements (JSON)"):
                    st.json(parsed)

            except Exception as e:
                st.error(f"Parsing failed: {e}")
                st.stop()

        with st.spinner("Generating layout..."):
            layout = generate_layout(parsed)
            st.success("✅ Layout generated!")

        with st.spinner("Exporting DXF..."):
            dxf_path = export_dxf(layout, "floor_plan.dxf")
            preview_path = preview_layout(layout, "preview.png")
            st.success("✅ DXF exported!")

        st.session_state["layout"] = layout
        st.session_state["dxf_path"] = dxf_path
        st.session_state["preview_path"] = preview_path
        st.session_state["parsed"] = parsed

with col2:
    st.subheader("Generated Floor Plan")

    if "preview_path" in st.session_state:
        st.image(st.session_state["preview_path"], use_container_width=True)

        st.divider()
        col_a, col_b = st.columns(2)

        with col_a:
            with open(st.session_state["dxf_path"], "rb") as f:
                st.download_button(
                    "⬇️ Download DXF (AutoCAD)",
                    f,
                    file_name="floor_plan.dxf",
                    mime="application/octet-stream",
                    use_container_width=True
                )

        with col_b:
            with open(st.session_state["preview_path"], "rb") as f:
                st.download_button(
                    "⬇️ Download Preview PNG",
                    f,
                    file_name="floor_plan.png",
                    mime="image/png",
                    use_container_width=True
                )

        st.subheader("Room Summary")
        rooms = st.session_state["layout"]["rooms"]
        for room in rooms:
            st.write(f"**{room['name'].replace('_',' ').title()}** — {room['area_sqft']} sqft ({room['width']}m × {room['height']}m)")
    else:
        st.info("👈 Enter a brief and click Generate to see the floor plan here.")