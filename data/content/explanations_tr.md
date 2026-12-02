# Konu anlatımları (kısa özetler)

Bu dosyadaki `## <sayfa_id>` başlıkları uygulama sayfalarında 'Kavramlar' sekmesinde gösterilir.

## akim_direnc
**Akım** birim zamanda geçen yüktür: $I = q/t$. İki nokta arasındaki **potansiyel fark** yük başına yapılan işi verir: $V = W/q$.

Metal telin direnci $R = \rho\,\ell/A$ ile bulunur: uzunlukla doğru, kesit alanıyla ters orantılıdır. Çap iki katına çıkarsa alan dört katına çıktığı için direnç dörtte birine iner.

Elektronlar telde çok yavaş sürüklenir (mm/s mertebesi); lamba, alanın tel boyunca hızla kurulması sayesinde hemen yanar.

## ohm_devreler
**Ohm Yasası:** $V = I\,R$. Omik bir iletkende V–I grafiği orijinden geçen bir doğrudur; eğimin tersi direnci verir.

**Seri:** $R_{eş} = R_1 + R_2 + \dots$, akım ortak, gerilimler toplanır. **Paralel:** $1/R_{eş} = 1/R_1 + 1/R_2 + \dots$, gerilim ortak, akımlar toplanır.

Gerçek üretecin iç direnci vardır: $I = \varepsilon/(R + r)$ ve uç gerilimi $V = \varepsilon - I\,r$.

## guc_guvenlik
**Güç:** $P = V I = I^2 R = V^2/R$. **Enerji:** $E = P\,t$; faturada birim kWh'dir.

Paralel bağlı cihazların akımları toplanır; toplam akım sigorta değerini aşarsa sigorta atar. İnsan vücudundan geçen akım $I = V/R_{vücut}$ ile bulunur; birkaç mA bile kas kasılması, yaklaşık 30 mA üzeri ciddi tehlike oluşturabilir. Topraklama kaçak akıma güvenli yol sağlar.

## manyetizma
Mıknatısın dışında alan çizgileri **N'den S'ye**, içinde S'den N'ye giden kapalı eğrilerdir. Pusula iğnesi bulunduğu noktadaki alan doğrultusunu gösterir.

Akım geçen düz telin alanı $B = \mu_0 I/(2\pi r)$'dir ve tel çevresinde dönen halkalar oluşturur (sağ el kuralı). Dünya'nın alanının yatay bileşeni pusulanın kuzeyi göstermesini sağlar; tel alanı eklenince iğne $\tan\theta = B_{tel}/B_{yatay}$ kadar sapar.

## elektrik_kuvvet
**Coulomb yasası:** $F = k\,q_1 q_2/r^2$; aynı işaretliler iter, zıt işaretliler çeker.

**Elektrik alan:** $E = F/q$; noktasal yük için $E = k|q|/r^2$. Pozitif yükten dışarı, negatif yüke doğrudur. Birden çok yükte alanlar **vektörel** toplanır.

## potansiyel
**Potansiyel enerji:** $U = k\,q_1 q_2/r$. **Potansiyel:** $V = kq/r$ skalerdir; birden çok yükte cebirsel toplanır.

Düzgün alanda $V = E\,d$. Alan çizgileri yüksek potansiyelden alçağa doğrudur ve eşpotansiyel eğrilere diktir. Bir yükü potansiyel farkı $\Delta V$ olan noktalar arasında taşımak $W = q\,\Delta V$ iş gerektirir.

## duzgun_alan_siga
Paralel levhalar arasında alan düzgündür: $E = V/d$. Alana dik giren yüklü parçacık **parabolik** yol izler: $a = qE/m$.

**Sığa:** $C = \varepsilon_0\varepsilon_r A/d$; $Q = CV$, depolanan enerji $U = \tfrac12 CV^2$. Sığa gerilime değil geometriye bağlıdır. RC devresinde $V_C = V_0(1 - e^{-t/\tau})$, $\tau = RC$.

## manyetik_alan
Düz tel: $B = \mu_0 I/(2\pi r)$. Halka merkezi: $B = \mu_0 N I/(2R)$. Uzun solenoid içi: $B = \mu_0 n I$, burada $n = N/\ell$.

Alan yönü her durumda sağ el kuralıyla bulunur. Halkanın eksenindeki alan merkezden uzaklaştıkça hızla azalır.

## manyetik_kuvvet
Tele etkiyen kuvvet: $F = B I \ell \sin\theta$. Yüke etkiyen kuvvet: $F = |q| v B \sin\theta$; yönü sağ el kuralı ($\vec F = q\,\vec v\times\vec B$).

Paralel teller arasında $F/\ell = \mu_0 I_1 I_2/(2\pi d)$: aynı yönlü akımlar çeker. Akım halkasında tork $\tau = N B I A \sin\theta$ (θ: normal ile B arasındaki açı); motorların çalışma ilkesidir.

## lorentz
Yüklü parçacığa etkiyen toplam kuvvet $\vec F = q(\vec E + \vec v\times\vec B)$.

Yalnız B alanında (v ⟂ B): çember, $r = mv/(|q|B)$, periyot $T = 2\pi m/(|q|B)$ (hızdan bağımsız). Manyetik kuvvet iş yapmaz. E ve B birlikte ve dik ise $v = E/B$ hızındaki parçacık sapmadan geçer (hız seçici).

## faraday_lenz
**Manyetik akı:** $\Phi = B A \cos\theta$. **Faraday:** $\varepsilon = -N\,\Delta\Phi/\Delta t$. EMK akının kendisine değil **değişim hızına** bağlıdır.

**Lenz:** İndüksiyon akımı, kendisini doğuran akı değişimine karşı koyar (enerji korunumu). **Öz-indüksiyon:** $\varepsilon = -L\,\Delta I/\Delta t$. **Hareketli iletken:** $\varepsilon = B\ell v$. Jeneratörde $\varepsilon = NBA\omega\sin\omega t$.

## ac_transformer
AC'de $v = V_{maks}\sin(\omega t)$, $\omega = 2\pi f$. **Etkin değer:** $V_{etkin} = V_{maks}/\sqrt2$ (Şebeke 220 V etkin ≈ 311 V tepe).

$X_L = \omega L$, $X_C = 1/(\omega C)$, $Z = \sqrt{R^2 + (X_L - X_C)^2}$. Rezonans: $f_0 = 1/(2\pi\sqrt{LC})$ (Z = R, akım maksimum).

**Transformatör:** $V_s/V_p = N_s/N_p$; ideal halde güç korunur: $V_p I_p = V_s I_s$.
