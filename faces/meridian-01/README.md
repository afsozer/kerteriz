# Meridian 01

Özgün Galaxy Watch kadranı.

Siyah zemin, gümüş renkli iki yüzeyli ibreler, ince dakika skalası ve değiştirilebilir vurgu rengi. Saatin kadran düzenleyicisinden Buz, Kum ve Bakır renkleri seçilebilir.

- Analog saat; saniye ibresi saniyede 5 adımla ilerler.
- 24 saat biçiminde dijital saat, gün ve tarih.
- Saat pilinin yüzdesi.
- Saatin sağladığı hava durumu sıcaklığı. Veri yoksa veya hata varsa `—` gösterir; sabit bir sıcaklık göstermez.
- Sürekli açık ekran tasarımı: sade indeksler, ibreler, tarih ve dijital saat; saniye ibresi ve ek veriler gizlenir.
- 480 × 480 koordinat alanı; Galaxy Watch6 Classic 47 mm hedeflenmiştir.
- Watch Face Format 2; Wear OS 5 / API 34 ve üzeri gerekir.

## Dosyalar

- `meridian-01.apk`: kurulabilir, debug anahtarıyla imzalanmış paket. Play Store yayını değildir.
- `src/res/raw/watchface.xml`: kadranın canlı kaynak tanımı.
- `bin/generate.py`: özgün görsel varlıkları ve tasarım önizlemelerini üretir.
- `bin/build.ps1`: Windows'taki mevcut Android araçlarıyla paketi derler ve imzalar.
- `bin/validate.py`: kaynakların varlığı, ibre merkezleri, AOD tanımları ve uyarlanmış XSD üzerinden yapısal kontrol.
- `preview/`: tasarım önizlemeleri. Bunlar cihaz ekran görüntüsü değildir; hava/pil/tarih değerleri örnektir.

## Doğrulama — 11 Eylül 2026

Android aapt2 ile kaynaklar derlendi ve paket bağlandı; zipalign ile hizalandı; apksigner ile imzalandı. `apksigner verify --verbose` APK Signature Scheme v3 doğrulamasını geçti. Pakette çalıştırılabilir DEX kodu ve uygulama izin talebi yoktur. Paket içindeki WFF kaynağı yerel kaynakla birebir eşleşir.

Resmî WFF v2 XSD dosyalarının bir **kopyası**, yerel lxml'in desteklediği XSD 1.0 ile çalışacak şekilde gevşetilerek kontrol edildi. Bu kontrol resmî XSD 1.1 doğrulayıcısının veya gerçek cihaz testinin yerine geçmez.

Mevcut Windows emülatörü donanım hızlandırma eksikliği nedeniyle başlatılamadı. Yazılımsal mod da çıkış kodu 5 ile sonlandı. Hiçbir program veya sürücü kurulmadı, Windows sanallaştırma ayarları değiştirilmedi. 12 Eylül 2026 tarihinde gerçek Galaxy Watch6 Classic SM-R960 üzerinde kurulum ve etkinleştirme başarılı oldu. Cihaz API 36, tr-TR, fiziksel ekran 480 × 480 olarak ölçüldü. Alınan canlı ekran görüntüsünde kadran, analog/dijital saat, 12 Eyl Cmt tarihi, 29° hava durumu ve %100 pil görüldü. **AOD ve renk değiştirme davranışı gerçek saatte ayrıca gözle doğrulanmadı.**

## Yeniden üretim


Python 3, Pillow ve lxml ile:

```sh
python3 bin/generate.py
python3 bin/validate.py
```

Bu bilgisayarda mevcut olan `C:\Android\Sdk\build-tools\36.1.0`, `platforms\android-36\android.jar`, Java 21 ve `.android\debug.keystore` kullanılır. Keystore pakete dahil değildir.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File bin\build.ps1
```

## Saate yükleme

İlk kurulum 12 Eylül 2026 tarihinde kablosuz ADB ile yapıldı. Yeniden yüklemek için saat eşleştirilip bağlandıktan sonra, doğru cihaz seri numarasıyla:

```sh
adb -s SAAT_SERI_NUMARASI install -r meridian-01.apk
```

Ardından saatin kadran seçim ekranından **Meridian 01** seçilir. Renk seçenekleri kadranın düzenleme ekranındadır. İlk cihaz kontrolünde tarih yerelleştirmesi, sıcaklık verisi, farklı saat konumlarında okunurluk ve AOD görünümü gözle doğrulanmalıdır. Geleneksel analog kadranlarda olduğu gibi ibreler bazı konumlarda ikincil verilerin önünden geçebilir.

## Lisanslar ve kaynaklar

Kadran tasarımı ve üretim kodu bu çalışma için oluşturuldu. Barlow fontları SIL Open Font License 1.1 ile dağıtılır; `assets/fonts/OFL.txt` içindedir. Resmî WFF XSD dosyaları Apache 2.0 lisanslıdır; telif bildirimleri dosyalarda korunmuştur.

- [Google WFF biçimi](https://developer.android.com/training/wearables/wff)
- [Resmî WFF şeması](https://github.com/google/watchface/tree/main/third_party/wff/specification/documents/2)
- [Google WFF örnekleri](https://github.com/android/wear-os-samples/tree/main/WatchFaceFormat)
- [WFF hava durumu davranışı](https://developer.android.com/training/wearables/wff/weather)
- [Barlow](https://github.com/google/fonts/tree/main/ofl/barlow)
