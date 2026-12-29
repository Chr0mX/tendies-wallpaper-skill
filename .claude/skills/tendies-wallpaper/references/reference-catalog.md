# Reference wallpaper catalog

**Rule**: reference wallpapers are used only to learn techniques, never to copy compositions. This is an explicit request from the user.

All of these references were taken apart on 2026-10-28. Apart from Manosaba-Gyro, they are all CAPlayground-exported LayeredAnimation (see caml-syntax.md §1.2).

## 1. Where the references came from

The reference files are other creators' work and are **not included in this repo**. This directory records only the techniques learned from them.

| Source | Contents |
|---|---|
| ONGEKI series collection (20 `.tendies.zip` files) | Akane-the-Angel, Arisu-DDA, Arisu-Radiance, Freedom Dive, Selector, Vocal Party, Territory-Battle, Parad_ox, Horoscope Express, XeleidScope and others |
| Baidu Netdisk series (kept locally in `references/baidu/`, added to .gitignore) | 25 tendies (BanG Dream, Girls Band Cry, Bocchi the Rock!, Chou Kaguya-hime (超かぐや姫), FX-Fighter), with preview PNG / MP4 files and a version-notes txt |
| One device-verified CAPlayground gyro export (ParameterizedCA) | Its PosterKit metadata is the source of `template/` |

## 2. The ONGEKI series

The formula shared across the whole series:
- **Lock**: the game background plus a card-art character, with blink and one-eye-blink variants.
- **Home**: the whole character group moves off screen, leaving only the background and particles.
- **Sleep**: the characters are moved away in the same way.
- The background is usually enlarged with AniScale.

| Wallpaper | Canvas | Techniques worth learning |
|---|---|---|
| Akane-the-Angel V1.0 / NoLights | 1216×2160 | Star lantern swinging on a chain (anchor at the top); feathers falling slowly along a 19–44-point Z-shaped path (23–38 seconds); the Lights version adds 4 layers of slanting light beams |
| Arisu-DDA V1.1 | 1216×2160 | Star lamp on a chain; overlay light leaks in the four corners swinging by rotating about corner anchors; a point emitter off the canvas occasionally drifts in feathers or light specks (birthRate 0.05–0.2, lifetime 50); a full-screen colour-tone overlay at 30% |
| Arisu-Radiance V1.0 | 1216×2160 | **A title image with the song name written vertically plus the composer** (overlay) that slides out to the right on Unlock and down on Sleep |
| Freedom Dive V1.0 | 1216×2160 | Sky and sun rays; a lighten radial emitter in the centre; **a mouth-shape timeline** (1580 values, 120 seconds) |
| Haruna / Rio / Akari Vocal Party | 1216×2160 | The leanest template (about 11 layers); `bgL` is the breathing of a lighten light layer (0→0.45, 4 seconds) |
| Selector V1.2 / Compressed-Performance / V1.4-iPadOS | 2000×3840; iPad 5435² | Flat graphic-design style; **the character is split into a body plus Arm1 / Arm2 for pose switching**; three animations with mutually prime periods on one layer; a following shadow made with Gaussian blur plus multiply; star rain from a rectangle emitter on the top edge (additive, speed 3); decorative pulsing done with bounds; Sleep is a minimal big circle |
| Territory-Battle V1.0 | 2000×3840 | Floating cubes (two nested layers, with different x / y periods); `shake` swings around (0.5, 0.35); an overlay light layer pulses; rings |
| Parad_ox V1.1 | 1900×3840 | **A lightning script**: black, flash and Light are three layers, each with a 369-value, 15-second timeline; Home is left with only the thunderstorm background |
| Tsumugi-Supersonic-Generation | 1216×2160 | Point emitters off the canvas on both sides; a ring stage background |
| TSUBAKI V1.0 | 1216×2160 | The big title lettering uses saturation blending; a multiply colour layer; the emitter uses outline mode (a thin 35×350 shape) |
| XXLB (Majdata) | 1216×2160 | The three states have completely different compositions: Lock has the character peeking in from above, Home is the logo plus a small chibi, Sleep is a big chibi |
| Destr0yer V1.0 | 1216×2160 | Minimal black background; on Unlock the character's `bounds` shrink to 0 and the title lettering enlarges; spring opacity transitions |
| enchanted love v1.0 | 1216×2160 | Flat vector style, only 1.8 MB in total |
| Horoscope Express V1.0 | 7680² | Pixel art; **stacked-layer page-flip animation** (18 layers × 540 values, 3 seconds); window lights flickering; 82 layers, 57 MB |
| XeleidScope | iPad 810w-1080h@2x, `appearanceAware`, family Chip | **Per-frame contents**: 390 JPGs, 6.5 seconds, 292 MB. A bad example: far too heavy |

