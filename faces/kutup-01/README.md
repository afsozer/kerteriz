# Kutup 01

Kerteriz serisi için hazırlanan klasik analog-dijital Wear OS kadranı (WFF v2).

## Tasarım ve Özellikler

- **Düzen:** Merkezde 3D iki yüzlü fasetli Dauphine akrep ve yelkovan, 15 Hz akıcı saniye ibresi (`Sweep frequency="15"`).
- **Kadran dokusu:** NumPy + Pillow ile 4x supersampling üzerinden üretilen mikro-sunray fırçalı koyu obsidian zemin, eşmerkezli dairesel tornalı (*azurage*) iç plaka, pahlı metalik dakika rayı ve fasetli saat indeksleri.
- **Jiroskop parıltısı:** Kadran üzerinde `[ACCELEROMETER_ANGLE_X]` ve `[ACCELEROMETER_ANGLE_Y]` verileriyle yumuşakça dönen çift-koni safir yansıma katmanı (`sheen.png`).
- **Canlı bi-compax alt-kadranlar:**
  - Saat 9'da hava durumu sıcaklığı ve 270 derecelik canlı sıcaklık yayı (`-10..45°C`, veri yoksa `—`).
  - Saat 3'te pil yüzdesi ve 270 derecelik canlı güç rezervi yayı (`0..%100`).
- **Saat 6 dijital pencere:** Pahlı oyuk pencere içinde 24 saat dijital saat (`[HOUR_0_23_Z]:[MINUTE_Z]`).
- **4 renk teması (`ColorConfiguration`):** Kutup (`#7EC8E3`), Kehribar (`#D8A45B`), Zümrüt (`#52B788`), Kızıl (`#E06D53`).
- **Sürekli Açık Ekran (AOD):** Saf siyah zemin, dış hatlı indeks ve iskelet Dauphine ibreler, kısık dijital saat ve tarih; jiroskop parıltısı ve canlı alt-kadranlar kapalı (tasarım önizlemesinde ölçülen OPR `%1.15`).

## Üretim ve Doğrulama

```sh
uv run --with pillow --with numpy --with lxml python3 bin/generate.py
uv run --with pillow --with numpy --with lxml python3 bin/validate.py
```

`preview/kutup-01-saatte-canli.png` ve `preview/kutup-01-saatte-aod.png` dosyaları Galaxy Watch6 Classic üzerinde çekilen gerçek ekran görüntüleridir; `preview/` altındaki diğer PNG görselleri ise tasarım render'ıdır.
