---
name: tendies-wallpaper
description: Complete workflow and technique library for making and modifying iOS AirCard / Nugget ".tendies" live lock-screen wallpapers, covering ParameterizedCA, gyro, depth, the iOS 27 Clownfish fix, and the three postures of the iPhone Duo foldable. Use when building a new tendies wallpaper, modifying build_*.py or tendies_kit.py, analysing someone else's reference .tendies, or discussing CAML animation or PosterBoard behaviour. Use for any .tendies / CAML / PosterBoard wallpaper work.
---

# Tendies wallpaper handbook

This skill collects knowledge from three sources:
- What we verified on a real device while building Manosaba (Hiro / Ema), Suzushima Arisu, Hinata Chinatsu and two ports, plus the battery-drain numbers measured on the phone.
- About 50 reference tendies supplied by the user, all taken apart and analysed, plus thirty-three CAPlayground exports (Dec 2026): all LayeredAnimation, so no gyro or depth examples.
- The user's preferences and feedback.

When making a new wallpaper, read this whole file first, then consult `references/` as needed:

| File | When to read it |
|---|---|
| `references/techniques.md` | While designing and implementing. The technique library: motion, character liveliness, lighting, particles, state scripts, asset pipeline, performance; every item carries a verification status |
| `references/caml-syntax.md` | When you need CAML the kit does not support yet (blend modes, filters, multiple animations, per-frame), or need to read someone else's CAML |
| `references/reference-catalog.md` | When you want to see how a reference wallpaper does something, or need to analyse a new reference file. It holds the key points of each reference, how to recognise a CAPlayground export, and how to survey a new file with `scripts/ref_scan.py` |

Verification status markers (shared by all references files):
- ✅ Verified on a real iPhone with our ParameterizedCA pipeline.
- 🔶 Used by reference wallpapers in practice, but they use CAPlayground's LayeredAnimation format. Layer-level techniques can usually be carried over directly; the first time one is used in our pipeline, ask the user to confirm it on the device.
- ⚠️ Guessed or unverified.

**Supported devices**: the layout constants (`VIEWS`, `CLOCK`, `PRODUCT_TYPES`) were measured on an iPhone Duo (foldable: cover screen 466×678 pt, inner screen 626×890 pt, portrait or landscape). For a single-screen iPhone:
- Keep only one view.
- `S` can be changed to a rectangle matching the screen's aspect ratio.
- Measure the clock position from your own Lock Screen screenshot.
- Make sure the device model is in `PRODUCT_TYPES` (look it up in `DEVICE_MODELS`, or use `product_types("iPhone 18 Pro")`). If it is missing, the wallpaper does not appear in PosterBoard at all. `PRODUCT_TYPES = None` writes no `productTypes` key (what CAPlayground exports do), so every iPhone lists it; that is untested for ParameterizedCA files on a device, so it is opt-in.

The iPhone Duo also has the iOS 27 **per-screen format** (§1), in which the cover screen, the inner screen in portrait and the inner screen in landscape can each be framed separately. Use it for new work; the example is Manosaba (`build_tendies.py`).

---

## 1. Hard rules (break them and it fails, or the user explicitly doesn't want it)

**Zero motion at standby (battery drain)**
- **At standby the picture must be completely still: no looping animation (`repeatCount=inf`) and no particle emitters.** As soon as one thing on screen moves, the system redraws the whole wallpaper every frame. Measured backboardd CPU with the phone idle on the home screen:
  - Static wallpaper: about 5%.
  - One 29 pt spinning star left in: 26%.
  - The full set of looping animations: 32–38%, and the phone gets warm at standby.
- Put all the motion in the **transitions**: the unlock swipe, the state interpolation into and out of AOD, plus gyro parallax. The transitions themselves can be made rich; see techniques.md §T for how. After the Manosaba rewrite, standby measured 4.0% ✅.
- `build_caml` / `duo_caml` raise an error on looping animations by default. All three examples have been rewritten to have zero loops; `allow_loops=True` is kept only for battery tests (`perf_probe.py`), and the build prints a warning.
- All of the following were tried and none of them replaces "no loops"; details in techniques.md §H:
  - Setting the animated layer's opacity to 0: still drains the battery.
  - Letting only the Lock Screen move and swapping a still stand-in onto the Home Screen: the Lock Screen still drains, and pulling down to the Lock Screen stutters; the user rejected it.
  - Pausing with a `speed` state: saves power, but jumps around mid-transition.
  - Limiting the frame rate: saves only half.

