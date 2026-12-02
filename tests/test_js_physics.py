"""Tarayıcı laboratuvarlarının JavaScript fiziği, Python motoruyla sayısal olarak karşılaştırılır."""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from app.components.js_labs import charge_lab_html, magnet_lab_html
from physics.fields.electric_field import field_vector
from physics.fields.potential import potential_grid
from physics.induction.faraday import dipole_flux_through_loop, induced_emf

ROOT = Path(__file__).resolve().parents[1]
PHYS_JS = ROOT / "app" / "static" / "physics.js"
needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node bulunamadı")


def run_js(expression: str):
    code = f"const P=require({json.dumps(str(PHYS_JS))}); console.log(JSON.stringify({expression}));"
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True, timeout=30)
    return json.loads(out.stdout)


@needs_node
def test_dipole_flux_matches_python():
    z = np.linspace(-0.2, 0.2, 9)
    js = run_js(f"{json.dumps(list(z))}.map(z=>P.dipoleFlux(1.3,0.02,z))")
    assert js == pytest.approx(list(dipole_flux_through_loop(1.3, 0.02, z)), rel=1e-12)


@needs_node
def test_faraday_emf_matches_python():
    assert run_js("P.emf(100, 2e-6, 0.01)") == pytest.approx(induced_emf(100, 2e-6, 0.01), rel=1e-12)


@needs_node
@pytest.mark.parametrize("interval_ms", [8, 16, 50, 120, 400])   # hızlı ekrandan çok yavaş cihaza kare aralıkları
def test_emf_from_history_independent_of_frame_rate(interval_ms):
    """Φ doğrusal azalırken ε = −N·dΦ/dt sabit olmalı; kare hızı düşse bile sıfıra düşmemeli."""
    n_turns, slope = 100, -2e-6                                  # Wb/s
    hist = [{"t": 0.001 * interval_ms * k, "phi": slope * 0.001 * interval_ms * k} for k in range(12)]
    got = run_js(f"P.emfFromHistory({json.dumps(hist)}, {n_turns}, 0.03)")
    assert got == pytest.approx(-n_turns * slope, rel=1e-9)


@needs_node
def test_emf_from_history_edge_cases():
    assert run_js("P.emfFromHistory([], 100, 0.03)") == 0
    assert run_js("P.emfFromHistory([{t:0,phi:1}], 100, 0.03)") == 0
    assert run_js("P.emfFromHistory([{t:1,phi:1},{t:1,phi:2}], 100, 0.03)") == 0   # dt = 0 → bölme yok
    # durunca (akı sabit) EMK sıfır
    steady = [{"t": 0.02 * k, "phi": 5e-6} for k in range(10)]
    assert run_js(f"P.emfFromHistory({json.dumps(steady)}, 100, 0.03)") == 0


@needs_node
def test_potential_and_field_match_python():
    rng = np.random.default_rng(1)
    charges = [(3e-6, -0.9, 0.1), (-2e-6, 0.8, -0.3), (1e-6, 0.0, 1.0)]
    js_charges = json.dumps([{"q": q, "x": x, "y": y} for q, x, y in charges])
    pts = rng.uniform(-1.5, 1.5, size=(12, 2))
    pts = pts[[np.min([np.hypot(px - c[1], py - c[2]) for c in charges]) > 0.1 for px, py in pts]]
    js_v = run_js(f"{json.dumps(pts.tolist())}.map(p=>P.potentialAt(p[0],p[1],{js_charges},1e-3))")
    py_v = potential_grid(pts[:, 0], pts[:, 1], charges)
    assert js_v == pytest.approx(list(py_v), rel=1e-10)
    js_e = run_js(f"{json.dumps(pts.tolist())}.map(p=>P.fieldAt(p[0],p[1],{js_charges},1e-3))")
    ex, ey = field_vector(pts[:, 0], pts[:, 1], charges)
    assert np.array(js_e) == pytest.approx(np.stack([ex, ey], axis=1), rel=1e-10)


@needs_node
def test_physics_js_is_syntactically_valid_and_labs_inline_scripts_parse(tmp_path):
    for name, html in (("magnet", magnet_lab_html(100, 1.0, 0.02)), ("charge", charge_lab_html([(3, -0.9, 0), (-3, 0.9, 0)]))):
        scripts = html.split("<script>")[1:]
        for k, chunk in enumerate(scripts):
            body = chunk.split("</script>")[0]
            f = tmp_path / f"{name}_{k}.js"
            f.write_text(body, encoding="utf-8")
            subprocess.run(["node", "--check", str(f)], check=True, capture_output=True, timeout=30)


def test_templates_fully_rendered():
    for html in (magnet_lab_html(120, 2.0, 0.03), charge_lab_html([(2.0, 0.0, 0.0)])):
        assert "__" not in html.replace("__proto__", "")           # kalan yer tutucu yok
        assert "PHYS" in html and "<canvas" in html
    assert "const N=120" in magnet_lab_html(120, 2.0, 0.03)
    assert '"q": 2.0' in charge_lab_html([(2.0, 0.0, 0.0)])


def test_magnet_lab_rejects_invalid_parameters():
    for args in ((0, 1.0, 0.02), (10, -1.0, 0.02), (10, 1.0, 0.0)):
        with pytest.raises(ValueError):
            magnet_lab_html(*args)
