# Meridian 01 — 1.1

İlk Meridian'ın klasik, merkezde birleşen üç ibreli düzeninin küçük güncellemesi.

- Gümüş ibreler, merkez, simetri, dış dakika halkası ve çift 12 indeksi korundu.
- HAVA, PİL, LOCAL TIME ve küçük 01 yazıları kaldırıldı.
- Marka/tarih aralığı düzenlendi, tarih biraz yukarı taşındı.
- Dış dakika rakamları 11,5 → 12 px ve daha açık renk.
- Pil yüzdesi 26 → 28 px, dijital saat 40 → 42 px.
- Buz, Kum, Bakır ve sade sürekli açık ekran korundu.

Görseller örnek veriyle üretilen tasarım önizlemeleridir, cihaz ekran görüntüsü değildir. Wear OS yazı işleme farkları olabilir. Klasik düzen nedeniyle ibreler bazı saatlerde yazıların üzerinden geçer.

## Paket

`com.sozer.meridian01`, versionName1.1, versionCode2. Kurulursa ilk Meridian 01'i günceller. Azimut ve Meridian 02 ayrı paketlerdir.


Yeni program/SDK kurulmadı. Mac'teki mevcut Python/Pillow ve PC'deki Android 36.1.0 araçları kullanıldı.

## Doğrulama — 12 Eylül 2026

Uyarlanmış XSD 1.0 yapısal kontrolü ve kaynak/pivot/AOD kontrolleri geçti. Bu Google'ın resmî doğrulayıcısı değildir. aapt2 derleme/bağlama, zipalign ve apksigner v3 başarılı. Mac ve Windows kopyalarının SHA256 değerleri aynı. APK içindeki XML kaynakla birebir eşleşti; PNG boyutları ve görünür pikseller aynı. aapt2 PNG sıkıştırmasında iki ibrenin tamamen saydam piksellerinin RGB değerleri değişmiştir; alfa ve görünür pikseller aynıdır. ZIP bütünlüğü doğrulandı, DEX yok.

APK: 296092 bayt. SHA256: `a19b8faf4972ffca3e1644239306dd4ddae23cb6d6a6b66642b076ac1ffb9d5f`.

**1.1 henüz saate kurulmadı veya gerçek cihazda denenmedi.** Önceki 1.0'ın cihaz testi bu sürümün testi sayılmaz.

## Yeniden üretim

Mac: `python3 bin/generate.py`, ardından `python3 bin/validate.py`.
PC: `powershell -NoProfile -ExecutionPolicy Bypass -File bin\build.ps1`.

Kaynak arşivinde font lisansları, WFF şemaları, kod ve önizlemeler bulunur. SDK ve imzalama anahtarı dahil değildir.
