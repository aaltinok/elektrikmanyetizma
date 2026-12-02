# Araştırma tasarımı (revize)

## Araştırma sorusu
Lise 10. ve 11. sınıf elektrik–manyetizma konularında geliştirilen Python simülasyonlarının öngördüğü değerler,
düşük gerilimli gerçek deneylerde ölçülen değerlerle hangi hata düzeyinde uyuşur?

## Hipotezler
- **H₀:** Simülasyon ve ölçüm arasındaki ortalama mutlak bağıl hata (MAPE) belirlenen kabul ölçütünü (%5) aşar.
- **H₁:** MAPE kabul ölçütünün altındadır ve artıklar ölçüm belirsizliği içinde rastgele dağılır.

## Değişkenler
Bağımsız: deneye göre gerilim, zaman, akım. Bağımlı: akım, sığaç gerilimi, manyetik alan, pusula sapması.
Kontrollü: bileşen değerleri (ölçülür), sıcaklık, sensör konumu, kaynak gerilimi.

## Yöntem
Dört deney (`docs/deney_protokolleri.md`); her biri ≥ 3 tekrar; belirsizlik okuma hassasiyetinden. Karşılaştırma
*Deney doğrulama* sayfasında: MAPE, RMSE, R², belirsizlik içinde kalan nokta oranı, artık grafiği ve parametre
uydurması (R, τ, eğim, B_yatay) ile kurulum değerinin farkı.

## Analiz planı
Betimsel istatistik (tekrarların ortalaması ve standart sapması), uyum ölçütleri, artıklarda sistematik eğilim
(modelin eksik varsayımı) incelemesi ve olası hata kaynaklarının (aygıt iç direnci, ısınma, sensör konumu) tartışılması.

## Etik ve izin
İnsan katılımcı yoktur; anket, test veya öğrenci verisi toplanmaz. Başkalarının çalışmaları kaynakçada gösterilir.
Yapay zekâ kullanımı beyan edilir (`etik/yapay_zeka_kullanim_beyani.md`). Güvenlik kuralları protokollerde yer alır.
İnsan katılımcı eklenirse MEB Araştırma Uygulama İzni ve onam formları gerekir (`etik/`).

## Ek B — isteğe bağlı eğitim pilotu (yalnızca izin alınırsa)
Uygulamanın öğrenme etkisini ölçmek için ön test–son test deseni (uygulamadaki Ön/Son test ve Form A/B/C araçları).
Bu bölüm, **izin ve onamlar tamamlanmadan** uygulanmaz ve raporda yalnızca gerçekten yapıldıysa yer alır.
Madde havuzunun uzman görüşü, pilot ve güvenirlik (ör. KR-20) analizi gerekir.

## Sınırlılıklar
Küçük deney sayısı, ev tipi ölçü aletleri, telefon sensörünün kalibrasyonu, ders düzeyine indirgenmiş modeller.
