# tendies-wallpaper-skill

A Python engine and a Claude Code skill for building animated iOS lock-screen wallpapers (`.tendies`, imported with Nugget / AirCard): ParameterizedCA with gyro parallax, the depth effect (iOS 27 "Clownfish" fix built in), Lock / Home / Sleep (AOD) states, and a layout that works on the iPhone Duo foldable in all three postures. It ships with a technique handbook (the skill) for Claude Code.

## Features

- **ParameterizedCA**: a single CA bundle. `wallpaperParallaxGroups` drives the gyro parallax and `wallpaperPropertyGroups` defines the Lock / Home / Sleep states.
- **iOS 27 depth + gyro fix built in**: the bundle is named `<id>.Clownfish_Gyro.ca`, the rendering configuration is written, and the identity is derived from a hash of the content. Import the result with **AirCard Depth Test**.
- **Foldable layout**: the 890×890 pt square root is aspect-filled and centred by PosterBoard, so it works folded (portrait), unfolded portrait and unfolded landscape. Clock positions were measured from on-device screenshots.
- **iPhone Duo per-screen format**: the way Apple's own iOS 27 Duo wallpapers are written. The cover screen, the inner screen in portrait and the inner screen in landscape can each be framed separately, and values can differ between portrait and landscape.
- **No standby battery drain**: looping animations keep the phone redrawing while idle (measured: backboardd at about 30% CPU, and the phone gets warm), so they are forbidden by default. All motion lives in the unlock and AOD transitions; at standby the wallpaper costs the same as a static one (about 4%).
- **Scene-graph API**: `Layer`, `group`, `image_layer`, `.animate()`, `.state()`, `.parallax`, particle emitters.
- **Previews and checks**: a states × postures overview, an animation GIF, mid-transition frame strips, and per-state luminance measurements.
- **Technique handbook**: about 50 techniques distilled from roughly 50 reference wallpapers and three device-verified example wallpapers. Each one carries a verification status (✅ verified on device / 🔶 used by a reference wallpaper / ⚠️ unverified).

## Contents

```
.claude/skills/tendies-wallpaper/   Claude Code skill
  SKILL.md                          hard rules, workflow, pre-delivery checklist, technique index
  references/techniques.md          technique library (with kit code and sources)
  references/caml-syntax.md         .tendies package layout and CAML syntax cheat sheet
  references/reference-catalog.md   summary of the reference-wallpaper analysis (the reference files are not in this repo)
  scripts/ref_*.py                  read-only analysis and static rendering tools for reference .tendies
  scripts/measure_backboardd.py     measure the phone's backboardd CPU (battery drain) from a computer
tendies_kit.py                      engine: scene graph -> CAML -> packaging, plus the preview renderer and transition / luminance checks
tendies_art.py                      shared procedural art and asset handling (glow, light beams, fades, sprite cutting)
ongeki.py                           reads card art, story sprites (with expression faces) and chapter backgrounds from an ONGEKI export
template/                           PosterKit metadata template used for packaging
build_tendies.py                    example 1: Manosaba (Hiro / Ema cut-ins, courtroom; Duo per-screen format, zero looping animations)
build_arisu.py                      example 2: ONGEKI Suzushima Arisu "little theatre" (curtain reveal, props on strings, AOD siesta; Duo per-screen format, zero looping animations)
build_chinatsu.py                   example 3: ONGEKI Hinata Chinatsu "school courtyard" (greeting turns into a leap, background pulls focus, night AOD; Duo per-screen format, zero looping animations)
duo_screens_probe.py                probe wallpaper for the Duo per-screen format (coordinate grid, per-screen markers, depth colour bands)
perf_probe.py                       battery-drain test package (built on Chinatsu, with variants of different ways to stop animations)
test_region.py                      regional-settings checks (see "Region and time" below)
test_ref_scan.py                    checks for scripts/ref_scan.py
scripts/ref_scan.py                 surveys a reference .tendies (format, device filter, layers, states, memory) without extracting it
```

Everything generated at build time goes into `out/` (`<name>.tendies`, `out/preview/<name>/`, `out/build/<name>/`) and is not committed. Local tools (Real-ESRGAN and so on) go in `tools/`, also not committed.

## Usage

Requirements: Python 3.10 or newer, then `pip install -r requirements.txt`.

The previews use two Windows fonts (`bahnschrift.ttf`, `msjh.ttc`). On other systems, change `CLOCK_FONT` / `LABEL_FONT` at the top of `tendies_kit.py`.

1. Write a `build_<name>.py` following the skeleton in `SKILL.md`, or start from one of the three examples.
2. Run `python build_<name>.py`. It produces `out/<name>.tendies` and the preview folder `out/preview/<name>/` (add `--no-preview` to skip previews).
3. Open the preview folder and check these files, plus the luminance ratios printed in the terminal:
   - `states_x_postures.png`
   - `transition_lock_home.png`
   - `animation_preview.gif`
4. Import with **AirCard Depth Test**. The stock AirCard drops the hidden options plist, which breaks the depth effect.

### With Claude Code

Open this repo in Claude Code and the `.claude/skills/tendies-wallpaper` skill loads automatically; you can also call it with `/tendies-wallpaper`. To use it in every project, copy that folder to `~/.claude/skills/`.

### Other devices

`VIEWS`, `CLOCK` and `PRODUCT_TYPES` were measured on an iPhone Duo. For a single-screen iPhone, keep only one view and measure the clock position from your own screenshots; see `SKILL.md`.

### Region and time

`tendies_kit.REGION` defaults to Singapore (`Asia/Singapore`, 12-hour time). The clock and date on the phone are drawn by iOS from the system settings, which a `.tendies` cannot control; `REGION` only affects the mock clock in the previews and `alternateDateEnabled`. Run `python test_region.py` to check.

## Example assets

The examples read game assets that **you obtained legitimately**:
- `build_tendies.py`: the game's unpacked asset folder, given by the environment variable `MANOSABA_ASSETS`.
- `build_arisu.py`, `build_chinatsu.py`: put the card art (or the Real-ESRGAN-upscaled versions) under `sources/<character>/`; the unpack path for `ongeki.py` is given by the environment variable `ONGEKI_EXPORT`.

This repo **does not include** any game images, built `.tendies`, or other creators' wallpapers. The copyright in each game and character belongs to its rights holders; the technique handbook only records what was learned from the reference wallpapers and contains none of their content.

## License

[MIT](LICENSE)
