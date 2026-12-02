# Mimari

```
 app/  (Streamlit arayüzü)  ──►  viz/  (grafik ve animasyon)  ──►  physics/  (saf fizik)
        │                                                              ▲
        └────────────── data/content (JSON/MD içerik) ─────────────────┘
```

## Katmanlar ve kurallar
- **`physics/`** — yalnızca NumPy ile çalışan, SI birimli, Streamlit'ten bağımsız saf fonksiyonlar.
  Girdi doğrulaması `physics/utils.py` ile yapılır (`ValueError`). Her modülün başında kazanım kodu yazar.
  Birim testleri `tests/test_*.py` dosyalarındadır.
- **`viz/`** — fizik çıktısından Plotly (etkileşimli grafik, animasyon) veya Matplotlib (alan çizgileri)
  şekli üretir. `pyplot` global durumu kullanılmaz (`Figure` doğrudan oluşturulur). Renk anlamları
  `viz/style.py` içinde tek yerde tanımlıdır.
- **`app/components/`** — yeniden kullanılabilir arayüz parçaları: kaydırıcı paneli, grafik gösterimi,
  tahmin–gözlem kutusu, test bileşeni, kazanım etiketi, ortak sayfa iskeleti (`page.py`).
- **`app/pages/`** — her sayfa: `setup_page` → `header` → `standard_tabs` (ortak Tahmin/Kavram/Test
  sekmeleri) → sayfaya özgü *Keşfet* içeriği.
- **`app/utils/`** — oturum durumu ve anonim olay günlüğü, önbellekleme (`st.cache_data`), Türkçe metinler.

## Tasarım kararları
- **Animasyonlar** `while` döngüsü yerine Plotly `frames` ile kurulur; oynat/durdur ve kare kaydırıcısı
  istemci tarafında çalışır, sunucuyu yormaz.
- **Boris integratörü** (`physics/magnetism_11/lorentz.py`) Lorentz yörüngesi için seçildi: enerji/hız
  büyüklüğü uzun sürede bile korunur (testlerle doğrulanır).
- **Gezinme:** `app/main.py` bir yönlendiricidir (`st.navigation`); sayfa kaydı `app/config.py::PAGE_REGISTRY` içindedir
  (başlık, simge, URL yolu, bölüm). Her sayfa dosyası tek başına da çalışır (testler böyle çalıştırır).
- **Tarayıcı laboratuvarları:** `app/static/*.html` + `physics.js` (UMD). Python tarafı yalnızca şablonu doldurur
  (`app/components/js_labs.py`). `physics.js`, `tests/test_js_physics.py` ile Python motoruyla sayısal olarak karşılaştırılır;
  laboratuvarlar görünmezken ve boştayken hesaplama yapmaz (IntersectionObserver + kirli bayrağı).
- **Erişilebilirlik:** `viz/accessibility.py` Plotly şeklini kopyalayarak dönüştürür (renk, hareket, açıklama); orijinal şekil değişmez.
- **Animasyon denetimleri:** `viz/animations/_common.py::add_play_controls` tüm animasyonların ortak denetim satırıdır.
- **Senaryo doğrulaması:** Senaryo cevapları elle yazılmaz; `formul` alanındaki ifade fizik motoruyla
  hesaplanıp kaydedilir ve `tests/test_scenarios.py` her çalıştırmada yeniden hesaplar. Böylece fizik koduyla
  içerik arasında sessiz bir sapma oluşamaz.
- **Görsel tema:** `app/components/theme.py` açık/koyu temada çalışan yarı saydam renkler kullanır.
- **3B ve animasyon:** Plotly `Surface`/`Scatter3d` ve `frames`; hepsi istemci tarafında çalışır.
- **İçerik–kod ayrımı:** sorular ve açıklamalar JSON/MD'dedir; `tests/test_content.py` her kazanımın bir
  sayfa, modül ve soruyla eşleştiğini denetler.
- **Sayfa başlığındaki `sys.path` satırı:** Streamlit yalnızca ana betik klasörünü yola ekler; kök dizini
  eklemek için her sayfada üç satırlık başlık bulunur (alternatif: `pip install -e .`).
