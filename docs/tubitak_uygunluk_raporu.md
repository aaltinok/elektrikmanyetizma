# TÜBİTAK 2204-A (2027 çağrısı) uygunluk raporu

Kaynaklar: tubitak.gov.tr 2204-A çağrı sayfası ve 2027 Proje Rehberi, ÜYZ Rehberi (Eylül 2025). Resmî metin esastır;
başvurudan önce güncel rehberi ve çağrı metnini yeniden okuyun.

## 1. Temel koşullar
| Koşul | Kaynak bilgisi | Durum | Yapılacak |
|---|---|---|---|
| Başvuru aralığı | 23 Eylül 2026 – **4 Ocak 2027 saat 17.30** (sistem otomatik kapanır) | Süre kısıtlı | Hedef teslim: en geç 28 Aralık 2026 |
| Proje tamamlanmış olmalı | Fikir aşamasındaki/devam eden projeyle başvurulamaz | **Risk:** gerçek veri henüz yok | Deneyleri Kasım sonuna kadar bitirin |
| Proje sahibi öğrenciler | ≤ 3 öğrenci; danışman tek ve isteğe bağlı; ARBİS kaydı | Öğrencilere bağlı | Öğrenci ekibini belirleyin, ARBİS'e kaydedin |
| Fikrin öğrencilere ait olması | En önemli ölçüt | **Risk:** yazılımın büyük kısmı yapay zekâ ile üretildi | Öğrenciler kodu ve fiziği anlayıp sahiplenmeli; beyan edin (bkz. §4) |
| Proje adı | ≤ 15 kelime (öneri ≤ 12); panel adı ile raporun 1. sayfası aynı | Eski ad 16 kelimeydi → **düzeltildi** | Yeni ad 7 kelime |
| Özet / rapor | Özet 150–250 kelime; rapor 2–20 sayfa, 12 punto, tek PDF | İskelet hazır | Veri gelince doldurun |
| Marka/ticari ürün | Ad ve raporda öne çıkarılmamalı | Ad temiz (marka yok) | Yazılım adlarını yalnızca yöntemde, kısaca anın |
| Daha önce/başka yarışmaya sunulan proje | Elenir | Bilinmiyor | Aynı çalışmayı başka yarışmaya başvurmayın |
| MEB izni | Öğrenci/veli/öğretmenden veri toplanırsa gerekli | **Yeni tasarım insan katılımcı içermez** → gerekmeyebilir | İl/ilçe MEM ile teyit edin (bkz. `etik/`) |

## 2. Değerlendirme ölçütlerine göre denetim
| Ölçüt | Önceki tasarım | Revize tasarım |
|---|---|---|
| Problem/araştırma sorusu açık mı | Açık ama veri gerektiriyordu | Açık: "simülasyon–deney uyumu hangi hata düzeyinde?" |
| Amaca uygun bilimsel yöntem | Yarı deneysel; izin ve süre riski | Ölçüm–simülasyon karşılaştırması, belirsizlik analizi, ön belirlenmiş kabul ölçütü |
| Veriler soruyu yanıtlıyor mu | Veri yok | 4 deney × ≥ 3 tekrar (öğrenciler ölçecek) |
| Sonuçlar verilerle tutarlı mı | — | Karşılaştırma sayfası ve tabloları üretir |
| Uygulanabilir sonuç | Evet (açık kaynak materyal) | Evet + doğrulama raporu |
| Etik | Veli onamı vb. gerekliydi | İnsan katılımcı yok; ÜYZ beyanı ve kaynak gösterimi |
| Özgünlük | **Zayıf:** benzer simülasyonlar çok yaygın | Özgün katkı: lise düzeyinde, açık ve **deneysel olarak doğrulanmış** simülasyon seti + ölçüm karşılaştırma aracı |

## 3. Özgünlük için not
Jüri, konuyu Türkçe/İngilizce anahtar kelimelerle arar. "Elektrik–manyetizma simülasyonu" tek başına özgün sayılmaz.
Çözülmüş problemlerin lise öğrencilerinin bakışıyla yeniden ele alınması özgün kabul edilebilir; ancak
**benzer çalışmaları (ör. hazır etkileşimli simülasyon siteleri) raporda anın ve farkınızı açıkça yazın**:
(a) simülasyon çıktılarının gerçek ölçümle sayısal karşılaştırması, (b) cep telefonu sensörüyle düşük maliyetli
doğrulama, (c) kabul ölçütünün önceden belirlenmesi.

## 4. Üretken yapay zekâ beyanı
TÜBİTAK ÜYZ Rehberi yapay zekâ kullanımını yasaklamaz; proje hazırlığında **önemli ölçüde** kullanılmışsa beyanı zorunlu
kılar ve gizli verilerin araçlara girilmesini yasaklar. Bu projenin kodu, içeriği ve belgeleri Claude (Anthropic) ile
üretilmiştir; başvuruda ilgili alana ve rapora beyan metni yazılmalıdır (`etik/yapay_zeka_kullanim_beyani.md`).
Sorumluluk başvuru sahiplerindedir: hesapları, fiziği ve sonuçları doğrulamadan raporlamayın.

## 5. Takvim (bugün 18 Ekim 2026)
| Tarih | İş |
|---|---|
| 18–25 Ekim | Ekip/rol, ARBİS, ana alan (Fizik) ve tematik alan (E-Öğrenme) kararı, malzeme listesi |
| 26 Ekim – 15 Kasım | 4 deneyin ölçümleri (≥ 3 tekrar), ham veri `data/raw/` |
| 16–30 Kasım | Karşılaştırma, belirsizlik analizi, yinelenen/aykırı ölçümlerin kontrolü |
| 1–14 Aralık | Rapor yazımı (12 punto, ≤ 20 sayfa), şekiller, kaynakça |
| 15–28 Aralık | Danışman/okul incelemesi, PDF, yükleme, yedek |
| 4 Ocak 17.30 | **Kesin son** |
