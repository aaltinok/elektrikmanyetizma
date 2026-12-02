"""data/content/kazanimlar.json dosyasından docs/kazanim_esleme_tablosu.md üretir.

Kullanım:  python scripts/generate_kazanim_tablosu.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    items = json.loads((ROOT / "data/content/kazanimlar.json").read_text(encoding="utf-8"))
    lines = ["# Kazanım eşleme tablosu", "",
             "> Bu dosya `scripts/generate_kazanim_tablosu.py` ile `kazanimlar.json`'dan üretilir; elle düzenlemeyin.",
             "> Kazanım başlıkları kısaltılmıştır; resmî ifadeler için güncel MEB öğretim programına bakınız.", ""]
    for grade in (10, 11):
        group = [k for k in items if k["sinif"] == grade]
        lines += [f"## {grade}. sınıf ({len(group)} kazanım)", "",
                  "| Kazanım kodu | Kazanım | Fizik modülü | Sayfa |", "|---|---|---|---|"]
        for k in group:
            lines.append(f"| {k['kod']} | {k['baslik']} | `{k['modul']}` | `{Path(k['sayfa']).name}` |")
        lines.append("")
    lines.append(f"**Toplam:** {len(items)} kazanım (10. sınıf: "
                 f"{sum(k['sinif'] == 10 for k in items)}, 11. sınıf: {sum(k['sinif'] == 11 for k in items)}).")
    out = ROOT / "docs/kazanim_esleme_tablosu.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Yazıldı: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
