# Azimut Sakura — 18 Eylül 2026

## Güncel sürüm 1.2 — küçük yazıların okunaklılığı

Tarih 16 px medium yerine 22 px semibold, pil yüzdesi 17 px medium yerine 24 px semibold yapıldı. İkisinin rengi #FBE8EF olarak açıldı; tarihin ek harf aralığı kaldırıldı. Kapsül yazıya uygun büyütüldü, pil çubuğu 4 px yerine 6 px kalınlığında. Arka plan ve büyük saat değişmedi. WFF yapısal doğrulama, APK imzası, kurulum ve etkinleştirme başarılı. Gerçek cihazda 23:39 / %85 görüntüsü preview/sakura-v3-live.png üzerinden kontrol edildi; metinlerde kırpılma yok. Fiziksel ekrandaki algılanan netliği kullanıcı değerlendirecek. Önceki paket ve üretici work/sakura-v2/ içinde.

Güncel APK SHA256: 9e692482f6d9a754ed133f2d54c6c5b53be936e5f8f7195a325858a59eb83e4f

## Önceki sürüm 1.1 — modern yerleşim

Saat ve dakika aynı satırda, farklı ağırlık ve pembe tonlarıyla gösterilir. Tarih ince çerçeveli kapsül içindedir; altındaki pil çubuğu gerçek pil yüzdesine göre dolar. Sakura arka planı değiştirilmedi. WFF yapısal doğrulama ve imza kontrolü geçti; versionCode=2 Watch FE üzerine kuruldu ve etkinleştirildi. Gerçek cihaz görüntüsü: preview/sakura-v2-live.png (23:32, %90). Önceki sürüm work/sakura-v1/ altında yedeklendi. AOD için önceki görsel doğrulama sınırı sürer.

Güncel APK SHA256: 6a9de8b10cdebc36686e2c29511077005d37c0a25e1e91d3552f0a84b88c1c1c

## İlk sürüm kayıtları

Watch FE SM-R861, Android 16 / API 36, 396×396 ekran üzerinde kuruldu ve etkinleştirildi. Paket: com.sozer.azimutsakura, WFF v2. Saat 24 saat biçiminde iki satır, Türkçe cihazda yerelleştirilmiş tarih, canlı pil yüzdesi.

Arka plan yerleşik imagegen aracıyla üretildi. Ana görsel: assets/sakura/background-original.png. Saat kaynağı: src-sakura/. APK: build/azimut-sakura.apk. Üretim ve yapısal doğrulama: python3 bin/generate_sakura.py. Derleme mevcut bin/build.ps1 -Src src-sakura -Name azimut-sakura ile Windows SDK üzerinde yapıldı; APK v3 imzası doğrulandı.

Görsel istemi: Use case: stylized-concept. Asset type: production background bitmap for a circular 396x396 OLED digital smartwatch face, square image. Create refined soft pink Japanese sakura blossoms on delicate near-black branches against a PURE BLACK #000000 background. Composition: asymmetrical botanical crescent along the upper right and right edge, from 12 o'clock to 5 o'clock, with a smaller sprig near bottom left at 7-8 o'clock. Keep central rectangle x=15%-78%, y=28%-68% entirely black and empty for a large digital clock overlay, and top center mostly empty for date. All flowers must sit inside an inscribed circle and away from the corners. Beautiful luminous blush pink and dusty rose petals, subtle painterly silk texture, fine burgundy stems, sophisticated feminine minimalist Japanese illustration, a few drifting petals near the periphery. Strong contrast and restrained details that read on small watch screen. No text, no numbers, no clock hands, no dial markers, no circle outline, no bezel, no watch mockup, no gradients across the black negative space. This is the actual flat background artwork, not a product photo.

Canlı doğrulama: preview/sakura-live.png gerçek cihaz ekranıdır. Saat 23:28, tarih 18 Eyl · Cum, pil %92 düzgün göründü. Kurulum Success ve etkinleştirme Favorite Id=9 Runtime=2 döndü.

AOD tanımı çiçekleri ve pili gizler; saat ve tarihi loşlaştırır. Cihaz Dozing durumundayken alınan preview/sakura-idle.png tamamen siyahtı; bu nedenle gerçek AOD görünümü doğrulanmış değildir. Saatin AOD ayarı değiştirilmedi.

APK SHA256: e2e226240e671c8a829e32e4bfa33c08e2744ca7fae7a69d7a38c60276419276
