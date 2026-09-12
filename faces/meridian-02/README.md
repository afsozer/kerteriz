# Meridian 02

Galaxy Watch6 Classic 47 mm (SM-R960, 480 × 480) için asimetrik kadran. 12 Eylül 2026'da Meridian 01'in devamı olarak oluşturuldu.

## Tasarım

Analog saat sol üstte kendi dairesinde; hava ve pil sağda, dijital saat ve tarih altta. İbrelerle canlı bilgi alanları birbirinden ayrıdır. İnce bir saniye çizgisi analog halkanın üzerinde ilerler. Gümüş ibreler ve siyah zemin, Buz / Şampanya / Platin vurgu seçenekleriyle eşleşir.

- Tek bakışta 24 saat dijital saat ve yerelleştirilmiş kısa tarih.
- Sıcaklık: saatin WFF hava kaynağından gelir. Veri yoksa veya hata varsa `—` gösterilir.
- Pil: yüzde işaretiyle gösterilir.
- Sürekli açık ekran tasarımında renkli ayrıntılar, saniye işareti ve hava/pil gizlenir; saat ve tarih soluk biçimde kalır.
- `com.sozer.meridian02` adlı ayrı pakettir; Meridian 01 ve Azimut paketlerini değiştirmez.

## Dosyalar

- `meridian-02.apk`: Android SDK ile derlenmiş, mevcut debug anahtarıyla imzalı APK; Play Store yayını değildir.
- `src/`: WFF v2 tanımı, manifest, fontlar ve PNG varlıklar.
- `bin/generate.py`: aynı geometriyle kaynakları ve önizlemeleri üretir.
- `bin/validate.py`: kaynak bağlantıları, AOD dalı, ibre merkezi ve bilgi alanlarına uzaklık kontrolü.
- `bin/build.ps1`: Windows makinedeki mevcut Java/Android araçlarını kullanır; bir şey kurmaz.
- `preview/`: örnek tarih, hava ve pil değerleriyle tasarım önizlemeleri; gerçek saat ekran görüntüsü değildir.
- `docs/geometry.json`, `docs/validation.json`: yerleşim ve kontrol sonuçları.

## Yerleşim kontrolü

Analog merkez `(202,198)`. Kaynak PNG'lerde sıfırdan büyük alfa değerine sahip ibre piksellerinin en uzak köşesi merkezden 166,09 piksel uzaklıktadır. 167 piksellik muhafazakâr sınırla tüm ibre açıları için canlı metin kutularına minimum mesafeler:

| Alan | Boşluk |
|---|---:|
| Hava | 11,00 px |
| Pil | 12,81 px |
| Dijital saat | 7,00 px |
| Tarih | 62,00 px |

Bu kontrol, tasarımın 480 × 480 koordinat uzayında ibrelerin canlı metin kutularıyla kesişmediğini gösterir. Kadranın içindeki sabit saat indeksleri ve marka yazısı bu kutulara dahil değildir; ibreler normal analog saat davranışıyla onların üzerinden geçebilir.

WFF yapısı, yerel lxml'in XSD 1.0 desteğine uyarlanmış **gevşetilmiş bir kopya** üzerinden kontrol edildi. Vendor klasöründeki resmî XSD dosyaları değiştirilmedi. Bu kontrol resmî XSD 1.1 doğrulayıcısı veya cihaz testi yerine geçmez.

## Gereksinimler ve yeniden üretim

Hedef: Wear OS 5 / Android API 34 ve üzeri. WFF v2, hedef API 36. Paket yalnızca kaynak içerir; çalıştırılabilir DEX ve uygulama izin talebi yoktur.


```sh
python3 bin/generate.py
python3 bin/validate.py
```

Mac'te mevcut Pillow ve lxml kullanılır. Windows betiği `C:\Android\Sdk\build-tools\36.1.0`, `platforms\android-36\android.jar`, mevcut Java ve `%USERPROFILE%\.android\debug.keystore` dosyasını kullanır. İmzalama anahtarı kaynak paketine dahil edilmez.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File bin\build.ps1
```

Saat bağlandıktan sonra:

```sh
adb -s SAAT_SERISI install -r meridian-02.apk
```

Kadran seçim ekranından Meridian 02 seçilir; vurgu rengi düzenleme ekranında değiştirilir. **Bu sürüm henüz gerçek saate kurulmadı; gerçek cihaz görünümü, AOD ve hava verisi ayrıca doğrulanmalıdır.** Yeni bir Android programı, sürücü veya emülatör kurulmadı.

## Lisanslar

Kadran tasarımı ve üretim kodu bu çalışma için oluşturuldu. Barlow fontları SIL Open Font License 1.1 kapsamındadır (`assets/fonts/OFL.txt`). Google/Samsung WFF şeması Apache 2.0 lisanslıdır (`vendor/WFF-LICENSE.txt`); dosyaların telif bildirimleri korunmuştur.

- [WFF belgesi](https://developer.android.com/training/wearables/wff)
- [Resmî şema](https://github.com/google/watchface/tree/main/third_party/wff/specification/documents/2)
- [Barlow fontu](https://github.com/google/fonts/tree/main/ofl/barlow)
