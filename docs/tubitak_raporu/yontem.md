# Yöntem

Ayrıntılar: `docs/arastirma_tasarimi.md`, `docs/deney_protokolleri.md`.

- **Desen:** Ölçüm–simülasyon karşılaştırması (insan katılımcı yok).
- **Deneyler:** Ohm yasası, RC yüklenmesi, solenoid B–I (telefon manyetometresi), telin pusula sapması; her biri ≥ 3 tekrar.
- **Belirsizlik:** okuma hassasiyetinin yarısı (dijitalde son basamak), tekrarların standart sapması.
- **Karşılaştırma:** MAPE, RMSE, R², belirsizlik içinde kalan nokta oranı, artık grafiği, parametre uydurması.
- **Kabul ölçütü:** MAPE ≤ %5 (ölçümden önce belirlendi; gerekçesi raporda yazılacak).
- **Yazılım:** Python (NumPy, Matplotlib, Plotly, Streamlit); kaynak kod MIT lisanslı, testlerle doğrulanır.
- **Yapay zekâ beyanı:** `docs/etik/yapay_zeka_kullanim_beyani.md`.
