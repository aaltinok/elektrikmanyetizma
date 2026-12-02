# Deney protokolleri (simülasyon doğrulaması)

**Güvenlik:** Yalnızca pil veya ≤ 12 V'luk güvenli güç kaynağı kullanın; **şebeke gerilimi (220 V) kesinlikle yok.**
Akımı kısa süre geçirin (tel/direnç ısınır), sığacın kutuplarını doğru bağlayın, bir yetişkin gözetiminde çalışın.

**Genel kurallar:** Her ölçümü en az 3 kez tekrarlayın ve ortalama alın. Okuma belirsizliğini en küçük bölmenin yarısı
(dijital cihazlarda son basamak) olarak yazın. Ölçüm tablosunu `data/raw/` altına CSV olarak koyun. Kabul ölçütünü
(varsayılan MAPE ≤ %5) ölçüme başlamadan yazıp raporlayın; sonuçları beğenmediğiniz için değiştirmeyin.

| Deney | Malzeme | Ölçülen | CSV sütunları |
|---|---|---|---|
| 1. Ohm yasası | Pil/kaynak, bilinen direnç, 2 multimetre | V ve I (en az 6 gerilim) | `V_V, I_A, u_I_A` |
| 2. RC yüklenmesi | 9 V pil, direnç (≈100 kΩ), sığaç (≈100 µF), multimetre, kronometre | V_C(t), 4 s aralıkla | `t_s, V_V, u_V_V` |
| 3. Solenoid B–I | Emaye tel bobin (N, ℓ ölç), kaynak, ampermetre, telefon manyetometresi | B(I), I = 0 dahil | `I_A, B_mT, u_B_mT` |
| 4. Telin pusula sapması | Pusula, düz tel, kaynak, ampermetre | θ(I), sabit uzaklık | `I_A, theta_deg, u_theta_deg` |
| 5. Pusula iğnesinin sönümlü salınımı | Deney 4'ün düzeneği, telefonla video (≥ 30 kare/s) | θ(t), akım açıldıktan sonra | `t_s, theta_deg, u_theta_deg` |
| 6. RL devresinde akım yükselişi *(ileri düzey)* | Büyük endüktanslı bobin, direnç, osiloskop/veri kaydedici | I(t) (ms ölçeğinde) | `t_ms, I_mA, u_I_mA` |

## Ayrıntılar
1. **Ohm:** Direnci multimetreyle de ölçün (etiket değeri toleranslıdır). Sıcaklık artışı direnci değiştirir; ölçümleri hızlı alın.
2. **RC:** Sığaç boşken başlayın. Elektrolitik sığacın kutbunu doğru bağlayın. Multimetrenin iç direnci (≈ 10 MΩ) ölçümü etkiler; raporda tartışın.
3. **Solenoid:** Telefon sensörünü bobin ekseninde sabit konumda tutun; I = 0 satırı Dünya alanını verir (sayfa otomatik çıkarır). Sensör konumunu ve doyma sınırını belirtin.
4. **Pusula:** Teli kuzey–güney doğrultusunda pusulanın hemen üstünde tutun; telin uzaklığını ölçün; yakındaki metal/mıknatısları uzaklaştırın.

Ölçümler *Deney doğrulama* sayfasına yüklenir: MAPE, RMSE, R², artık grafiği ve parametre uydurması (R, τ, eğim, B_yatay) üretilir.
**Sentetik örnek veriler gerçek değildir ve raporda kullanılamaz.**

## Ek deneyler (5 ve 6)
5. **Pusula salınımı:** Akımı aniden açın, iğnenin açısını videodan kare kare okuyun. Önce akımsız küçük bir saptırmadan iğnenin Dünya alanındaki
   frekansını ve sönüm oranını (ardışık genliklerin oranından) ölçüp sayfaya girin. Sayfa θ(t) tahminini çizer ve denge açısını kıyaslar.
   Salınım fazına duyarlı olduğundan MAPE'nin diğer deneylerden büyük çıkması beklenir; kabul ölçütünü buna göre (ör. %10) önceden belirleyin.
6. **RL:** τ = L/R milisaniye mertebesindedir; telefonla ölçülemez. Osiloskop ya da veri kaydedici yoksa bu deneyi atlayın ve
   raporda yalnızca yapılan deneyleri anın. Bobinin direncini ve endüktansını ayrıca (LCR metre) ölçün.

**Animasyonlar deney değildir:** uygulamadaki animasyonlar (LC salınımı, DC motor, siklotron, Hall, sigorta vb.) yalnızca kavramı gösterir.
Rapora bulgu olarak yalnızca öğrencilerin kendi yaptığı ölçümler girer.
