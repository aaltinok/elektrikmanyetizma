"""Uygulamanın ekran görüntülerini ve animasyon GIF'lerini üretir (Playwright + Chromium).

Kurulum (bir kez):  pip install playwright pillow && playwright install chromium
Kullanım:
    python scripts/capture_screenshots.py                 # tüm ekran görüntüleri + GIF'ler
    python scripts/capture_screenshots.py --only 12 19    # adında bu parçalar geçenler
    python scripts/capture_screenshots.py --no-gif        # yalnızca PNG
Çıktı: assets/images/screenshots/*.png ve assets/images/animations/*.gif
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image
from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS_DIR = ROOT / "assets" / "images" / "screenshots"
GIF_DIR = ROOT / "assets" / "images" / "animations"
PORT = 8601
BASE = f"http://localhost:{PORT}"
CHROME_ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]

Step = tuple  # ("tab"|"text"|"expander"|"fill"|"drag"|"hover", ...)


@dataclass
class Shot:
    name: str
    path: str
    steps: list[Step] = field(default_factory=list)
    height: int = 1250


SHOTS = [
    Shot("01_ana_sayfa", "", height=1500),
    Shot("02_akim_direnc_elektron_akisi", "akim-direnc"),
    Shot("03_ohm_iki_direnc_karsilastirma", "ohm-devreler", [("expander", "yan yana karşılaştır")], 1500),
    Shot("04_canli_akim_paralel_devre", "ohm-devreler",
         [("text", "Seri / paralel devre"), ("text", "paralel"), ("text", "Canlı akım")], 1400),
    Shot("05_guc_ve_sigorta", "guc-guvenlik", [("tab", "Prizde aşırı yük")]),
    Shot("06_mikrati_manyetik_alan", "manyetizma"),
    Shot("07_elektrik_alan_akisi", "elektrik-kuvvet", [("tab", "Alan akışı")], 1300),
    Shot("08_surukle_birak_yuk_laboratuvari", "elektrik-kuvvet",
         [("tab", "Sürükle-bırak"), ("drag_iframe", 0.275, 0.50, 0.40, 0.30), ("hover_iframe", 0.60, 0.66)], 1300),
    Shot("09_potansiyel_3b_yuzey", "potansiyel", [("text", "3B yüzey")], 1400),
    Shot("10_duzgun_alan_parcacik", "duzgun-alan-siga"),
    Shot("11_manyetik_alan_akisi", "manyetik-alan", [("expander", "Alan akışını animasyonla gör")], 1500),
    Shot("12_lorentz_3b_sarmal", "lorentz", [("tab", "Sarmal yörünge")], 1300),
    Shot("13_kutle_spektrometresi", "lorentz", [("tab", "Kütle spektrometresi")], 1300),
    Shot("14_lorentz_periyot_karsilastirma", "lorentz", [("tab", "Karşılaştır")], 1300),
    Shot("15_faraday_miknatis_halka", "faraday-lenz", [("tab", "Mıknatıs–halka")], 1500),
    Shot("16_faraday_miknatisi_surukle", "faraday-lenz",
         [("tab", "Mıknatısı sürükle"), ("drag_iframe", 0.171, 0.13, 0.171, 0.40, 6), ("drag_iframe", 0.171, 0.40, 0.171, 0.72, 6)], 1400),
    Shot("17_girdap_akimi_freni", "faraday-lenz", [("tab", "Girdap akımı freni")], 1300),
    Shot("18_kablosuz_sarj", "faraday-lenz", [("tab", "Kablosuz şarj")], 1300),
    Shot("19_donen_cerceve", "faraday-lenz", [("tab", "Dönen çerçeve")], 1500),
    Shot("20_rlc_fazor_animasyonu", "ac-transformator", [("tab", "Seri RLC"), ("expander", "Dönen fazörler")], 2300),
    Shot("21_transformator_animasyonu", "ac-transformator", [("tab", "Transformatör"), ("expander", "Çekirdekteki akı")], 1900),
    Shot("22_enerji_nakli", "ac-transformator", [("tab", "Enerji nakli")], 1300),
    Shot("23_gunluk_hayat_senaryosu", "akim-direnc",
         [("tab", "Günlük hayat"), ("fill", "Bir sayı gir", "0.713"), ("click_nth", "Kontrol et", 0)], 1500),
    Shot("24_tahmin_et_geri_bildirim", "akim-direnc",
         [("tab", "Tahmin et"), ("text", "2 katına çıkar"), ("click_nth", "Tahminimi kaydet", 0)], 1300),
    Shot("25_deney_dogrulama_ornek_veri", "deney-dogrulama", [("text", "Örnek (sentetik) veriyi kullan")], 1700),
    Shot("26_degerlendirme", "degerlendirme", height=1100),
    Shot("28_lc_salinimi", "ac-transformator", [("tab", "LC salınımı")], 1500),
    Shot("29_dc_motor_komutator", "manyetik-kuvvet", [("tab", "Ek animasyonlar")], 1500),
    Shot("30_hall_etkisi", "manyetik-kuvvet", [("tab", "Ek animasyonlar"), ("text", "Hall etkisi")], 1500),
    Shot("31_siklotron", "lorentz", [("tab", "Siklotron")], 1300),
    Shot("32_bobinli_ampul", "faraday-lenz", [("tab", "Bobinli ampul")], 1200),
    Shot("33_girdap_diski", "faraday-lenz", [("tab", "Girdap diski")], 1500),
    Shot("34_pusula_salinimi", "manyetizma", [("tab", "Ek animasyonlar")], 1300),
    Shot("35_demir_tozu", "manyetizma", [("tab", "Ek animasyonlar"), ("text", "Demir tozu ile alan çizgileri")], 1400),
    Shot("36_sigorta_atmasi", "guc-guvenlik", [("tab", "Sigorta atması")], 1500),
    Shot("37_osiloskop_lissajous", "duzgun-alan-siga", [("tab", "Ek animasyonlar"), ("text", "Osiloskop / katot ışınlı tüp")], 1500),
    Shot("38_dielektrik_kaymasi", "duzgun-alan-siga", [("tab", "Ek animasyonlar"), ("text", "Dielektrik levha kayması")], 1500),
    Shot("39_pil_uc_gerilimi", "ohm-devreler", [("text", "🎬 Pil uç gerilimi (animasyon)")], 1300),
    Shot("27_erisilebilirlik_renk_kormu_ve_aciklama", "ac-transformator",
         [("tab", "Enerji nakli"), ("text", "Renk körlüğü dostu palet"), ("text", "Grafik açıklamalarını göster"), ("wait", 3.0)], 1500),
]
GIFS = [  # (ad, sayfa, adımlar, kaçıncı Plotly grafiği, yöntem)
    ("rotating_loop", "faraday-lenz", [("tab", "Dönen çerçeve")], 0, "slider"),
    ("magnet_through_loop", "faraday-lenz", [("tab", "Mıknatıs–halka")], 0, "slider"),
    ("transformer", "ac-transformator", [("tab", "Transformatör"), ("expander", "Çekirdekteki akı")], 1, "slider"),
    ("phasor", "ac-transformator", [("tab", "Seri RLC"), ("expander", "Dönen fazörler")], 3, "slider"),
    ("electric_field_flow", "elektrik-kuvvet", [("tab", "Alan akışı")], 0, "slider"),
    ("circuit_live_current", "ohm-devreler", [("text", "Seri / paralel devre"), ("text", "paralel"), ("text", "Canlı akım")], 0, "slider"),
    ("lc_oscillation", "ac-transformator", [("tab", "LC salınımı")], 0, "slider"),
    ("dc_motor", "manyetik-kuvvet", [("tab", "Ek animasyonlar")], 0, "slider"),
    ("hall_effect", "manyetik-kuvvet", [("tab", "Ek animasyonlar"), ("text", "Hall etkisi")], 0, "slider"),
    ("cyclotron", "lorentz", [("tab", "Siklotron")], 0, "slider"),
    ("rl_bulb", "faraday-lenz", [("tab", "Bobinli ampul")], 0, "slider"),
    ("eddy_disk", "faraday-lenz", [("tab", "Girdap diski")], 0, "slider"),
    ("compass_oscillation", "manyetizma", [("tab", "Ek animasyonlar")], 0, "slider"),
    ("iron_filings", "manyetizma", [("tab", "Ek animasyonlar"), ("text", "Demir tozu ile alan çizgileri")], 0, "slider"),
    ("fuse_blowing", "guc-guvenlik", [("tab", "Sigorta atması")], 0, "slider"),
    ("lissajous", "duzgun-alan-siga", [("tab", "Ek animasyonlar"), ("text", "Osiloskop / katot ışınlı tüp")], 0, "slider"),
    ("dielectric_slab", "duzgun-alan-siga", [("tab", "Ek animasyonlar"), ("text", "Dielektrik levha kayması")], 0, "slider"),
    ("battery_load", "ohm-devreler", [("text", "🎬 Pil uç gerilimi (animasyon)")], 0, "slider"),
    ("lorentz_period_compare", "lorentz", [("tab", "Karşılaştır")], 0, "slider"),
]


def start_server() -> subprocess.Popen:
    proc = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app/main.py", "--server.headless", "true",
                             "--server.port", str(PORT), "--browser.gatherUsageStats", "false"], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        try:
            import urllib.request
            urllib.request.urlopen(f"{BASE}/_stcore/health", timeout=1)
            return proc
        except Exception:
            time.sleep(1)
    proc.terminate()
    raise RuntimeError("Streamlit sunucusu başlamadı")


def settle(page: Page, extra: float = 1.6) -> None:
    page.wait_for_selector('[data-testid="stApp"]', timeout=30000)
    try:
        page.wait_for_selector('[data-testid="stStatusWidget"]', state="detached", timeout=20000)
    except Exception:
        pass
    time.sleep(extra)


def run_steps(page: Page, steps: list[Step]) -> None:
    for step in steps:
        kind = step[0]
        if kind == "wait":
            time.sleep(step[1])
        elif kind == "tab":
            page.get_by_role("tab", name=re.compile(step[1])).first.click()
        elif kind == "text":
            page.get_by_text(step[1], exact=True).first.click()
        elif kind == "expander":
            page.get_by_text(re.compile(step[1])).first.click()
        elif kind == "fill":
            page.get_by_placeholder(step[1]).first.fill(step[2])
            page.keyboard.press("Enter")
        elif kind == "click_nth":
            page.get_by_role("button", name=step[1]).nth(step[2]).click()
        elif kind in ("drag_iframe", "hover_iframe"):
            box = page.frame_locator("iframe").first.locator("canvas").bounding_box()   # kesirler tuvale göredir
            fx = lambda f: box["x"] + f * box["width"]   # noqa: E731
            fy = lambda f: box["y"] + f * box["height"]  # noqa: E731
            if kind == "drag_iframe":
                n = step[5] if len(step) > 5 else 8
                page.mouse.move(fx(step[1]), fy(step[2]))
                page.mouse.down()
                for k in range(1, n + 1):
                    page.mouse.move(fx(step[1] + (step[3] - step[1]) * k / n), fy(step[2] + (step[4] - step[2]) * k / n))
                    time.sleep(0.04)
                page.mouse.up()
            else:
                page.mouse.move(fx(step[1]), fy(step[2]))
        if kind in ("drag_iframe", "hover_iframe"):
            time.sleep(0.15)          # EMK grafiğindeki tepe kaybolmasın
        else:
            settle(page, 1.2)


def shoot(page: Page, shot: Shot) -> Path:
    page.set_viewport_size({"width": 1440, "height": shot.height})
    page.goto(f"{BASE}/{shot.path}")
    settle(page, 2.5)
    run_steps(page, shot.steps)
    time.sleep(0.8)
    out = SHOTS_DIR / f"{shot.name}.png"
    page.screenshot(path=str(out))
    return out


def wait_until_stable(plot, timeout: float = 15.0) -> None:
    """Grafik kutusu iki ardışık okumada aynı olana kadar bekler (sekme/radyo değişiminden sonra yeniden çizim)."""
    last, start = None, time.time()
    while time.time() - start < timeout:
        box = plot.bounding_box()
        if box and last and all(abs(box[k] - last[k]) < 1 for k in box):
            return
        last = box
        time.sleep(0.6)


def make_gif(page: Page, name: str, path: str, steps: list[Step], plot_index: int, method: str, max_frames: int = 36) -> Path:
    import io

    import numpy as np

    page.set_viewport_size({"width": 1440, "height": 1500})
    page.goto(f"{BASE}/{path}")
    settle(page, 2.5)
    run_steps(page, steps)
    plot = page.locator(".js-plotly-plot:visible").nth(plot_index)   # gizli sekmelerdeki grafikleri sayma
    wait_until_stable(plot)                                          # grafik yeniden çizilip boyutu sabitlenene kadar bekle
    plot.evaluate("e => e.scrollIntoView({block: 'center'})")        # kararlılık beklemeden kaydır
    wait_until_stable(plot)
    frames: list[Image.Image] = []
    ref_size: list[tuple[int, int]] = []
    sizes_seen: set[tuple[int, int]] = set()

    def grab() -> Image.Image | None:
        """Grafiğin güncel konumunu kırparak alır; ilk kareden farklı boyutlu (yeniden çizim sırasında) kareleri atlar."""
        img = Image.open(io.BytesIO(page.screenshot(clip=plot.bounding_box()))).convert("RGB")
        sizes_seen.add(img.size)
        if not ref_size:
            ref_size.append(img.size)
        return img if img.size == ref_size[0] else None

    if method == "slider":
        box = plot.locator(".slider-rail-rect").first.bounding_box()
        vp = page.viewport_size
        for k in range(max_frames):
            x = box["x"] + 2 + (box["width"] - 4) * k / (max_frames - 1)
            page.mouse.click(x, box["y"] + box["height"] / 2)
            page.mouse.move(vp["width"] - 6, vp["height"] - 6)   # fare grafikten çıksın (araç çubuğu görünmesin); kenar çubuğuna dokunma
            time.sleep(0.4)          # ağır şekillerde (ör. 820 px transformatör) yeniden çizim bitsin
            fr = grab()
            if fr is not None:
                frames.append(fr)
    else:
        page.get_by_text("▶ Oynat").nth(0).click()
        for _ in range(max_frames):
            fr = grab()
            if fr is not None:
                frames.append(fr)
            time.sleep(0.05)
    arrays = [np.asarray(f, dtype=float) for f in frames]
    moving = sum(np.abs(a - b).mean() > 0.02 for a, b in zip(arrays, arrays[1:]))
    if method == "slider" and len(frames) < 0.8 * max_frames:   # boyutu uymayan kareler atıldıysa yetersiz
        raise RuntimeError(f"{name}: yalnızca {len(frames)}/{max_frames} kare yakalandı (grafik boyutu değişti: {sizes_seen})")
    if len(frames) < 10 or moving < 0.4 * (len(frames) - 1):   # kareler değişmiyorsa (sayfa yüklenmemiş/yük altında) yeniden denenir
        raise RuntimeError(f"{name}: animasyon hareketsiz yakalandı ({moving}/{len(frames) - 1})")
    width = 760
    frames = [f.resize((width, int(f.height * width / f.width))) for f in frames]
    GIF_DIR.mkdir(parents=True, exist_ok=True)
    out = GIF_DIR / f"{name}.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=110, loop=0, optimize=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="adı bu parçaları içeren çekimler")
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--no-png", action="store_true")
    args = ap.parse_args()
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    server = start_server()
    failures, js_errors = [], []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=CHROME_ARGS)
            page = browser.new_page()
            page.goto(BASE + "/")           # ısınma: yönlendirici ilk yüklemede sayfaları henüz kaydetmemiş olabilir
            settle(page, 4.0)
            page.on("pageerror", lambda e: js_errors.append(str(e)))
            page.on("console", lambda m: js_errors.append(m.text) if m.type == "error" else None)
            wanted = lambda n: not args.only or any(o in n for o in args.only)  # noqa: E731
            if not args.no_png:
                for shot in filter(lambda s: wanted(s.name), SHOTS):
                    for attempt in (1, 2):      # ilk deneme başarısızsa bir kez daha dene
                        try:
                            print("PNG ", shoot(page, shot).name)
                            break
                        except Exception as err:  # noqa: BLE001 — bir çekim bozulsa da diğerleri sürsün
                            if attempt == 2:
                                failures.append((shot.name, str(err)[:200]))
            if not args.no_gif:
                for name, path, steps, idx, method in filter(lambda g: wanted(g[0]), GIFS):
                    for attempt in (1, 2, 3):
                        try:
                            print("GIF ", make_gif(page, name, path, steps, idx, method).name)
                            break
                        except Exception as err:  # noqa: BLE001
                            if attempt == 3:
                                failures.append((name, str(err)[:200]))
            browser.close()
    finally:
        server.terminate()
    for name, err in failures:
        print("HATA", name, err)
    noise = [e for e in js_errors if "favicon" not in e and "Failed to load resource" not in e]
    print(f"JS/konsol hataları: {len(noise)}", *noise[:5], sep="\n  ")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