## 3. The Baidu series (BanG Dream and others, `references/baidu/`)

All by the same author, with a fixed formula for the three states:
- **Lock**: the group key visual plus the band's logo or banner.
- **Home**: swapped for a **tiled pattern of chibi avatars**, or for another set of characters.
- **Sleep (AOD)**: a solid-colour background with a logo, a handwritten slogan or line art.

Transitions between states always use spring opacity animations, or change position and size. The version notes (`不同版本的区别….txt`, identical in every package) say:
- `aod`: the version with the always-on display, for Pro models from the 14 Pro onward and the whole 17 line. If a wallpaper provides only an aod version, it means both the AOD and non-AOD cases are covered.
- `without aod`: choose this if AOD is unsupported or turned off, to avoid animation bugs. The actual difference is only in the position and size in the Sleep state.
- `with / without animation`: whether there are looping animations. The only difference is that the BG's rotating decorations are removed.
- `better performance`: reduced resolution, for example 7680→2456 px and 26→6 MB; recommended for models with less than 8 GB of memory.
- `fix`: a version in which an animation bug was fixed.

| Wallpaper | Techniques worth learning |
|---|---|
| CPK-aod (Chou Kaguya-hime) | Characters swap sides or step aside depending on the state; the logo slides out on Unlock and shrinks into a round frame on Sleep; props rotate ±90° by state; Sleep uses torii line art |
| FX-Fighter | A "window UI" theme; the signboard uses keyTimes to pause and then slide (20 seconds); a candle moves sideways (50 seconds); Sleep switches to another dark full-bleed illustration |
| fix-aod / fix-without-aod / fix-better-performance (GBC) | Lock is the group, Home is chibi, Sleep is a handwritten slogan plus a logo (red background); a comparison of the 4961 px and 720 px versions of the same wallpaper |
| gbc-v2-aod, gbc-aod-bp | Manga-panel collage |
| GBC-iPad-ver | A 3176² square canvas; **two sets of states for light and dark** (6 states) |
| ppp / rosalia / ras (each with aod / bp versions) | Home uses a tiled chibi-avatar pattern; Sleep has only a logo; rosalia has `colorHueRotate` (angle 0) |
| morfonica-final / fix, mygo-ipad-v4 (11 / 13 inch), PPP-IPAD-ver1 / 2 | iPad uses a square canvas; Home uses a tiled pattern |
| bocchi-in-the-rock-aod | Colour-block collage; Sleep uses line art plus a title (pink background) |
| with / without AOD × with / without desktop animation (MyGO) | Four variants side by side, which is exactly what is needed to see "what the AOD version changed" and "what the no-animation version removed" |

## 4. Other

- `template/`: taken from a device-verified CAPlayground gyro export (ParameterizedCA). Only the PosterKit metadata was kept, with its `wallpaper.ca` removed. `package()` copies this template every time it packages, replacing only the CA bundle and the identity-related fields.
- `fix_caplayground_depth_gyro.py`: the iOS 27 depth + gyro repair script circulating in the community (not included in this repo). The kit already has the same fix built in; if you have this script to hand, you can use it as an oracle and cross-check the output.

## 5. Analysing a new reference file

When the user gives a new .tendies, use the three scripts in `scripts/`. They read the zip in memory only, without extracting it or running anything from the reference file. Always run them with `python -I`, and write the output to a temporary folder:

```bash
# 1) Survey: one summary line per file, plus overall feature statistics (layer types, animation keyPaths, filters, emitters...)
python -I scripts/ref_scan.py <OUT_DIR> <file.tendies | outer.zip | folder> ...
#    also writes OUT_DIR/<label>.json (plists, image sizes, per-bundle statistics) and copies of OUT_DIR/<label>/*.caml

# 2) Technique extraction: instances of every keyPath, dense value lists for blinks / flashes, blend modes, filters, emitters, state values, transitions
python -I scripts/ref_techniques.py <OUT_DIR> > report.txt

# 3) Static render: one row per file, in the order Locked | Unlock | Sleep (no animation is run, emitters are drawn as red circles, blend modes are approximated)
python -I scripts/ref_render.py sheet.png 150 a.tendies "outer.zip::inner.tendies.zip" ...
```

Notes:
- `ref_render.py` hardcodes its font as `C:\Windows\Fonts\msjh.ttc`.
- The static render keeps the blink-variant layers visible all the time, so every character looks like she is winking with one eye. That is normal.
- To compare two variants (for example aod and without-aod), `difflib` the two CAML copies, stripping `id` and `targetId` before comparing.
