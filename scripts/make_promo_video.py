"""Animasyon GIF'lerinden ve ekran görüntülerinden Türkçe altyazılı, sessiz tanıtım videosu (MP4) üretir.

Önkoşul: önce `python scripts/capture_screenshots.py` ile GIF/PNG'leri üretin; `pip install imageio imageio-ffmpeg pillow`.
Kullanım: python scripts/make_promo_video.py [--out assets/video/tanitim.mp4]
Kareler belleğe yığılmadan doğrudan ffmpeg'e akıtılır. Video yalnızca simülasyonları gösterir; gerçek ölçüm içermez.
"""
from __future__ import annotations

import argparse
from collections.abc import Iterator
from pathlib import Path

import imageio_ffmpeg
import matplotlib
from PIL import Image, ImageDraw, ImageFont, ImageSequence

ROOT = Path(__file__).resolve().parents[1]
GIFS = ROOT / "assets" / "images" / "animations"
SHOTS = ROOT / "assets" / "images" / "screenshots"
W, H, FPS = 1280, 720, 25
FONT_PATH = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans.ttf"
BOLD_PATH = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans-Bold.ttf"
TITLE = "Elektrik ve Manyetizma Simülasyonlarının Gerçek Deneylerle Doğrulanması"

# (dosya, başlık, tek satır açıklama)
CLIPS = [
    ("rotating_loop", "Dönen çerçeve", "Akı kosinüsle, EMK sinüsle değişir: akı sıfırdan geçerken EMK en büyüktür."),
    ("magnet_through_loop", "Faraday–Lenz", "Mıknatıs halkadan geçerken çift fazlı indüksiyon EMK'sı oluşur."),
    ("circuit_live_current", "Canlı devre akımı", "Noktaların hızı kol akımıyla orantılı; direnç rengi ısınmayı gösterir."),
    ("electric_field_flow", "Elektrik alan akışı", "Parçacıklar pozitif yükten negatif yüke akar."),
    ("lc_oscillation", "LC salınımı", "Enerji sığaçtan bobine, bobinden sığaca gidip gelir."),
    ("dc_motor", "DC motor ve komütatör", "Komütatör akım yönünü çevirir; tork hep aynı yönde kalır."),
    ("cyclotron", "Siklotron", "Yarıçap büyür, her yarım dönüş aynı sürede tamamlanır."),
    ("rl_bulb", "Bobinli ampul", "Bobin akımın değişimine karşı koyar: ampul yavaş parlar."),
    ("hall_effect", "Hall etkisi", "Kenarda yük birikir; V_H işareti taşıyıcı türünü verir."),
    ("fuse_blowing", "Sigorta atması", "Aşırı akımda tel ısınır, erime sıcaklığında kopar."),
    ("lissajous", "Osiloskop: Lissajous", "Sapma, levha gerilimiyle doğru orantılıdır."),
    ("eddy_disk", "Girdap akımı diski", "Yarıklı disk daha az frenlenir (Lenz yasası)."),
    ("transformer", "Transformatör", "Akı gerilimden 90° geridedir; v_s = v_p·N_s/N_p."),
    ("compass_oscillation", "Pusula salınımı", "İğne denge açısı etrafında sönümlü salınır."),
]
STILLS = [
    ("01_ana_sayfa", "Tahmin et → Gözle → Açıkla", "12 konu sayfası, 17 günlük hayat senaryosu, 36 kazanım."),
    ("25_deney_dogrulama_ornek_veri", "Deney doğrulama", "SENTETİK örnek veri — gerçek ölçüm değildir. Öğrenciler kendi ölçümlerini yükler."),
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(BOLD_PATH if bold else FONT_PATH), size)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur] if cur else lines


def card(title: str, subtitle: str, image: Image.Image | None = None, footer: str = "") -> Image.Image:
    """1280×720 kare: üstte başlık, ortada görüntü, altta açıklama."""
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 78], fill=(31, 119, 180))
    d.text((32, 18), title, font=font(34, True), fill="white")
    if image is not None:
        box_w, box_h = W - 80, H - 78 - 110
        scale = min(box_w / image.width, box_h / image.height)
        im = image.resize((max(1, int(image.width * scale)), max(1, int(image.height * scale))), Image.LANCZOS)
        img.paste(im, ((W - im.width) // 2, 78 + (box_h - im.height) // 2 + 10))
    y = H - 100
    for line in wrap(d, subtitle, font(26), W - 80)[:2]:
        d.text((40, y), line, font=font(26), fill=(40, 40, 40))
        y += 34
    if footer:
        d.text((40, H - 30), footer, font=font(15), fill=(110, 110, 110))
    return img


def title_slide(lines: list[str], sub: str = "") -> Image.Image:
    img = Image.new("RGB", (W, H), (31, 119, 180))
    d = ImageDraw.Draw(img)
    y = 190
    for line in lines:
        for part in wrap(d, line, font(46, True), W - 140):
            d.text((70, y), part, font=font(46, True), fill="white")
            y += 62
    if sub:
        y += 20
        for part in wrap(d, sub, font(26), W - 140):
            d.text((70, y), part, font=font(26), fill=(225, 238, 248))
            y += 36
    return img


def timeline() -> Iterator[tuple[Image.Image, int]]:
    """(kare, kaç video karesi süreceği) çiftlerini tembel üretir; bellekte yalnızca tek kare tutulur."""
    yield title_slide([TITLE], "10. ve 11. sınıf elektrik–manyetizma için etkileşimli simülasyon laboratuvarı"), 4 * FPS
    name, title, caption = STILLS[0]
    yield card(title, caption, Image.open(SHOTS / f"{name}.png").convert("RGB")), 3 * FPS
    for name, title, caption in CLIPS:
        path = GIFS / f"{name}.gif"
        if not path.exists():
            print("atlandı (GIF yok):", name)
            continue
        for fr in ImageSequence.Iterator(Image.open(path)):
            yield card(title, caption, fr.convert("RGB"), "Simülasyon — gerçek ölçüm değildir"), 3
    name, title, caption = STILLS[1]
    yield card(title, caption, Image.open(SHOTS / f"{name}.png").convert("RGB"), "SENTETİK ÖRNEK VERİ"), 4 * FPS
    yield title_slide(["Açık kaynak · MIT lisanslı · testlerle doğrulanmış fizik motoru"],
                      "Yazılımın kodu ve içeriği yapay zekâ (Claude) desteğiyle hazırlanmıştır; bu videodaki animasyonlar simülasyondur, "
                      "gerçek ölçüm içermez."), int(4.5 * FPS)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "assets" / "video" / "tanitim.mp4"))
    args = ap.parse_args()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    writer = imageio_ffmpeg.write_frames(str(out), (W, H), fps=FPS, codec="libx264", quality=7, macro_block_size=1, pix_fmt_out="yuv420p")
    writer.send(None)
    total = 0
    for frame, repeat in timeline():
        data = frame.tobytes()
        for _ in range(repeat):
            writer.send(data)
        total += repeat
    writer.close()
    print(f"{out}  ({total / FPS:.1f} sn, {out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
