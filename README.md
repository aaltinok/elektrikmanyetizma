# ⚡🧲 Elektrik ve Manyetizma Laboratuvarı

10. ve 11. sınıf elektrik–manyetizma kazanımlarının tamamını kapsayan, **Python + Streamlit** tabanlı
etkileşimli simülasyonlar. Her konu **Tahmin et → Gözle → Açıkla** döngüsüyle işlenir. TÜBİTAK 2204-A
projesi için hazırlanmıştır. **Proje adı (öneri):** *Elektrik ve Manyetizma Simülasyonlarının Gerçek Deneylerle Doğrulanması*.

| | |
|---|---|
| Kapsam | 10. sınıf 9, 11. sınıf 27 kazanım (toplam 36) — `docs/kazanim_esleme_tablosu.md` |
| Sayfalar | 12 konu sayfası + ana sayfa + değerlendirme + **deney doğrulama** (toplam 15); her konuda Keşfet · Tahmin · Günlük hayat · Kavramlar · Mini test |
| Soru havuzu | 108 soru (her kazanımda en az 3), 3 paralel form (A/B/C), 31 tahmin sorusu |
| Günlük hayat | 17 senaryo, 54 sayısal soru; cevaplar fizik motoruyla yeniden hesaplanarak test edilir |
| Ek deneyler | Girdap akımı freni, kablosuz şarj, dönen çerçeve, kütle spektrometresi, 3B sarmal yörünge, 3B potansiyel yüzeyi, enerji nakli |
| Fizik motoru | NumPy tabanlı, SI birimli, birim testli (`physics/`) |
| Görselleştirme | Plotly (grafik, animasyon), Matplotlib (alan çizgileri) |
| Testler | 269 `pytest` — fizik, içerik ve senaryo bütünlüğü, görselleştirme/animasyon, JS–Python tutarlılığı, TÜBİTAK biçim kuralları, her sayfa için Streamlit duman ve etkileşim testi |

## Hızlı başlangıç

```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/main.py                         # http://localhost:8501
pytest                                            # testler
```

Docker: `docker compose up --build`. Ayrıntılar: `docs/kurulum.md`.

## Görsel ve etkileşimli özellikler (öne çıkanlar)

- **Animasyon denetimleri:** oynat/durdur, başa sar, 0,25×–2× hız, kare kaydırıcısı.
- **Canlı devre akımı:** akım noktaları kol akımıyla orantılı hızda akar; direnç rengi ısınmayı (I²R) gösterir.
- **Alan akış parçacıkları:** elektrik ve manyetik alanda akan parçacıklar.
- **Tarayıcıda çalışan laboratuvarlar:** sürüklenebilir mıknatıs–halka (Φ, ε, galvanometre) ve sürükle-bırak yük laboratuvarı
  (V ve E anında); JavaScript fiziği Python motoruyla birebir testle doğrulanır.
- **Fazör, rezonans taraması, transformatör ve dönen çerçeve animasyonları; 3B yüzey ve sarmal yörünge.**
- **12 ek animasyon (her biri fizik motoruyla testli):** LC salınımı (enerji alışverişi), DC motor ve komütatör, siklotron,
  bobinli ampul gecikmesi, pusula iğnesinin sönümlü salınımı, sigorta atması, Hall etkisi, osiloskop/Lissajous,
  pil uç gerilimi ve en büyük güç, girdap akımı diski, dielektrik kayması, demir tozu ile alan çizgileri.
- **Tanıtım videosu:** `python scripts/make_promo_video.py` (Türkçe altyazılı, sessiz; yalnızca simülasyon gösterir).
- **Erişilebilirlik:** renk körlüğü paleti, hareketi azaltma, her grafik için metin açıklaması.
- **Gezinme:** Türkçe başlıklı, bölümlü menü.
- Ekran görüntüleri ve GIF'ler: `docs/ekran_goruntuleri.md`.

## Neler var?

- **10. sınıf:** akım–direnç (elektron akışı animasyonu), Ohm ve seri/paralel devre şemaları, güç–enerji ve
  güvenlik (sigorta, vücuttan geçen akım), mıknatıs/tel/pusula.