**Format**
- Always use **ParameterizedCA**: a single CA bundle, with `wallpaperParallaxGroups` (gyro) and `wallpaperPropertyGroups` (Lock / Home / Sleep values) in the root `<style>`.
- LayeredAnimation (three .ca bundles: Background / Floating / Foreground) loses gyro on iOS 27; don't use it. Nearly all reference wallpapers use this format, so only their layer techniques can be learned from.
- **The iPhone Duo uses the per-screen format** ✅ (`duo_caml`, written the same way as iOS 27's stock Clownfish-V68):
  - The root `<style>` holds a `<wallpapers>` array with one BACKGROUND / FLOATING layer tree per screen; the cover screen is `TWO` and the inner screen is `ONE`.
  - Each state value is split into `portrait_*` / `landscape_*` sets. In the kit this is `.land()` in addition to `.state()`.
  - Depth, gyro and AOD all work. Details in techniques.md §F4.
- The **iOS 27 depth + gyro fix** is built into `tendies_kit.package()`:
  - The bundle is named `<id>.Clownfish_Gyro.ca`.
  - Two rendering configuration archives are written.
  - The identity is derived from a hash of the content.
  - productTypes are iPhone19,4, iPhone18,4, iPhone18,3 and iPhone19,2 by default (`tendies_kit.PRODUCT_TYPES`; the full identifier table is `DEVICE_MODELS`).
- Always import with **AirCard Depth Test**. The stock AirCard drops the hidden options plist, which breaks the depth effect.

**Coordinates and devices (old format: a single square)**
- The root is a square, `S×S = 890×890 pt`, with `geometryFlipped=0` and the y axis pointing up.
- PosterBoard aspect-fills the root and centres it, so each of the three postures shows a different central crop:
  - Folded, portrait: x 139–751
  - Unfolded, portrait: x 132–758
  - Unfolded, landscape: y 132–758
- **The safe area is x 139–751, y 132–758**; keep everything important inside it.
- The user's clock is a measured value, stored in `tendies_kit.CLOCK`. The bottom of the clock is at about: folded root y≈434, unfolded portrait y≈561, unfolded landscape y≈479. The clock can be stretched taller.
- On the Lock Screen the top of the character's head is at about `CHAR_TOP ≈ 556`; put her in FLOATING so depth makes her cover the clock.
- **AOD (Sleep) has no depth** and the clock is always on top, so the Sleep subject must sit entirely below the clock (top ≤ about 410–415; `clock_floor()` computes the upper and lower bounds that work in every posture).

**Coordinates and devices (Duo per-screen format)**
- One root unit equals one device pixel, the root centre is aligned with the screen centre, and the y axis points up.
- **`Wallpaper.plist` needs `requiresLandscapeScaling = false`** (`package()` adds it automatically for the Duo format) ✅. Without that line the system scales the inner screen's landscape up by another 951/669 (about 1.42) and every landscape layout shifts. Details in techniques.md §F4.
- The root side length is the stock 6000 (`DUO_R`). The root size has nothing to do with the landscape scale-up; this was ruled out by measurement.
- Visible area (`DUO_VIEWS`): cover screen 1398×2034, inner screen portrait 2007×2853, inner screen landscape 2853×2007.
- The user stretched the clock tall. Measured from the screen centre, the bottom of the clock is at about: cover screen y −24, inner portrait +369, inner landscape −57 (px, measured).
- AOD again has no depth, and the subject has to sit below each screen's own clock.

**Layers and states**
- Layer names must be globally unique (`build_caml` asserts it), because property / parallax groups find layers by name.
- **On the same layer and the same keyPath, an animation overrides the state value.** Put states (`.state`) and animations (`.animate`) on different, nested layers. The convention is an outer Stage layer that owns the states, with the animation layers (Parallax, Float, Sway and so on) nested inside it in turn.
- The kit emits only one animation per layer; for motion on several axes, nest several layers. Reference wallpapers attach several animations to one layer with `<p key="animation-1">` (see caml-syntax.md); we haven't verified that.
- State values are **linearly interpolated** by unlock progress: no springs and no easing.
- Going from the Home Screen into AOD passes through the Lock values first. Anything that exists only in Lock pops up briefly on that path (start of techniques.md §A).

**Quality**
- Image layers ≥ 3 px/pt (@3x), scaled with premultiplied Lanczos (`resize_premul`), PNG lossless.
- Purely smooth procedurally generated images (gradients, light beams) can go down to ≥ 1.5 px/pt.
- When the asset resolution isn't enough, look for a better source first (game data, official site), and only as a last resort upscale with Real-ESRGAN x4plus-anime, and tell the user which assets are below @3x.

**Design principles (from real user feedback)**
- **Original, and tied to the character's backstory.** Don't make a reskinned template. For example, "night sky + moon + bubbles" was judged "too much like a template wallpaper". The scene should grow out of the character's profile, lines, catchphrase and favourite things.
- **The three states live in the same lighting world.** The average brightness of the states shouldn't differ too much; keep the home / lock linear luminance ratio ≤ about 1.5 (`state_luminance` prints it).
- **A transition should be an event in the scene, not just a cross-fade.** No white-flash transitions; the user found them "jarring".
- **Entrances should be physical.** If a character comes out from behind a curtain, let the set hide her behind it and then the parting set reveal her; don't fade her in over the set.
- **Nothing behind the character should have a shape or colour that looks like part of her body or clothes.** The wavy colour band behind Arisu was once mistaken for a tail.
- **The character has to be big enough, and doesn't need to be shown full-length.** A full-body sprite was criticised as "the person is a bit too small, they don't have to show the whole body". The Lock Screen uses a half-body composition with the top of the head pressed up to just before the lower edge of the clock; see techniques.md §F3.
- **On the Duo, every screen uses the same composition and only the framing changes.** Don't split elements up and rearrange them per screen or orientation. In landscape, a character standing on one side with the sword on the other, and the two people pulled apart in AOD, was called "messy, untidy, not as good as the original". The new format is used only to adjust size and height per screen so that the character's relationship to that screen's clock stays the same (techniques.md §F5).
- **AOD people are half-body, enlarged and placed low** (the user's own words: "make the person bigger and put them lower, a half-body feel"). The top of the head lands just below the lower edge of the clock, and the body is cropped by the bottom edge of the screen (§F6).
- **Learn only techniques from the references, don't copy compositions.** ("You don't have to force yourself to copy their design just because I gave you a reference.")
- **The main subject is always official art: no procedurally drawn concrete objects, and no AI-generated assets.** The first version of Hinata Chinatsu was rejected outright:
  - The programmatically drawn sunflowers and tents were called "like a child's drawing".
  - After switching to ChatGPT-made assets, they were called "kind of gross" and "very AI", and finally "don't use AI-generated assets" was stated explicitly.
  - The two that succeeded (Manosaba and Arisu) both use official sprites and official backgrounds, plus abstract elements such as light and curtains made in code.
  - Code is only responsible for abstract elements such as light and shadow, blur, colour grading, particles and cloth / stage.
  - Don't tile a large number of repeated small sprites into a field either (a flower field). Look for official artwork in the game data: chapter backgrounds, story sprites, card art, scene textures; see techniques.md §G1 for how.

---

**Region and time (`tendies_kit.REGION`)**
- The clock and date text you see on the wallpaper is drawn by iOS from the phone's own settings, which a `.tendies` cannot control: time zone, 12/24-hour time, language and region (date order) and the primary calendar are all in the phone's Settings.
- The repo controls only two things: the mock clock in the previews (`preview_clock_text()`: time zone, 12/24-hour, date order), and PosterKit's `alternateDateEnabled` (an alternate-calendar line under the date, such as the lunar calendar; `package()` writes it from `REGION["alternate_date"]`). `timeNumberingSystem` stays null (follow iOS), which is the only value verified on a device, and `package()` will not write any other value.
- The default is Singapore: `Asia/Singapore`, `en_SG`, 12-hour time, day-month date order, no alternate calendar. To change region, edit `REGION`, or call `tendies_kit.REGION.update(...)` at the top of a build script. Use an IANA time zone name, not just UTC+8 (other regions are also UTC+8); on Windows you need `pip install tzdata`.
- Check with `python test_region.py`.

## 2. Workflow

1. **Research the character**: read the official profile, lines, card art and theme songs. ONGEKI character data is in the game dump at `GameData/A000/chara/*/Chara.xml` and `card/*/Card.xml` (see techniques.md §G1). List the usable motifs, for example Arisu's raccoon mascot suit, hamburger, the bear in the picture book, and "じゃーん。驚いた？".
2. **Write the three-state script**: decide what "scene" each of Lock, Home and Sleep is, and what "event" happens at the Lock→Home unlock. The example is the Arisu little theatre:
   - Lock: in front of the closed curtain, a suspicious mascot suit.
   - Unlock: the suit bursts into jelly stars, the curtain opens, and Arisu herself is behind it.
   - Sleep: after the curtain call, a siesta in front of the curtain.

   Common state patterns are in `techniques.md` §A.
3. **Find assets**: use game data or official original art first; save the upscaled result in `sources/<character>/`. Procedurally generated sets (curtain, light beams, floor and so on) are drawn in the build script, to guarantee resolution and consistency.
4. **Write the build script** `build_<name>.py`, with this skeleton:
   ```python
   from tendies_kit import *   # Layer, group, image_layer, asset, S, C, PPT, VIEWS, CLOCK, package, make_previews...
   OUT = os.path.join(HERE, "out")       # all output goes in out/ (not committed)
   OUT_NAME, BUILD, PREVIEW = "Name-Fold", os.path.join(OUT, "build", "x"), os.path.join(OUT, "preview", "x")
   rng = random.Random(<a fixed seed, such as the character's birthday>)     # fixed seed, so rebuilds are stable

   def build_background():            # below the clock
       root_bg = group("BACKGROUND"); root_bg.id = "background"; ...; return root_bg
   def build_floating():              # above the clock (depth)
       root_fl = group("FLOATING"); root_fl.id = "floating"; ...; return root_fl
   def build_root():                  # also used by ad-hoc check scripts
       return Layer("Root Layer", S, S, C, C).add(build_background(), build_floating())
   def main():
       root = build_root(); caml = build_caml(root)
       package(caml, os.path.join(OUT, f"{OUT_NAME}.tendies"), BUILD)
       make_previews(root, PREVIEW, {"lock": "...", "home": "...", "sleep": "..."})
   ```
   When adding elements, keep the existing order in which `rng` is consumed, otherwise the random layout of the whole scene is reshuffled. Arisu's `build_root` exists for this: build first, then insert the layers into the background.

   For the Duo per-screen skeleton, see `build_tendies.py` (Manosaba):
   - Write the scene once, as before, in S×S point coordinates.
   - `duo_screens(scene, frames, extras)` copies it for each screen, renames it and frames it; the returned `per()` sets the values that differ per posture.
   - Hand the result to `duo_caml(screens)` for output, and preview with `make_duo_previews()`.
5. **Preview and automatic checks**: `make_previews` writes the files below and prints each state's luminance. Open each one and look:
   - `states_x_postures.png`: states × postures, including the gyro at its extreme tilt.
   - `animation_preview.gif`
   - `transition_lock_home.png`, `transition_lock_sleep.png`: **mid-transition frames**. A preview of the end states can't show problems that appear midway.

   For the Duo format use `make_duo_previews`, which writes an overview and two transition strips with the same names, drawing the clock the way the user's tall clock looks.
6. **Verify the package** (every build):
   - Layer count, unique names, number of resources, decoded memory size (printed by the build; generally keep it within about 80 MB).
   - The number of looping animations must be 0.
   - If the user has a repair script, use it as an oracle: the structure is accepted and the CA resources are byte-for-byte identical.
   - Do a diff check for occlusion techniques; see techniques.md §E.
7. **Deliver**: give the user the `.tendies` path, the identity and the preview paths, say which parts have not been verified on a device, and ask them to test with AirCard Depth Test. If the phone is connected over USB you can push straight into AirCard's folder (techniques.md §I).

## 3. Pre-delivery checklist

- [ ] Zero looping animations at standby: the build prints 0, and all the motion is in transitions.
- [ ] In all three postures, nothing important is cropped inside the safe area; at the gyro's extreme tilt the edges don't show what's underneath.
- [ ] Lock: the character's head is near the lower edge of the clock and in FLOATING; it still works when the clock is stretched.
- [ ] Sleep: the subject is entirely below the clock (no depth); the picture is dark and simple enough for AOD.
- [ ] Duo per-screen: the three postures use the same composition, each framed separately; in AOD the top of the head is below each screen's clock.
- [ ] Home: leave room for the app icons to breathe. The subject doesn't need to be big, but there should still be a complete scene.
- [ ] Mid-transition frames: no double exposure, no glitches such as "upper body blocked, feet showing in front", no empty scene.
- [ ] The luminance ratio between states is ≤ ~1.5, and they are one lighting world.
- [ ] Assets ≥ @3x, no alpha noise left by Real-ESRGAN (use `clean_alpha`), and the cropped edges of card art are faded.
- [ ] Nothing behind the character could be mistaken for part of her body.
- [ ] In the report, honestly list the new techniques that haven't been verified on a device.

## 4. Technique quick reference (details in `references/techniques.md`)

| Category | Techniques |
|---|---|
| A State scripts | card cut-in swap ✅, curtain reveal ✅, AOD siesta ✅, background shifts by state ✅, tint by state ✅, clean-up of the Home Screen 🔶, chibi tile pattern as the Home Screen 🔶, AOD with only the logo / slogan 🔶, title slides out 🔶, characters step aside 🔶, light / dark mode states ⚠️ |
| A State scripts (CAPlayground examples) | park cut-outs off-canvas and bring them in by state 🔶, per-state full-image cross-fade 🔶, emitter switched by state 🔶 |
| A State scripts (cont.) | swap in another sprite as the Home Screen (greeting → leap) plus background focus pull ✅, day and night versions of the same scene as AOD ✅ |
| T Transition as motion | two-speed slide out (the sword is faster than the person) ✅, shards burst out / fly in and settle ✅, background pushes in and pulls back ✅, sinking from the feet ✅, two people rising in AOD ✅, (1-u)² fade out first ✅, bulge mid-way with the ends unchanged (scaling by two cancelling layers) ✅, flying in one after another (two copies with an opacity hand-off) ✅ |
| B Character liveliness | ⚡ The following are looping animations and are disabled by default: floating and breathing ✅, sway anchored at the feet ✅, blink / one-eye blink variants 🔶 (official story sprites come with closed-eye faces ✅), mouth-shape timeline 🔶, pose switching 🔶, bone-rigging parts 🔶 (cutting out a wave from the wrist ✅), upper-body anchored sway 🔶 |
| C Ambient motion (CAPlayground) | frame-sequence "video" layers from WebP frames 🔶 (heavy; see C11); a video scrubbed by the unlock swipe through a `zPosition` ramp 🔶, the only no-loop video example (C12) |
| C Ambient motion | ⚡ The following are looping animations and are disabled by default: pendulum of props on strings ✅, falling confetti ✅, drifting jelly stars ✅, rising Zzz ✅, light dust particles ✅, feather Z-shaped path 🔶, edge rectangle emitter 🔶, stacked page-flip animation 🔶, per-frame `contents` 🔶, window lights flickering 🔶 |
| D Lighting | spotlight and swinging beam ✅, light ring at the feet ✅, rim light / ambient light (alpha_glow) ✅, vignette ✅, dimming for sleep ✅, blend modes (lighten / overlay / multiply / saturation) 🔶, Gaussian-blur shadow 🔶, lightning script 🔶 |
| E Depth gyro | foreground / background layering and the parallax amount ✅, set occlusion reveal ✅, nested opacity squared fade ✅, scale-pop from the feet ✅, instant switch with the `hidden` state ✅, opacity outside 0–1 is clamped ✅, pausing animations with the `speed` state ✅ (jumps around mid-transition) |
| F Layout | a square root that fits several postures ✅ (a reference wallpaper's iPad version also uses a square canvas 🔶), clock avoidance ✅, half-body composition ✅, Duo per-screen format ✅, one composition framed per screen ✅, half-body AOD ✅, card-style layout (content hung on the four corners) ✅ |
| G Assets | cropping from game data ✅, ESRGAN upscaling ✅, trim / clean_alpha / edge and circular fades ✅, procedurally generated sets (abstract elements only) ✅, `ongeki.py` reading official assets (building faces on story sprites, layered chapter backgrounds) ✅, template matching to recover layer positions ✅, splitting flat-colour illustrations into layers in code ✅ |
| H Performance / variants | zero loops at standby (backboardd measured) ✅, memory budget, performance version (lower PPT) 🔶, version without AOD 🔶 |
| P Porting other people's wallpapers | port the iPad square version first and scale proportionally ✅, faithful coordinate mapping for the phone version ✅, keep the signature elements and their hand-offs ✅, text-crop check (`text_check`) ✅, merging light and dark themes into one file (solid-colour fade plus shared transparent layers) ✅ |
