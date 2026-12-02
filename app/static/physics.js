// Tarayıcıda çalışan etkileşimli laboratuvarlar için fizik bağıntıları (SI).
// Python karşılıkları: physics/induction/faraday.py, physics/fields/electric_field.py, potential.py.
// tests/test_js_physics.py, bu dosyayı Python motoruyla sayısal olarak karşılaştırır.
(function (root, factory) {
  if (typeof module === "object" && module.exports) { module.exports = factory(); }
  else { root.PHYS = factory(); }
})(typeof self !== "undefined" ? self : this, function () {
  const K = 8.9875517923e9;          // Coulomb sabiti (N·m²/C²)
  const MU0 = 4e-7 * Math.PI;        // boşluğun manyetik geçirgenliği (T·m/A)

  // Eksendeki manyetik dipolün dairesel halkadan geçen akısı (Wb): Φ = μ₀ m a² / (2 (a² + z²)^{3/2})
  function dipoleFlux(m, a, z) { return MU0 * m * a * a / (2 * Math.pow(a * a + z * z, 1.5)); }

  // Faraday: ε = −N ΔΦ/Δt (V)
  function emf(turns, dPhi, dt) { return -turns * dPhi / dt; }

  // Zaman damgalı akı örneklerinden (hist: [{t [s], phi [Wb]}, ...]) anlık EMK (V).
  // Referans, güncel örnekten en az minDt önceki en yeni örnektir; kare hızı düşse de türev sıfıra düşmez.
  function emfFromHistory(hist, turns, minDt) {
    const n = hist.length; if (n < 2) return 0;
    const cur = hist[n - 1]; let ref = hist[0];
    for (let i = n - 2; i >= 0; i--) { ref = hist[i]; if (cur.t - hist[i].t >= minDt) break; }
    const dt = cur.t - ref.t;
    return dt > 1e-4 ? emf(turns, cur.phi - ref.phi, dt) : 0;
  }

  // Nokta yüklerin (q [C], x, y [m]) potansiyeli (V); merkeze yakın bölgede minR ile sınırlanır
  function potentialAt(x, y, charges, minR) {
    let v = 0; const lim = minR || 1e-3;
    for (const c of charges) v += K * c.q / Math.max(Math.hypot(x - c.x, y - c.y), lim);
    return v;
  }

  // Nokta yüklerin elektrik alanı [Ex, Ey] (N/C)
  function fieldAt(x, y, charges, minR) {
    let ex = 0, ey = 0; const lim = minR || 1e-3;
    for (const c of charges) {
      const dx = x - c.x, dy = y - c.y, r = Math.max(Math.hypot(dx, dy), lim);
      const s = K * c.q / (r * r * r); ex += s * dx; ey += s * dy;
    }
    return [ex, ey];
  }
  return { K, MU0, dipoleFlux, emf, emfFromHistory, potentialAt, fieldAt };
});