- **11. sınıf:** Coulomb ve alan çizgileri, eşpotansiyel harita, düzgün alanda parçacık ve sığaç/RC,
  tel–halka–solenoid, manyetik kuvvet ve tork, Lorentz yörüngesi (Boris integratörü), Faraday–Lenz
  (mıknatıs–halka üçlü grafik), öz-indüksiyon, jeneratör, AC/RLC/rezonans, transformatör.
- **Günlük hayat senaryoları:** şarj kablosu, el feneri, elektrikli araç şarjı, mutfakta sigorta, yüksek gerilim hattı altında pusula, statik kıvılcım, defibrilatör, röle bobini, hoparlör/motor, kutup ışıkları, kütle spektrometresi, bisiklet dinamosu, kablosuz şarj, enerji nakil hattı, şarj adaptörü, radyo ayarı.
- **Ek deneyler:** Faraday–Lenz sayfasında girdap akımı freni, kablosuz şarj (karşılıklı indüksiyon) ve dönen çerçeve animasyonu; Lorentz sayfasında 3B sarmal yörünge ve kütle spektrometresi; potansiyel sayfasında 3B yüzey; AC sayfasında enerji nakli (neden yüksek gerilim?).
- **Araştırma desteği:** katılımcı kodu, ön/son test aşaması, **Form A/B/C** seçimi, anonim olay günlüğü (tahmin, test, senaryo) ve CSV dışa aktarma.

## Dizin yapısı

```
app/        Streamlit arayüzü (main.py yönlendirici, pages/, components/, utils/, static/ JS laboratuvarları)
physics/    Saf fizik hesapları (circuits, magnetism_10, fields, magnetism_11, induction, ac)
viz/        Grafik ve animasyon katmanı (plots_2d/, animations/, accessibility.py)
data/       content/ (kazanım, soru, yanılgı, özet), raw/ ve processed/ (araştırma verisi)
tests/      Birim, içerik, görselleştirme ve entegrasyon testleri
notebooks/  Prototip defterleri
docs/       Kurulum, kullanım, mimari, araştırma tasarımı, TÜBİTAK rapor iskeleti
```

Katman kuralları ve tasarım kararları: `docs/mimari.md`.

## TÜBİTAK 2204-A durumu

Uygunluk denetimi ve revizyon: `docs/tubitak_uygunluk_raporu.md`. Özet: başvuru **4 Ocak 2027 17.30**'da kapanır; proje
**tamamlanmış** olmalıdır. Araştırma sorusu, izin gerektirmeyen *simülasyon–gerçek deney doğrulaması* eksenine çekildi
(`docs/arastirma_tasarimi.md`, `docs/deney_protokolleri.md`). *Deney doğrulama* sayfası öğrencilerin ölçümlerini
simülasyonla karşılaştırır. `data/examples/` altındaki veriler **sentetiktir**; gerçek ölçüm değildir.

## Yapay zekâ kullanım beyanı

Bu projenin kodu, içerikleri ve belgeleri Claude (Anthropic) ile üretilmiştir. Yarışmaya başvururken TÜBİTAK Üretken
Yapay Zekâ Rehberi uyarınca beyan gerekir; taslak: `docs/etik/yapay_zeka_kullanim_beyani.md`. Başvuru sahipleri kodu,
fiziği ve sonuçları doğrulamak ve ölçümleri kendileri yapmakla yükümlüdür.

## Önemli notlar

- Simülasyonlar **ders düzeyinde basitleştirilmiş modellerdir** (ör. iç direnç, ideal transformatör,
  dipol mıknatıs modeli); gerçek cihaz davranışını birebir yansıtmaz.
- Kazanım başlıkları kısaltılmıştır; resmî ifadeler için güncel MEB öğretim programına bakınız.
- Test soruları bir **madde havuzudur**; araştırmada kullanmadan önce uzman görüşü, pilot ve güvenirlik
  analizi gerekir (`docs/arastirma_tasarimi.md`).
- `docs/tubitak_raporu/bulgular.md` bilinçli olarak boştur: sonuçlar gerçek veriyle yazılmalıdır.

## Lisans
MIT — bkz. `LICENSE`.
