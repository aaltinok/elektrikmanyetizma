"""10. sınıf — Elektrik akımı, potansiyel fark ve iletken direnci (10.1.1.1, 10.1.1.2)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st  # noqa: E402

from app.components.page import footer, header, setup_page, standard_tabs  # noqa: E402
from app.components.plot_viewer import show_plotly  # noqa: E402
from app.components.slider_panel import Param, slider_panel  # noqa: E402
from physics.circuits import current_resistance as cr  # noqa: E402
from viz.animations.electron_flow import electron_flow_figure  # noqa: E402

PAGE_ID, CODES = "akim_direnc", ["10.1.1.1", "10.1.1.2"]
setup_page("Akım ve direnç", "🔌")
header("Elektrik akımı, potansiyel fark ve direnç", CODES, "🔌")
explore = standard_tabs(PAGE_ID, CODES)

with explore:
    left, right = st.columns([1, 1.3])
    with left:
        st.subheader("1) Akım şiddeti")
        a = slider_panel([Param("q", "Geçen yük", 1, 120, 20, 1, "C"), Param("t", "Süre", 1, 60, 10, 1, "s")], "ak")
        i = cr.current(a["q"], a["t"])
        st.metric("Akım şiddeti I = q / t", f"{i:.2f} A")
        st.caption(f"Bu yük ≈ {cr.electron_count(a['q']):.2e} elektrona karşılık gelir.")

        st.subheader("2) Telin direnci")
        material = st.selectbox("Malzeme", list(cr.RESISTIVITY), index=1, key="ak_mat")
        w = slider_panel([Param("L", "Uzunluk", 0.5, 20.0, 5.0, 0.5, "m"),
                          Param("d", "Çap", 0.2, 3.0, 1.0, 0.1, "mm")], "ak2")
        area = cr.area_from_diameter(w["d"] * 1e-3)
        r = cr.wire_resistance(cr.RESISTIVITY[material], w["L"], area)
        c1, c2 = st.columns(2)
        c1.metric("Kesit alanı A", f"{area * 1e6:.3f} mm²")
        c2.metric("Direnç R = ρℓ/A", f"{r:.3f} Ω")
    with right:
        st.subheader("Elektron akışı")
        rel = min(1.0, i / 6.0)  # görsel hız: 0–6 A aralığı
        show_plotly(electron_flow_figure(rel), key="ak_flow")
        st.caption("Elektronlar (−) geleneksel akımın tersine hareket eder. Gerçekte sürüklenme hızı "
                   "çok küçüktür; animasyon yalnızca bağıl hızı gösterir.")
        v_d = cr.drift_velocity(max(i, 1e-9), cr.COPPER_FREE_ELECTRON_DENSITY, area)
        st.metric("Bakır telde sürüklenme hızı (bu akımla)", f"{v_d * 1e3:.4f} mm/s")
footer()
