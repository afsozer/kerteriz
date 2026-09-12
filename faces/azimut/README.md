# Azimut

Galaxy Watch6 Classic (SM-R960, 480×480) için regülatör düzenli özgün kadran. Meridian 01'e karşı hamle olarak 12 Eylül 2026'da hazırlandı.

- **Regülatör düzeni:** saat ibresi 12 yönündeki alt kadranda, dakika ibresi merkezde, dakika halkasında 05–60 rakamları.
- **Saniye:** ibre yerine kenar halkada ilerleyen amber ışıklı nokta (saniyede 15 adım).
- **Günün saatine göre ton:** 21–06 indigo, 06–09 ve 18–21 amber, 09–18 çelik mavisi. Kaynak `[HOUR_0_23]` koşulu, tek beyaz radyal PNG + `tintColor`.
- Etiketsiz hava sıcaklığı (solda, veri yoksa `—`) ve pil (sağda, `%82` biçiminde), 24 saat dijital saat ve tarih altta.
- Sürekli açık ekran: gri halka ve alt kadran, gri ibreler, soluk dijital saat ve tarih; saniye, ton ve canlı veriler gizli.
- WFF v2, minSdk 34 / target 36, kod ve izin yok. Font: Barlow SemiBold/Medium (OFL).

## Azimut Klasik (ikinci sürüm, 12 Eyl 2026)
Regülatör düzenine alternatif olarak üç ibresi merkezde klasik sürüm eklendi. Baton indeksler, 12'de amber çift baton; saniye ince amber ibre, ucunda halkada gezen ışıklı nokta (Azimut kimliği). Ton, etiketsiz veriler, dijital saat/tarih ve AOD aynı. Ayrı paket `com.sozer.azimutklasik`, kaynak `src-klasik/`, üretim `bin/generate_klasik.py`, derleme `bin/build.ps1 -Src src-klasik -Name azimut-klasik`, doğrulama `python3 bin/validate.py src-klasik`. APK `build/azimut-klasik.apk` (SHA256 b2b2a9da…37a8), 12 Eyl 19:38 saate kuruldu ve etkinleştirildi; canlı görüntü `preview/klasik-saatte-canli.png`. Klasik'in AOD'si cihazda yakalanamadı (screencap saf siyah döndü), gözle doğrulanmalı.

## Dosyalar
- `build/azimut-01.apk` — debug anahtarıyla imzalı paket (Play yayını değil).
- `src/res/raw/watchface.xml` — kadran tanımı. `bin/generate.py` varlıklar ve önizlemeler, `bin/validate.py` gevşetilmiş XSD + pivot kontrolü, `bin/build.ps1` Windows'ta aapt2/zipalign/apksigner.
- `preview/` — tasarım önizlemeleri, cihaz ekran görüntüsü değil.

## Yeniden üretim
```sh
python3 bin/generate.py && python3 bin/validate.py
powershell -NoProfile -ExecutionPolicy Bypass -File bin\build.ps1   # Windows + Android SDK
```
Saate: `adb -s <seri> install -r build/azimut-01.apk`, sonra
`adb shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId com.sozer.azimut`.

## Durum
12 Eyl 2026: derlendi, imza doğrulandı (SHA256 a55105fe…e722d). Aynı gün 18:49'da gerçek SM-R960'a kablosuz ADB ile kuruldu ve etkinleştirildi (Favorite Id 27). Canlı ekran görüntüsü `preview/azimut-saatte-canli.png`: akşam amber tonu, 32° hava, %83 pil, saniye noktası halkada. `preview/azimut-saatte-aod.png`: sürekli açık ekran cihazdan yakalandı; gri halka/ibreler, soluk dijital saat, saniye/ton/veriler gizli. Gece ve gündüz tonları henüz cihazda görülmedi (saat değişince kendiliğinden geçer).
