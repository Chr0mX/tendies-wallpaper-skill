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
| Thirty-three CAPlayground exports from the user (2026-12-30), all LayeredAnimation | Kaoruko Waguri (two files), Rikka Takanashi (purple), The Fragrant Flower Blooms with Dignity, Frieren, Mahiro Oyama, Nazuna Nanakusa, Akame ga Kill, Date A Live Kurumi, Re:Zero Rem, Uma Musume Oguri Cap, Makeine Anna Yanami, then Kobeni, Misa Amane, Kokushibo, Ayanami Rei, Hu Tao, Sylphiette and "Smoking behind the supermarket"; see §6. Video files were skipped on purpose (user's rule): Hatsune Miku blue wink, Blue Archive, two Sylphiette files and the Roxy / Sylphiette pair that share a 244-frame background. The second batch (14 files) is the Mahiru to Roxy rose blur rows in the table. Two further files (Kaoruko blushing, Rikka maid fan spin) were not surveyed with `ref_scan.py` |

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

When the user gives a new .tendies, survey it with `scripts/ref_scan.py`. It reads the zip in memory only (size-capped), never extracts it and never runs anything from it. Always run it with `python -I`:

```bash
python -I scripts/ref_scan.py [--json out.json] a.tendies b.tendies ...
```

It prints, per file: format (`LayeredAnimation` or `ParameterizedCA`), identifier and screen class, whether `productTypes` exists, version folders, whether the hidden `configurableOptions` plist is present, the tool signature (CAPlayground banner, `Root_Layer.js`, stock WWDC 2022 shell, AI-generated file names), and per `.ca` bundle: layer types, state keyPaths and counts, transition animations, layer animations and how many loop, filters, blend modes, emitters, parallax and property groups, and the images grouped by name with their sizes. The "decoded images" figure is width × height × 4 over every PNG, WebP and JPEG in the file. It is an upper bound for "everything decoded at once", not a measured memory use.

Not in the repo: the earlier `ref_techniques.py` (per-keyPath instances, dense value lists) and `ref_render.py` (static render of Locked | Unlock | Sleep). If you need either, write it against the same in-memory reading approach.

Notes:
- A static render keeps blink-variant layers visible all the time, so characters look like they wink. That is normal.
- To compare two variants (for example aod and without-aod), `difflib` the two CAML files, stripping `id` and `targetId` first.

## 6. The CAPlayground exports (thirty-three files, 2026-12-30)

All thirty-three are LayeredAnimation, which is CAPlayground's normal export. The gyro export that `template/` came from is the ParameterizedCA one. None of the thirty-three has `wantsDeviceMotion`, parallax groups or a `Clownfish` bundle name, so they say nothing about gyro or depth.

**How to recognise a CAPlayground export** (all thirty-three match):
- The Background `main.caml` starts with the CAPlayground banner comment (website `caplayground.vercel.app`), and `assets/Root_Layer.js` is its stock script template.
- The carrier is Apple's WWDC 2022 wallpaper: identifier 7400, family `WWDC22`, screen class `390w-844h@3x~iphone`, three bundles (Background, Floating, Foreground), with the Foreground empty.
- `Wallpaper.plist` has **no `productTypes` key**, so every iPhone lists it.
- The descriptor sits under `versions/1/` (ours is `versions/0/`) and carries `RuntimeSnapshotMetadata-home/lock.plist`, which the system writes; the hidden `configurableOptions` plist is present.
- `.DS_Store` files, so it was zipped with Finder on a Mac.
- The root layer is 390×844 and each image layer is named after its file plus " 1".
- The root layer's name follows the editor's language: the Sylphiette file calls it `CAPlayground 根图层` / `根图层`, the others `CAPlayground Root Layer` / `Root Layer`.

| Wallpaper | Size / decoded images | What it does |
|---|---|---|
| Kaoruko Waguri | 11.9 MB / about 50 MB | One AI-generated background (`Gemini_Generated_Image`). 12 cut-outs in Floating, parked off-canvas in the base layout. Locked, Unlock and Sleep each set position, scale and rotation (141 values in Floating) so a different arrangement shows per state: eight layers in Locked, three in Unlock, one in Sleep. No transitions, no loops |
| Rikka Takanashi (purple) | 25.5 MB / about 160 MB | Six 1739×3768 images (one background, five in Floating) shown and hidden per state by opacity, with the default spring transition. A particle emitter is on in Locked only. One looping rotation |
| The Fragrant Flower Blooms with Dignity | 2.7 MB / about 21 MB | Three JPEG backgrounds and five cut-outs. States move and resize layers and fade the backgrounds, with springs. Four loops (4 to 25 s) |
| Frieren | 28 MB / up to about 1.9 GB if every frame were decoded | Rigged character: body, coat, eyes, eyebrows and head as separate layers, 61 animations (56 small ones plus the five frame sequences), all looping, three particle emitters (two in Background, one in Floating), and five "video" layers made of 100 WebP frames each (§3.4 of caml-syntax.md). Almost no state values (6, all opacity) |
| Mahiro Oyama | 1.6 MB / about 22 MB | Small: four background and two floating images, states move and resize layers, two 6-second rotations. No transitions |
| Akame ga Kill (Crimson Eyes) | 24.5 MB / about 890 MB | A looping **video background**: one layer with 91 WebP frames of 1080×1920 at 15 fps (6.08 s, linear), plus five 1918×3415 cut-outs in Floating that move by state with springs. The heaviest decoded size of the set apart from Frieren |
| Date A Live (Tokisaki Kurumi) | 19.7 MB / about 134 MB | States move, resize and rotate layers with springs in Background; Floating has one particle emitter and one 10-second rotation |
| Re:Zero (Rem, gentle smile) | 18.5 MB / about 135 MB | Same shape as the Kurumi file: springs on state changes, two emitters in Floating, two 11-second loops |
| Uma Musume (Oguri Cap, starting gate) | 2.7 MB / about 15 MB | The smallest: states only move and resize five layers (`position`, `bounds.size`), no transitions, no loops |
| Kaoruko Waguri collection | 32.7 MB / about 250 MB | 23 layers and 21 images in Background, 249 state values over position, size and opacity, 90 spring transition elements, two 1-second rotations. The same file was uploaded twice |
| Makeine (Anna Yanami) | 79.6 MB / about 300 MB | A **video scrubbed by the unlock swipe**: 281 frame layers (390×693 WebP) whose `zPosition` is set per state so that linear interpolation brings each frame to the top in turn (techniques.md C12). 843 state values, all `zPosition`, 1686 spring transition elements |
| Nazuna Nanakusa | 3.4 MB / about 39 MB | States also change `cornerRadius` and `zPosition`; 30 spring transition elements; three 6-second rotations in each of two bundles |
| Chainsaw Man (Kobeni, knife) | 1.9 MB / about 31 MB | Floating has six images and two shape layers; 42 state values (`position`, three rotations, three opacities) and six spring transition elements. Background is two plain colour layers. No loops |
| Death Note (Misa Amane) | 8.8 MB / about 26 MB | Four PNGs and three shapes in Floating; 63 state values over position, size, rotation and opacity with 30 spring transition elements, one 5-second rotation |
| Demon Slayer (Kokushibo, floating card) | 9.5 MB / about 37 MB | A big card in Background grows and shifts by state (1260 high in Locked, 1334 in Unlock, 855 in Sleep). Six smaller cards in Floating sit at the screen edges in Locked, converge and shrink in Unlock (for example 502 → 172 high) and spread out again in Sleep; one card drops to y = −1081 in Sleep. One 4-second `position.y` loop. No transitions |
| Evangelion (Ayanami Rei, six grid) | 19.1 MB / about 233 MB | Five roughly 115×115 squares sit close together on the left in Locked, then scatter and grow in Unlock and Sleep (up to 255 wide) while rotating (`transform.rotation.z` values such as 0.895 and 1.5708 are radians). Other images change position and size by state, and one is parked at y = 1060 in Locked. Two loops (5 and 5.5 s). No transitions |
| Genshin (Hu Tao) | 2.3 MB / about 52 MB | Two images only. The Background picture is scaled 3, 2.9, 2.9 and has a **40-second looping pan**; the Floating picture sits at y 1272 in Locked, 1293 in Unlock and 403 in Sleep (scale `undefined` in Locked, which I did not resolve) |
| Mushoku Tensei (Sylphiette, green cloak) | 15.3 MB / about 82 MB | Seven 1125×1593 JPEGs in Background and two 1344×2912 PNGs in Floating, all moved, resized and rotated by state (102 values). No transitions, no loops |
| Smoking behind the supermarket | 16.2 MB / about 121 MB | Background has four images and Floating eight (cut-outs named `shihou`, `shi`, `yan`, `shou`); 189 state values including opacity, with 48 spring transition elements. No loops |
| Angel Next Door (Mahiru, fireworks) | 5.3 MB / about 42 MB | Six images and one colour layer in Floating; 45 state values (opacity, position, size, one rotation), 12 spring elements, a `colorSaturate` filter on one layer, two 3-second rotation loops |
| Chainsaw Man (Makima, vermilion) | 7.5 MB / about 49 MB | Five images and a gradient layer; 78 state values (size, rotation, position), 24 springs, two loops (opacity over 8 s, `position.y` over 10 s) |
| Cyberpunk Edgerunners (David and Lucy, moon) | 17.9 MB / about 91 MB | Two images and three colour layers in Background, four images in Floating; opacity, position and size per state, 24 springs, three loops (5, 6 and 20 s) |
| Daniya 1 (portrait) | 23.8 MB / about 108 MB | Seven images across Background and Floating; 99 state values, 18 springs (Background only), one 1-second `position.y` loop |
| Evangelion (Asuka, red sea) | 0.2 MB / about 1.4 MB | The smallest of all: one image and two colour layers, 18 values (position, size), no transitions, no loops |
| Hatsune Miku (neon melody) | 23.8 MB / about 127 MB | Four images in Background, two in Floating; 84 values with rotations, 30 springs, two 10-second loops |
| Kasane Teto (drill twintails) | 2.5 MB / about 32 MB | Ten images in Background and five in Floating; 99 values, 12 springs, three rotation loops (20 and 25 s) |
| Mushoku Tensei (Eris, heart pose) | 18.5 MB / about 121 MB | Eleven images; 102 values (the same shape as the Sylphiette green-cloak file), 12 springs, no loops |
| Mushoku Tensei (Roxy, blue glass) | 7.6 MB / about 94 MB | Two images behind **80 thin white stripes** (4×292 pt, opacity 0.15, `gaussianBlur` radius 10, `normalBlendMode`), moved by state: a frosted ribbed-glass effect built from plain colour layers (techniques.md D8). 24 springs, loops of 6 and 10 s |
| Mushoku Tensei (Roxy, magic ripple) | 2.6 MB / about 19 MB | Six images; position and size per state in Floating, fades in Background, 6 springs, four rotation loops (10 and 20 s). Uploaded twice (identical bytes) |
| Mushoku Tensei (Roxy, maid cat) | 11.3 MB / about 77 MB | Nine images; 78 values, no transitions, no loops |
| Mushoku Tensei (Roxy, Migurdia) | 9.5 MB / about 62 MB | 14 images plus **two text layers** (12 pt and 99 pt) in Floating; 42 values, 6 springs, no loops. The only reference here that uses `CATextLayer` |
| Mushoku Tensei (Roxy, purple flower) | 13.9 MB / about 88 MB | Five images, 54 values (position and size only), no transitions, no loops |
| Mushoku Tensei (Roxy, rose blur) | 11.2 MB / about 145 MB | A blurred background (`gaussianBlur`) with a 20-second `position.y` loop, three images in Floating with 48 values, 12 springs, loops of 5, 10 and 15 s |



Video files are not in the table (see above). Techniques taken from the others are in `techniques.md`: A14 (park off-canvas, bring in by state), A15 (per-state full-image cross-fade), A16 (emitter switched by state), C11 (frame-sequence "video" layers) and C12 (a video scrubbed by the swipe through a `zPosition` ramp). The art in these files is other creators' work; use them to learn techniques only.
