# Kullanım kılavuzu

## Öğrenci için
1. Soldaki menüden bir konu seçin (ör. *Ohm Yasası ve devreler*).
2. **🎯 Tahmin et** sekmesinde soruyu okuyup seçeneklerden birini işaretleyin ve *Tahminimi kaydet*'e basın.
3. **🔬 Keşfet** sekmesinde kaydırıcılarla simülasyonu değiştirip gözlem yapın.
4. Tahmin sekmesine dönüp açıklamayı ve gözlem ipucunu okuyun.
5. **🌍 Günlük hayat** sekmesinde gerçek yaşamdan problemleri çözün: verileri okuyun, cevabı yazıp *Kontrol et*'e basın (yaklaşık %3 hata payı kabul edilir). İki yanlış denemeden sonra çözüm açılabilir.
6. **💡 Kavramlar** sekmesinde özet ve sık görülen yanılgılara bakın; **📝 Mini test** ile kendinizi deneyin (*Farklı sorular getir* her kazanımdan sıradaki soruyu verir).

`🧪` simgeli sekmeler ek deneylerdir (girdap freni, kablosuz şarj, kütle spektrometresi vb.).

## Deney doğrulama (araştırma)
**Deney doğrulama** sayfasında deneyi seçin, kurulumun gerçek değerlerini girin, ölçüm CSV'nizi yükleyin (boş şablon
indirilebilir). MAPE, RMSE, R², artık grafiği, parametre uydurması ve karşılaştırma tablosu (CSV) üretilir.
*Örnek (sentetik) veri* düğmesi yalnızca biçimi göstermek içindir ve **gerçek ölçüm değildir**.

## Öğretmen / araştırmacı için
- Sol kenar çubuğunda *Katılımcı kodu* (takma ad veya numara) girin; gerçek ad yazdırmayın.
- *Uygulama aşaması*: **Ön test** veya **Son test** seçiliyken **Değerlendirme** sayfasında doğru cevaplar
  gösterilmez. *Serbest kullanım* aşamasında geri bildirim görünür.
- **Test formları:** Her kazanımda en az 3 soru vardır. *Form A/B/C* her kazanımdan birer soru (toplam 36) içerir; *Tüm soru havuzu* 108 soruyu verir. Ön ve son testte aynı formu kullanabilir ya da paralel form tasarlıyorsanız formların denkliğini (zorluk, ayırt edicilik) önceden pilotla sınamalısınız; formlar sorular kimlik sırasına göre otomatik atanır.
- Değerlendirme sayfasının altından oturum verisi CSV olarak indirilir. Sütunlar: `zaman, katilimci, asama,
  tur (tahmin/test/senaryo), soru_id, kazanim, secim, dogru`.
- Veriler sunucuda saklanmaz; tarayıcı oturumu kapanınca silinir. İndirilen dosyaları `data/raw/` altında
  tutabilirsiniz (`.gitignore` ile depoya girmez).

## İçerik ekleme
Tüm eğitim içeriği `data/content/` altındadır; kod değiştirmeden eklenebilir:

| Dosya | İçerik |
|---|---|
| `kazanimlar.json` | Kazanım kodu, başlık, modül ve sayfa eşlemesi |
| `quizzes_10.json`, `quizzes_11.json` | Mini test / değerlendirme soruları |
| `predictions.json` | Sayfaların *Tahmin et* soruları (`sayfa` alanı sayfa kimliğidir) |
| `scenarios.json` | Günlük hayat senaryoları: hikâye, veriler, sorular (`formul` + `cevap` + `cozum`) |
| `misconceptions.json` | Kavram yanılgıları |
| `explanations_tr.md` | Konu özetleri (`## <sayfa_id>` başlıkları) |
| `glossary.json` | Terim sözlüğü |

Değişiklikten sonra `pytest tests/test_content.py` ile bütünlük kontrolü yapın ve
`python scripts/generate_kazanim_tablosu.py` ile eşleme tablosunu yenileyin.

### Yeni senaryo eklemek
`scenarios.json` kaydında her soru için `formul` alanına, `degiskenler` değerleri (SI birimi) ve fizik motoru
kısaltmalarıyla (`cr`, `ohm`, `sp`, `pe`, `sf`, `wf`, `eh`, `ef`, `uf`, `cap`, `rc`, `wls`, `mf`, `tq`, `lz`,
`fd`, `em`, `si`, `mi`, `ac`, `rlc`, `tr`) yazılmış bir Python ifadesi girin; `cevap` bu ifadenin sonucu
olmalıdır. `tests/test_scenarios.py` ifadeyi yeniden hesaplayıp cevapla karşılaştırır (uygulama çalışırken
`eval` kullanılmaz; yalnızca testte).

## Animasyonlar ve etkileşimli laboratuvarlar
- **Denetimler:** ▶ Oynat · ⏸ Durdur · ⏮ Başa · Hız 0,25×–2× · kare kaydırıcısı (olan grafiklerde).
- **🖱️ Sürükle-bırak yük laboratuvarı** (Elektrik Kuvveti sayfası): yükü sürükle, çift tıkla = işaret değiştir,
  tekerlek = büyüklük, Shift+tık = sil, fareyi gezdirince V ve |E| görünür.
- **🖱️ Mıknatısı sürükle** (Faraday–Lenz sayfası): mıknatısı sürükle veya *Bırak*; *Kutupları ters çevir* ile Lenz'i gör.
  Yavaş düşür seçeneği EMK'yı küçültür (gerçek zamanlı düşme çok hızlıdır).
- **Erişilebilirlik (kenar çubuğu):** renk körlüğü dostu palet (Plotly), hareketi azalt (animasyon durağan), grafik
  açıklamalarını göster (ekran okuyucu için metin). Matplotlib şekilleri palet değişiminden etkilenmez.
- **Ekran görüntüsü/GIF üretimi:** `pip install playwright pillow && playwright install chromium`, sonra
  `python scripts/capture_screenshots.py` (tümü) ya da `--only 12_ rotating_loop` (seçili).

## Ek animasyonlar nerede?
| Animasyon | Sayfa → sekme |
|---|---|
| Pil uç gerilimi ve en büyük güç | Ohm Yasası → *🎬 Pil uç gerilimi* |
| Sigorta atması | Güç ve Güvenlik → *🎬 Sigorta atması* |
| Pusula salınımı, demir tozu | Manyetizma → *🎬 Ek animasyonlar* |
| Osiloskop (CRT/Lissajous), dielektrik kayması | Düzgün Alan ve Sığa → *🎬 Ek animasyonlar* |
| DC motor ve komütatör, Hall etkisi | Manyetik Kuvvet ve Tork → *🎬 Ek animasyonlar* |
| Siklotron | Lorentz → *🎬 Siklotron* |
| Bobinli ampul, girdap diski | Faraday–Lenz → *🎬 Bobinli ampul*, *🎬 Girdap diski* |
| LC salınımı | AC, RLC ve Transformatör → *🎬 LC salınımı* |

Her animasyon ilgili sayfanın *Tahmin et* sekmesindeki bir soruyla ve *Kavramlar* sekmesindeki yanılgı kartlarıyla eşleşir.
