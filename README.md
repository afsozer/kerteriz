# Kerteriz

A series of original watch faces for Wear OS, written in Google's
[Watch Face Format](https://developer.android.com/training/wearables/wff) (WFF v2).
*Kerteriz* is Turkish for taking a bearing, the navigator's fix. The three lines in the
series, **Azimut**, **Meridian**, and **Kutup** (*pole / North Star*, the fixed point the sky turns around), are named after the navigator's bearings and reference point.

<p align="center">
  <img src="faces/azimut/preview/azimut03-gun.png" width="155" alt="Azimut 03">
  <img src="faces/meridian-01/preview/meridian-01-1-buz.png" width="155" alt="Meridian 01">
  <img src="faces/meridian-02/preview/meridian-02-platin.png" width="155" alt="Meridian 02">
  <img src="faces/kutup-01/preview/kutup-01-kutup.png" width="155" alt="Kutup 01">
  <img src="faces/azimut/preview/sakura-v3-live.png" width="130" alt="Azimut Sakura">
</p>

Target: Galaxy Watch6 Classic 47 mm (SM-R960, 480 × 480). Sakura targets the Galaxy Watch FE (SM-R861, 396 × 396).
Wear OS 5+ (API 34), target API 36.

## Faces

| Face | Layout | Highlights |
|---|---|---|
| [Meridian 01](faces/meridian-01) | Classic three hands, digital time and date | Silver two-tone hands. Three user-selectable accent colours (Ice, Sand, Copper) through WFF `UserConfigurations`. Live weather and battery. |
| [Meridian 02](faces/meridian-02) | Asymmetric: analog dial top-left, data on the right | The hands never cross live data. A validator sweeps every hand angle and checks clearance against each text box. |
| [Azimut 01](faces/azimut) | Regulator: hour on a sub-dial, minute in the centre | Tint follows the time of day (night indigo, dawn/dusk amber, day steel), driven by one white radial PNG plus `tintColor`. The seconds are a glowing dot that moves around the rim. |
| [Azimut Klasik](faces/azimut) | Three centre hands | The same tint and data layer on a conventional layout. |
| [Azimut 03](faces/azimut) | 360° bearing bezel, compass-needle seconds | An LCD window with a custom 7-segment bitmap font (WFF `BitmapFonts`). A separate outline hand set for always-on mode. |
| [Azimut Sakura](faces/azimut) | Digital, for Galaxy Watch FE | Large two-weight time on an AI-generated sakura background. A battery bar fills to the live percentage. |
| [Kutup 01](faces/kutup-01) | Classic three hands, bi-compax arcs, digital window | Two-tone faceted Dauphine hands, brushed obsidian sunray dial, gyro-driven sapphire sheen, live 270° weather and battery power-reserve arcs, and four selectable accent themes. Verified live and AOD on Watch6 Classic. |

Every face ships an always-on (ambient) design that drops the colour, seconds and data.
Missing weather data shows `—` rather than a placeholder value.

## How it is built

- **No code, no permissions.** Each APK contains only resources: a WFF XML definition, PNGs and fonts. There is no DEX and no runtime permission.
- **Generated assets.** Hands, indices, bezels, tint layers and the 7-segment glyphs are drawn in Python with Pillow (`faces/*/bin/generate*.py`). The same scripts render the design previews.
- **Validation before build.** `bin/validate.py` checks the WFF XML against a copy of the official XSD. The copy is relaxed to XSD 1.0 so that lxml can read it. The script also checks resource links, hand pivots, image sizes, the ambient branch, and that the manifest declares no code or permissions. This is a structural check. It does not replace Google's validator or a test on a real watch.
- **Minimal toolchain.** `bin/build.ps1` builds the APK directly with `aapt2`, `zipalign` and `apksigner`. There is no Gradle and no Android Studio project.
- **Tested on real watches.** Most faces were installed over wireless ADB and checked on the watch. `preview/*-saatte-*.png` and `sakura-*-live.png` are screenshots taken on the device. The other previews are renders. Each face's README says what has and has not been verified on a device.

## Layout

```
vendor/wff-v2/        official WFF v2 XSD (Apache 2.0), shared by all faces
faces/<face>/
  src*/               AndroidManifest.xml + res/ (raw/watchface.xml, drawables, fonts)
  bin/                generate*.py, validate.py, build.ps1
  assets/             source fonts and artwork
  preview/            renders and on-device screenshots
```

## Build

```sh
pip install pillow lxml numpy
cd faces/azimut
python3 bin/generate_03.py         # regenerate assets and previews
python3 bin/validate.py src-03     # structural check
```

On Windows with the Android SDK (`ANDROID_HOME`, build-tools 36.1.0, platform 36):

```powershell
powershell -ExecutionPolicy Bypass -File bin\build.ps1 -Src src-03 -Name azimut-03
adb install -r build\azimut-03.apk
```

The build script signs with the local Android debug key. These are personal builds, not Play Store releases.

The per-face READMEs are the original working notes, written in Turkish.

## License

Original code and designs: [MIT](LICENSE). Barlow fonts: SIL Open Font License 1.1 (`assets/fonts/OFL.txt`).
WFF XSD schemas: Apache 2.0 (`vendor/WFF-LICENSE.txt`).
