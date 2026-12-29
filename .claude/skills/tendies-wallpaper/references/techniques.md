# Technique library

Status markers:
- ✅ Verified on a device with our ParameterizedCA pipeline.
- 🔶 In use by reference wallpapers (LayeredAnimation); layer techniques can be carried over, but we haven't verified them on a device yet.
- ⚠️ Guessed or unverified.

All code is written the `tendies_kit` way: the y axis points up, the root is 890×890 pt, and `C = 445`.
For the file names in the source column, see `reference-catalog.md`.
`build_tendies.py` is Manosaba (an example of the Duo per-screen format with zero looping animations; the coordinates are device pixels, see §F4), and `build_arisu.py` is the Arisu little theatre.

---

## A. State scripts (arranging Lock / Home / Sleep)

State values are **linearly interpolated** by unlock progress. So a "transition" is a continuous slide between two sets of values: if the user's finger stops halfway, the picture stops halfway. When designing, make sure every in-between fraction looks good, and check it with `transition_strip`.

**Going from the Home Screen into AOD passes through the Lock values first** (observed on a device ✅). Press the side button on the Home Screen and the picture goes back to Lock first, then into AOD. So anything that appears only in Lock and is hidden in Home and Sleep pops up and vanishes again on that path, which looks like a jump (this is what happened to the character in the GBC port). State values depend only on "where you are now", not on which direction you came from, so this can't be avoided completely. Two ways to handle it:
- Let it stay visible in Sleep as well.
- Use E4's nested opacity `chained(name, (1, 0, 0), 3, ...)` so that it is visible only close to Lock, which shrinks the pop-up to a flash ✅ (GBC port; the user confirmed it acceptable on a device).

### A1 Card art cut-in swap ✅ (`build_tendies.py`)
Lock is character A and Home is character B. The two pass each other as you swipe:
```python
hiro = group("Hiro Stage").state("position.x", C, C - OFF, C).state("opacity", 1.0, 0.0, 0.0)
ema  = group("Ema Stage", x=C + OFF, opacity=0.0).state("position.x", C + OFF, C, C + OFF).state("opacity", 0.0, 1.0, 0.0)
```
With sliding alone the middle of the swipe has an empty stage, so always cross-fade at the same time (OFF = 520). Don't use a white-flash silhouette; the user doesn't like it.

### A2 Set unveiling ✅ (`build_arisu.py`)
The Home protagonist is **placed in BACKGROUND, below the curtain**. Home has no clock, so no depth layer is needed.
- The left and right curtain panels each have a Track layer that owns the `position.x` state (closed ↔ open). The panel inside the Track then swings with a slight rotation.
- At Lock the protagonist **stands opaque behind the closed curtain**, so the unveiling is a clean reveal, not a fade-in.
- The protagonist's feet must stand **behind** the curtain's hem (`SHOOTER_FEET > CURTAIN_HEM`). Otherwise the curtain hides the upper body while the feet show in front, which is a glitch.
- Do an occlusion diff check (§E3) to confirm nothing shows through the gaps between the tassels.
- Small objects left in FLOATING (such as the front-row jelly stars) are layered in front of the curtain, as if spilling off the stage; they can stay for depth.

### A3 A small foreground character "transforms" and exits ✅ (Arisu's mascot suit)
The Lock protagonist is in FLOATING (in front of the clock) and disappears at Home:
- The outer Stage's state: `opacity 1→0`, plus `transform.scale.xy 1→1.22`, giving a "pop" outward.
- Inside it, another Fade group with the same `1→0`. The two opacities multiply into (1-u)², so it has mostly vanished before the curtain opens, which avoids a double exposure with the Home protagonist (§E4).
- With it, a burst of stars flying out from its centre: each star's `position.x/y` state goes from the suit's centre to a target point farther out, with `opacity` 0→0.85.

### A4 Sleep / AOD-specific pictures ✅
AOD has no depth and the clock is on top, so the subject must sit entirely below the clock (top ≤ 410).
- **Our approach**: a "sleeping" version in the same world. After the curtain call Arisu naps in front of the curtain, and Manosaba has the two standing shoulder to shoulder.
  - Add a full-screen dark `Sleep Dim` layer with its `opacity` state set to `(0, 0, 0.3–0.42)`.
  - Turn off some of the lights in the background to keep the picture low in brightness.
- **The reference wallpapers' approach** 🔶 (nearly all the Baidu BanG Dream series): Sleep is swapped for a minimal picture of "solid-colour background + band logo / handwritten slogan / line art", which is the most power-saving and the cleanest.
- How to switch: set the Sleep subject Stage's `opacity` to `(0, 0, 1)` and have `position.y` slide up from below, that is `(C-120, C-120, C)`.

### A5 Background shifts by state ✅ (`build_tendies.py`)
The background image is wider than the screen, wrapped in a `BG Pan` group with `.state("position.x", C+140, C-140, C)`. Lock and Home see different areas of the same scene, so the pan itself becomes part of the transition.

### A6 Per-state ambient tint ✅
One full-screen colour layer per character, switched by an `opacity` state, for example Hiro red and Ema purple, each at 0.24.

### A7 Cleaning up the Home Screen 🔶 (nearly all the ONGEKI references do this)
On Unlock, move the whole character group off the canvas, for example `position.y +2400`, leaving the Home Screen with only the background and particles, to make room for app icons. With our linear interpolation, this becomes "slides away with the finger".
You don't have to follow it: Arisu's Home is the opposite, with the protagonist making her entrance. The point is that Home should keep the icons readable.

### A8 Home swapped for a tiled chibi pattern 🔶 (ppp / rosalia / ras / morfonica / mygo)
Lock shows the group key visual, and Home is swapped for a pattern tiled all over with chibi avatars (like wrapping paper); icons placed on it still don't look messy.

### A9 Title / logo entrances and exits 🔶
- Arisu-Radiance: a title image with the song name written vertically plus the composer, sliding out to the right on Unlock (x 930→2300) and out downward on Sleep.
- CPK: the logo slides up and out on Unlock, and on Sleep moves to the middle of the screen and shrinks into a round frame.
- Destr0yer: on Unlock the character's `bounds.size` shrinks to 0 and the title lettering enlarges, leaving only the title on screen.

The state keyPath `bounds.size.*` is ⚠️ unverified in ParameterizedCA. In our pipeline use `transform.scale.xy` instead (✅).

### A12 Greeting → leap, plus a background focus pull ✅ (`build_chinatsu.py`)
- Lock: the story sprite stands in place waving, in FLOATING, with her head at the lower edge of the clock.
- Home: swapped for the leaping pose from another official card, enlarged and close to the camera. At the same time, add a pre-blurred copy of the background with its state set to `(0, 1, 0)`, which looks like the camera pulling focus onto her; then burst ☆ out from where she took off.
- Hand-off: the Lock sprite fades out through three nested layers, `(1-u)³`, and has mostly gone before the leap image is half faded in, to avoid the two poses forming a double exposure.
- The blurred copy should use a premultiplied blur and take `max(blurred alpha, original alpha)`, so the sharp original doesn't show at the edges.
- The blurred image needs only about 0.6 px/pt, which saves a lot of memory.

### A13 The night version of the same scene as AOD ✅ (`build_chinatsu.py`)
- Sky: the day sky fades out and is replaced by a night-sky gradient, with the game's starry-sky texture on top (`glow_alpha`).
- Buildings and trees: each gets a darkened copy, switched with `tint(0.22–0.30, sat 0.7)` plus an `opacity` state; the night copies need only about 1.5 px/pt.
- Local light sources: for example the clock tower's lamp, lit only in Sleep.
- Character: shrunk to sit below the clock, her whole figure tinted moonlight, and her expression swapped for the official ^^ smiling eyes (B_00); see "swapping expressions by state" in §B3 for how.
- Hand: held still and raised on the always-on display. The AOD refresh rate is very low, so a wave would jump frame by frame. The way to do it is to place the night version of the hand outside the waving layer as a static layer, and hide the waving layer with a state in Sleep.

### A10 Characters step aside 🔶 (CPK)
Several characters gather in the middle at Lock and, on Unlock, move apart along `position.x` to the two sides, making room in the centre. Sleep rearranges them into small pictures.

### A11 Light / dark mode states ⚠️ (GBC-iPad)
State names such as `Locked Light`, `Locked Dark`, `Unlock Light`, 6 states in all, with one base colour set each for light and dark. This is seen only in LayeredAnimation; whether ParameterizedCA supports it is unknown.

### A14 Park layers off-canvas, bring them in by state 🔶 (Kaoruko Waguri)
Every cut-out sits far outside the 390×844 canvas in the base layout. Each state then sets `position`, `transform.scale.xy` and `transform.rotation.z` for the layers it wants visible and parks the others. Locked shows a collage of eight layers at mixed scales (0.4 to 1.4) and slight tilts, with the other four parked; Unlock brings in one large and two small ones; Sleep one. In our pipeline the same thing is a `Stage` group per cut-out with `.state("position.x", ...)`, `.state("transform.scale.xy", ...)` and `.state("transform.rotation.z", ...)`. Park distance matters: with linear interpolation a layer parked 1500 pt away flies across the screen during the swipe (see A1 and the "short trip" rule in §P).

### A15 Full-image cross-fade per state 🔶 (Rikka Takanashi)
Each state shows a different full-screen illustration: the Floating images are stacked and each one's `opacity` state is 1 in the states where it shows and 0 elsewhere (positions change too). It is the cheapest state script, but each image is decoded in full (about 26 MB at 1739×3768); the file has six of them, about 160 MB in total. Ours would size each image to its display size times 3 and share one copy where two states use the same picture.

### A16 Emitter switched by state 🔶 (Rikka Takanashi)
The particle layer is on in Locked only: its `opacity` state is (1, 0, 0). The Home Screen and the always-on display are then free of moving particles, which matches the zero-loops-at-standby rule (§H1) for two of the three states.

---

## T. Transition as motion (zero loops at standby) ✅ (`build_tendies.py`, the Manosaba Duo version)

At standby the picture has to be completely still (§H), so all motion is written as state values and played by interpolation as the unlock swipe and the transitions into and out of AOD run. Each motion is a linear interpolation "from the Lock value to the Home / Sleep value"; stacking several linear motions with nested layers gives the transition some depth. Verified on a device ✅, with standby measured at 4.0%.

- **Two-speed slide out**: the character's Stage slides `OFF = 520`, and inside it her sword slides an extra `RUSH = 260`. The sword is faster than the person, which gives a sense of foreground and background depth.
  ```python
  rush = group("Hiro Blade Rush").state("position.x", C, C - RUSH, C)
  swing = Layer("Hiro Blade Swing", bw, bh, C + 6, 370).state("transform.rotation.z", 0, rad(18), rad(-10))
  ```
- **Shards burst out and fly back into place**: each shard gets a `Fly` group (with `position.x` and `position.y` states) and inside it a `Spin` (a `transform.rotation.z` state). For the person leaving, shards fly out from their original position, spinning as they go; for the person arriving it is reversed, with shards flying in from outside to their place. On entering AOD the shards fall downward.
- **Background pushes in and pulls back**: `BG Lean`'s `transform.scale.xy` is set to (1.0, 1.06, 0.95). On unlock it pushes forward, and on entering AOD it pulls back; waking (including opening the phone) reverses it and pushes forward.
- **Sinking from the feet**: the whole character group sits in a Zoom layer with `anchor=(0.5, 0)` and scale (1.0, 0.94, 0.86). On entering AOD she seems to step back into the scene (E5).
- **Two people rise in AOD**: `Duo Stage`'s `position.y` rises from 170 pt lower to its place while fading in.
- **Don't let AOD be just the characters on an all-black background**: the first version of the Nina sticker card's AOD did this, and the user said "all black feels a bit off". It became the night version of the same scene (A13): the scene is pressed down to dark but its outlines can still be seen, a few accessories are kept dimmed, and the characters are a little brighter than their surroundings. The user asked for text stickers such as names and numbers to be hidden too.
- **Fade out first, fade in later**: wrap the departing person in one more layer with the same opacity state, making it (1-u)² (E4). By the time the other person is half faded in she is almost invisible, so the double exposure is shorter.
- Light beams and light specks also turn and move slightly with the state, replacing the old looping sway.
- **Fly in one after another, each settling before the next arrives** ✅ (personal `ports/build_fx_fighter.py`): a layer's position can only slide the whole distance linearly; it cannot "fly in and then stop". The way to do it is to put two copies of each thing:
  - The flying copy: its position state is set so that at slide progress a it is just off screen and at b it is just in place (after which it keeps charging forward).
  - The settled copy: stays in its place the whole time.
  - Hand off at b: set the flying copy's opacity to `1 + K(b − u)` and the settled copy's to `1 − K(b − u)`, with K around 150. Values above 1 and below 0 are clamped (E7), so each of the two copies has only two states, "fully shown" and "fully hidden".
  - You can see each one only when sliding slowly; at normal speed each appears for only a few tens of milliseconds.
  - Two earlier approaches were both rejected by the user: each slides in from a slightly different distance together ("stacked together and sliding in"), and moving the start points farther away so they enter the screen one after another but arrive in place together ("still blocks each other").
- **A one-way swing doesn't look like a wave**: Chinatsu's hand originally waved in a loop. Turned into a state it can rotate in only one direction, and the user said "it only waves left, it doesn't wave left and right", so in the end the hand was left still. For motion that has to go back and forth, don't force it with a single rotation state.
- **Bulge mid-way, ends unchanged** ✅ (personal `ports/build_nina_card.py`): some things have the same position and size at Lock and Home and you only want them to move during the swipe. Linear interpolation can't do "go and come back", but the product of two scale layers can:
  ```python
  inner = Layer("X Settle", w, h, px * w, py * h, anchor=pivot).state("transform.scale.xy", 1.0, 1.0 / k, 1.0)
  outer = Layer("X Pop", w, h, x, y, anchor=pivot).state("transform.scale.xy", 1.0, k, 1.0).add(inner)
  ```
  - Both layers use the same anchor. At Lock and Home the product is 1; in between it is (1 + (k−1)u)(1 − (1−1/k)u), which is largest at u = 0.5.
  - The size of the bulge is (1+k)²/4k − 1: k = 2 gives about 12% and k = 2.6 about 25%.
  - Put the anchor on the bottom edge and it looks like a little upward bounce. Entering and leaving AOD both layers are 1, so nothing moves.

All the original looping animations (floating, breathing, flickering, particles) are removed and replaced by versions that don't move. The light specks became static small images scattered about, with gyro parallax added.

---

## B. Character liveliness

> ⚡ This whole section is looping animations. At standby they make the system redraw every frame, adding 26–30% backboardd CPU and making the phone hot (§H), so they are now disabled by default (a build needs `allow_loops=True`). Ask the user before using them, or rewrite them as the transition versions in §T.

### A17 Compact cluster at Lock, scatter at Unlock 🔶 (Ayanami Rei, Kokushibo)
Small panels or cards sit close together in Locked (the Ayanami file has five roughly 115×115 squares packed on one side) and the Unlock and Sleep states move, enlarge and rotate them apart. Because state values are interpolated linearly, the swipe itself plays the scatter, and nothing loops. Rotation values are radians. Kokushibo does the same with cards converging and shrinking at Unlock. Read from the state values only; I did not render either file.

### B1 Floating, swaying, breathing ✅
A fixed nesting order: `Stage (state) → Parallax (CATransformLayer, gyro) → Float (position.y) → Sway (rotation.z) → Body`.
```python
sway = Layer("X Sway", w, h, cx, cy).add(aura, body); sway.animate("transform.rotation.z", [rad(-1.2), rad(1.2)], 7.0)
float_ = group("X Float").add(sway); float_.animate("position.y", [C, C + 10], 5.2)
```
- Give each layer a period that is prime relative to the others, for example 7.0 / 5.2, so the motion doesn't visibly repeat.
- Breathing effect: `transform.scale [1, 1.008]` over about 4.8 seconds, with the anchor at her feet `anchor=(0.5, 0)`.

### B2 Swaying about the feet plus a little hop ✅ (Arisu's mascot suit)
```python
wobble = Layer("Mascot Wobble", w, h, C, FEET, anchor=(0.5, 0.0)); wobble.animate("transform.rotation.z", [rad(-3), rad(3)], 2.4)
hop = group("Mascot Hop").add(wobble)
hop.animate("position.y", [C, C, C + 7, C, C], 4.8, autoreverses=False, timing="linear", key_times=[0, .42, .5, .58, 1])
```
Use `key_times` to make "still most of the time, hopping now and then". Put the shadow on the ground outside the hop group so that it stays where it is when she jumps.

### B3 Blinking / one-eye blinking 🔶 (the whole ONGEKI reference series)
The method: prepare full-size "eyes closed" and "one eye closed" variant images of the **same size and position** as the body, stack them on the body, and normally keep their `opacity` at 0.
- **How the references write it**:
  - `blink`: 140 values, 2 seconds, autoreverse, with only the last 6 equal to 1, blinking roughly every 4 seconds for about 0.17 seconds each time.
  - `wink`: 58 values, 6 seconds, with the last 3 equal to 1.
  - Each variant layer copies the body's position animation so the motion stays in sync.
- **How we write it**: put the variants **in the same Sway group** as the body so they inherit its motion automatically with no need to copy animations, and use `key_times` in place of a long run of values:
  ```python
  blink = Layer("X Blink", w, h, w / 2, h / 2, img=k_blink, opacity=0.0)
  blink.animate("opacity", [0, 0, 1, 1, 0], 4.1, autoreverses=False, timing="linear", key_times=[0, .955, .96, .995, 1])
  sway.add(aura, body, blink)
  ```
  Give the two blink layers mutually prime periods (for example 4.1 and 11.3 seconds), and now and then she blinks twice in a row, which looks more natural.
- **Assets**: you need a closed-eye version in the same pose, for example the game's expression variants, the sprite's expression layer, or the official variant images. Card art usually doesn't have one. Don't force-draw eyelids yourself, it's too risky; if it has to be drawn, ask the user first.

**Official story sprites come with blink assets** ✅ (`build_chinatsu.blink_patch`): ONGEKI's story sprites are "body + expression face", separately. `Face_A_00` is eyes open and `Face_A_01` is the same face with eyes closed, which is exactly what the game itself uses for blinking; the alignment data is in the `PAT_EyeFace` anchor of `assetbundles/chara2d/ANM_Chara_*.prefab`. The other faces (B–F) have smiling, angry, crying and other expressions, which can also be used for state switching.

- **A trap (hit on a device)**: the expression-face sprite is transparent at the "eyes-open position", because the game draws it onto a body that has no face. If you lay the closed-eye face directly over a body that already has the open-eyed face composited, the open eyes show through the transparent parts, giving closed-eye lines drawn over open eyes.
- **The correct way**:
  1. Composite "body + open eyes" and "body + closed eyes" separately at the original resolution, with `ongeki.story_sprite(chara, "A_00"/"A_01")`.
  2. Enlarge both in the same way.
  3. Work out the pixels that differ between the two: the eyes, the eyelashes and a bit of the mouth.
  4. Dilate and feather the differing area into a mask, and cut an **opaque patch** out of the closed-eye version.
  5. Lay the patch over the open-eyed body, and use the key_times above to make it appear briefly.
- **Swapping the expression by state** (for example a smiling-eyes face on the always-on display):
  - Composite "the face of the target state" directly onto the body, and cover it at Lock with a patch of "the original face".
  - This patch fades out through 5 nested layers, that is (1-u)⁵ (§E4). The old expression has almost disappeared at the very start of the transition, so there is no in-between frame showing two half faces.
  - If you did it the other way round and let the new expression fade in linearly over the old one, at the halfway point you would get two faces overlaid.
- **The in-between blink frame (A_01) can't be used as a fixed expression**: with the eyes lightly closed and the mouth wide open, holding it looks like a blink that froze half-way, and it is even stranger with the wave. This is user feedback. For a long time with the eyes closed, use the ^^ smiling eyes (B_00).

### B4 Mouth-shape timeline 🔶 (Freedom Dive `mouth`)
Done the same way as blinking, but the timeline is very long: 1580 values over 120 seconds, scheduling the segments of talking or singing. Using `key_times` makes it much more compact.

### B5 Pose switching 🔶 (Selector `Arm1` / `Arm2`)
Prepare two full variant images with different hand gestures and alternate them in a complementary way: one's `opacity` goes 1→0 and the other's 0→1, with a 10-second period and autoreverse. Make the switch point steep (use `key_times` so the switch completes in about 0.2 seconds), or you'll see both hands half-transparent at once.

### B6 Rigging parts to bones 🔶 (Selector, Territory-Battle)
Cut the character into the body and parts such as arms, head and accessories, each rotating about its joint as the `anchorPoint`.
- Territory's `shake` uses `anchor (0.5, 0.35)`, rotating 5° with a 4-second period, which is the same as swaying around the upper body.
- When cutting, leave an overlap at each joint so no gap shows when it rotates.

**Cutting out a wave from the wrist** ✅ (`build_chinatsu.wave_rig`):
- Cut line: cut along the dark sleeve just below the cuff, and soften the seam with a Gaussian blur of about 3 px.
- Backfill: on the body side, extend the sleeve under the cuff by about 70 px with `cv2.inpaint`, so the background doesn't show when the cuff turns.
- Anchor: set the hand Layer's anchor at the midpoint of the cut line (the wrist).
- Animation: use `key_times` for "still → three waves (±7–9°) → still", with a period of about 5.5 seconds.
- Check: render the two extremes at ±9° to confirm the seam. The hand part has to go into both the day and night versions (moonlight colour).

### B7 Several animations on one layer 🔶
Selector's `object` carries three animations at once on one layer: `position.y` (3.6 seconds), `position.x` (4.52 seconds), `rotation.z` (6 seconds), with the three periods mutually prime. For the syntax see caml-syntax.md §3.3. Our kit currently gets the same effect with nested layers (✅).

---

## C. Ambient motion

> ⚡ This whole section is looping animations. At standby they make the system redraw every frame, adding 26–30% backboardd CPU and making the phone hot (§H), so they are now disabled by default (a build needs `allow_loops=True`). Ask the user before using them, or rewrite them as the transition versions in §T.

### C1 Props on strings (pendulum) ✅ (Arisu's moon, bear, hamburger and stars; the star lamps of Akane / Arisu-DDA)
The string is drawn into the prop image (`cardboard(draw, px, thread_pt)`), placed with `anchor=(0.5, 1.0)` at the top of the string, with a `rotation.z` swing of ±3–6° and a period of 2.8–4.4 seconds, and every prop needs a different `timeOffset`.
```python
p = Layer(name, w, h, x, top, img=key, anchor=(0.5, 1.0)); p.animate("transform.rotation.z", [-amp, amp], dur, offset=off)
```
The top of the string has to be hidden behind the valance. If the string isn't long enough, the valance will hide the prop.

### C2 Floating bits (move → rotate → twinkle) ✅ (`floating_bit`)
`Drift` (position, a three-point path, 5.5–9.5 seconds) → `Spin` (rotation) → the image itself (opacity). Suited to shards, jelly stars and light specks.

### C3 Falling confetti ✅ (Arisu)
Three nested layers:
- `Fall`: `position.y` from 960 to -40, linear, no autoreverse, with a random `timeOffset` so they don't all fall at the same time.
- `Sway`: `position.x` ± an amplitude.
- `Piece`: `rotation` turning one full 2π, linear.

### C4 Feathers / petals falling along a Z-shaped path 🔶 (Akane)
A single `position` keyframe animation with about 19–44 points, swinging left and right on the way down, with a period of 23–38 seconds, linear and no autoreverse; add a `rotation` sway separately. In the kit this is written `animate("position", [(x, y), ...], dur, autoreverses=False, timing="linear")`.

### C5 Rising Zzz ✅
A `Rise` group does `position.y +44` (easeOut), and the `z` itself does `opacity [0, .85, 0]` (`key_times [0, .3, 1]`). The three z's are staggered by 1.4 seconds.

### C6 Footprints appearing one by one ✅ (Arisu's paw prints)
N layers share the same `opacity` timeline (with `key_times` defining "light up – hold – vanish"), and each layer's `timeOffset = (period - i*step) % period`. Overall it looks as if something is walking past, step by step.

### C7 Light-dust particles (CAEmitterLayer) ✅ (Manosaba)
```python
dust = Layer("Dust Back", S, S, C, C, kind="CAEmitterLayer")
dust.emitter = dict(size=(1150, 1150), mode="surface", render="additive", cells=[dict(name="Mote Warm", img="mote.png",
    birthRate=7, lifetime=16, lifetimeRange=6, velocity=9, velocityRange=7, scale=0.16, scaleRange=0.1,
    alphaSpeed=-0.05, spinRange=0.4, color=(1.0, 0.86, 0.74), alpha=0.75)])
```
The emitters the kit writes are rectangular and radiate from the centre. The reference wallpapers have two more variations 🔶, which need the kit to be extended first (for the attributes see caml-syntax.md §5):
- **A point emitter placed off the canvas**, with `birthRate` 0.05–0.2, `lifetime` 50, `velocity` 40–80, `emissionLongitude` aimed into the picture, plus `spin`. The effect is that now and then a petal or feather drifts in (Arisu-DDA, Tsumugi).
- **A rectangular emitter along the top edge**, for example 2000×86. `emissionLongitude=-π/2` makes the particles go down, `velocity` 250–300, `renderMode=additive`, layer `speed=3`, plus `alphaSpeed`. The effect is star rain (Selector).

### C8 Stacked-layer page-flip animation (flipbook) 🔶 (Horoscope Express)
N frames each get a layer, stacked together. Each layer's `opacity` timeline is 1 only inside its own time window; for example 18 layers, 10 values each, 540 values in total, 3 seconds, which pauses after the first third has played. Written with `key_times` it becomes much more compact. Good for small animations with a few frames, such as flashes and jumping symbols.

### C9 Per-frame contents 🔶 (XeleidScope, not recommended)
Place CGImage keyframes on the `contents` keyPath. XeleidScope used 390 JPGs, 6.5 seconds, autoreverse, and the file reaches 292 MB, which is too heavy in both memory and storage. If you really need it, use only a few small images.

### C10 Window lights flickering 🔶 (Horoscope `building`)
Switch irregularly between 0 and 1 on an `opacity` timeline, for example 77 values over 4 seconds, to imitate city lights.

### C11 Frame-sequence "video" layers 🔶 (Frieren)
A rigged character whose hair and braids are animated by 100-frame WebP sequences on a discrete `contents` animation (caml-syntax.md §3.4b). The rig is separate layers for body, coat, head, eyes, eyebrows and each braid, with 61 animations in total, all looping (56 small ones for head sway, blink and braid lag, plus the five frame sequences) and three particle emitters (two in Background, one in Floating). It is the richest example we have of "character liveliness", and also the heaviest: 28 MB on disk, and if every frame were decoded at once about 1.9 GB (upper bound; we do not know how iOS loads the frames). Ours bans loops at standby (§H1), so this is a reference for the rig, not something to copy as is.

### C12 A video scrubbed by the unlock swipe 🔶 (Makeine) ⚠️ for us
The only example that animates without looping. CAPlayground split a 281-frame video into 281 stacked layers (all the same size and position, 390×693 WebP frames) and then wrote a `zPosition` for every frame in every state:
- Locked and Sleep: frame i gets `-i(i+1)/2` (0, -1, -3, -6, -10, -15 ... -39340), so frame 0 is on top.
- Unlock: frame i gets `280·i − i(i−1)/2` (0, 280, 559, 837, 1114, 1390 ... 39340), so the last frame is on top.

State values are interpolated linearly with the swipe, so frame i sits at `(1-u)·L_i + u·U_i`. We computed this from the file's values: the topmost frame goes 0, 14, 28, 42 ... 280 at 0%, 5%, 10%, 15% ... 100% progress, rising steadily. In other words the video plays forward as you swipe and plays backward as you let go, with nothing running at standby. That is the same constraint as our zero-loops rule (§H1), solved with a trick we had not considered.

What we do not know: whether `zPosition` as a state keyPath works in ParameterizedCA (our verified keyPaths are in caml-syntax.md §6), whether iOS sorts sibling layers by `zPosition` the same way when the parent is not a `CATransformLayer`, and how it behaves on iOS 27. It also costs memory: 281 frames of 390×693 decode to about 300 MB (reference-catalog.md §6), so a version for us would use far fewer frames. Ask the user to confirm on the device before relying on it.

---

## D. Light and shadow

### D1 Light beams / spotlights ✅
Generate a cone-of-light PNG procedurally (`beam()`), with the anchor on the light source `anchor=(0.5, 1.0)`, and give it a slow ±1.4–2.5° swing. An outer group adds an `opacity` pulse (0.45↔0.9, 7 seconds), or a state controls the brightness. Manosaba's god rays and Arisu's central spotlight and side lights are all made this way.

### D2 Pools of light at the feet and glows on the curtain ✅
- A `pool()` elliptical pool of light goes under the character's feet.
- A `soft_glow` is cast onto the set, for example Arisu's Curtain Wash: 0.9 at Lock, dropping to 0 once the curtain opens.
- The strength of these light sources has to be adjusted along with the spotlight's state so that the brightness stays consistent.

### D3 Rim light / ambient glow ✅ (`alpha_glow`)
```python
aura_img, pad = alpha_glow(im.getchannel("A"), AQUA, scale=0.2, dilate=5, blur=10, pad=36, strength=0.9)
aura = Layer("X Aura", (im.width + 2*pad) * ppt, (im.height + 2*pad) * ppt, w/2, h/2, img=asset("x_aura.png", aura_img))
aura.animate("opacity", [0.25, 0.55], 3.0)
```
- The glow is grown from the character's alpha and blurred, and placed below the body.
- A cool colour (AQUA) suits a magical feel, and a warm one (WARM) suits a rim light under stage lights.
- Compute on a small image with `scale=0.2` and scale the result up, which is fast and smooth.

### D4 Vignette, sleep dimming, state tinting ✅
- `vignette()` is laid on the very top.
- `Sleep Dim` is a full-screen colour layer plus an `opacity` state.
- For tinting see A6.

### D5 Blend modes 🔶 (not yet supported by the kit; for the syntax see caml-syntax.md §4)
How often each appears in the reference wallpapers: normal 42, multiply 19, lighten 17, overlay 17, colorDodge 3, colorBurn 3, saturation 1, color 1.

| Blend mode | Use (reference wallpapers) |
|---|---|
| `lightenBlendMode` | Light overlays, for example Vocal Party's `bgL` (opacity 0→0.45, breathing over 4 seconds) and the emitter's light specks |
| `overlayBlendMode` | Light leaking in at a slant from the corners: Arisu-DDA's LB / RB / LF / RF, `anchor (0,1)`, rotating between −10° and +5° over 8 seconds. Also used on title lettering |
| `multiplyBlendMode` | Shadows: a copy of the shape with Gaussian blur 20 and opacity 0.4–0.5 (Selector) |
| `saturationBlendMode` | Makes a big title lettering affect only the saturation of the image below it (TSUBAKI) |

For now we reach the same effect with pre-composited PNGs (✅, and cheaper too). If you really want to use a blend mode, you first have to extend `layer_xml` and ask the user to confirm on a device. Also, the preview renderer doesn't simulate blend modes.

### D6 Gaussian blur filter 🔶
Add `<filters><CAFilter filter="gaussianBlur" inputRadius="20"/></filters>` to a layer to make a soft shadow that follows the object around. If it can be baked into the PNG in advance, don't use a live filter.

### D7 Lightning script 🔶 (Parad_ox)
`black` (darkening), `flash` (all white) and `Light` (lighten lightning glow) are three layers, each with an `opacity` timeline of 369 values, 15 seconds, no autoreverse, choreographed together: darken → white flash → lightning afterimage → recover. In our implementation we line the three layers up with the same set of `key_times`, and the period should be long, with most of the time calm.

### D8 Ribbed glass from blurred stripes 🔶 (Roxy blue glass)
Eighty thin white colour layers (4×292 pt, opacity 0.15) with a `gaussianBlur` filter of radius 10 sit over the picture and are moved by state, which reads as frosted, ribbed glass. It is built only from plain layers and a filter, so it fits our rule of drawing abstract light in code. The cost of an 80-layer blur is unmeasured, so check memory and backboardd CPU first. Read from the file only; not rendered.

---

## E. Depth, gyro and occlusion

### E1 Layering and the parallax amount ✅
`layer.parallax = N` makes a layer shift within ±N pt with the gyro. By our convention we always set it on `CATransformLayer` groups (other layer types haven't been tested). The bigger the number, the closer to the viewer it feels. The values we actually use:

| Layer | N |
|---|---|
| Far curtain, sky | 6 |
| Lights | 7 |
| Hanging props | 9 |
| Floor | 10 |
| Protagonist behind the curtain | 11 |
| Front curtain, valance, characters in front of the clock | 12 |
| Manosaba's wide background | 14 |
| Burst stars | 26 |
| Foreground shards, jelly stars | 30–44 |
| Foreground confetti | 34 |

- **Front-to-back order and N must agree.** A layer that is occluded by something else should not have a larger N than the layer occluding it, or the depth will fight when tilted.
- Each view's membership (Background or Floating) is determined automatically from the top-level group's name.

### E2 BACKGROUND and FLOATING ✅
- BACKGROUND is below the clock, and FLOATING is above it (the depth effect).
- Characters that should cover the clock at Lock go in FLOATING.
- Things that appear only at Home don't need depth and can go in BACKGROUND, to occlude and be occluded by the set (A2).
- AOD has no depth, so whatever layer a Sleep item is in, it has to be below the clock.

### E3 Occlusion diff check ✅ (a must for unveiling-type techniques)
Set the occluded layer's Lock `opacity` to 0 and to 1, render once each, and compare the difference under a variety of tilts:
```python
import build_x as M
from tendies_kit import render, state_values, walk
from PIL import ImageChops
root = M.build_root(); hidden = next(l for l, _ in walk(root) if l.name == "Shooter Stage")
imgs = []
for op in (0.0, 1.0):
    hidden.states["opacity"] = (op,) + hidden.states["opacity"][1:]
    imgs += [render(root, 3.1, state_values(root, {"lock": 1.0}), 2.0, tilt=t) for t in ((0, 0), (1, -1), (-1, 1))]
for a, b in zip(imgs[:3], imgs[3:]):
    print(ImageChops.difference(a.convert("RGB"), b.convert("RGB")).convert("L").getextrema())   # max ≤ ~8 = invisible
```
Arisu's first version showed through the tassels with a maximum of 56/255. After moving the curtain's hem down 40 pt it dropped to 6/255.

### E4 Non-linear fade-out with nested opacity ✅
States interpolate only linearly. To make something vanish faster, put the same `opacity` state on two nested groups, which multiply to give (1-u)²; three give (1-u)³. This method doesn't rely on out-of-range values and is safe. In the kit it is written `chained(name, (lock, home, sleep), depth, child)`.
(The reverse, "appearing faster", can't be done. Either let the thing be occluded by the set and stay opaque (A2), or accept a linear fade-in.)

### E5 Scaling from the feet ✅
A Stage layer of S×S with `position` at the feet, `anchor=(0.5, FEET/S)`, and a `transform.scale.xy` state of 0.9→1. The character seems to take a steady step forward, without floating up.

### E6 The `hidden` state: switch right at the start of the transition ✅ (power test G)
`hidden` is a boolean, and any in-between value the state interpolates to counts as hidden as long as it isn't 0. Setting the value to (0, 10000, 10000) makes the layer vanish right at the start of the transition; going the other way back to Lock, it appears only at the very last moment of the transition.

### E7 Opacity outside 0–1 is clamped ✅ (above 1: power test G; below 0: the window hand-off in FX)
With an `opacity` state of (0, 10000, 10000), the first frame of the transition is already fully opaque, and at rest it looks the same as 1. Combined with E6, you can swap A for B in the same frame. Setting only 50 isn't enough: the first frame is only about 0.25, and on a device you see the element flash.

### E8 The `speed` state can pause looping animations ✅, but it jumps around mid-transition
With `speed` set to (1, 0, 0), looping animations on the desktop and AOD freeze, and power use is the same as having no animation (3.9%). The problem is that which frame an animation is on is computed as "seconds since boot × speed": when speed changes mid-transition, the time point jumps to a random place and the picture looks like it is jumping around.

To use it you must pair it with E6 and E7 to swap in still stand-ins. The stand-in has to stop at the pose of second 0 of the animation (`perf_probe.pose()`); if it stops at the model value, all the falling leaves line up in a row. This approach works on a device and measured 6.7%, but the user vetoed it: the Lock screen still draws power as before, and pulling back down to Lock stutters. In the end we went with no looping animations at all (§H).

---

## F. Layout

### F1 A square root fits several postures ✅
The 890×890 root is aspect-filled and centred by PosterBoard. The reference wallpapers' iPad versions also use square canvases (3176², 5435², 7680²) 🔶, the same approach.
- A wide background has to extend beyond the root; for example, make the `base` group a 2800×2800 solid colour so that nothing shows underneath when tilted.
- The second row of `make_previews` is the preview at the gyro's tilt limit, used to check the edges.

### F3 The character has to be big enough: a half-body composition ✅ (`build_chinatsu.py`)
User feedback: with a full-body sprite standing in the middle of the picture, "the person is a bit too small, it doesn't have to show the whole body".

The method:
- Enlarge the whole sprite (Chinatsu is 830 pt tall) so that the lower edge of the screen cuts above the knees.
- The feet position `FEET` falls below the screen (−249) and acts as the pivot for swaying and scaling, so the whole person seems to sway gently from the feet.
- The lower part that is never shown is simply cropped off (`CROP`), to save memory.
- Make sure the crop line never shows during transitions or gyro tilts.
- On the always-on display, `SLEEP_SCALE = (SLEEP_TOP - FEET) / GIRL_H` shrinks about the same pivot so the top of the raised hand stops just below the clock.

### F2 Keeping clear of the clock ✅
- At Lock the character's head top is at about y≈556, placed in FLOATING, and it is fine for the clock to be stretched.
- At Sleep the subject's top is ≤ 410–415.
- Don't put the face within the range of the clock's digits (the `CLOCK` table).
- The Duo per-screen format uses each screen's own clock digits (§F4).

### F4 The Duo per-screen format ✅
This is how the iOS 27 stock Duo wallpaper (Clownfish-V68) is written, and imported wallpapers work with it too (the probe file and Manosaba were both verified on a device).
- **Structure**: the root's `<style>` holds a `<wallpapers>` array, with one dictionary per screen. The cover screen (`Cover Screen`) uses `BACKGROUND TWO` / `FLOATING TWO`, and the inner screen (`Inner Display`) uses `ONE`. Each screen has its own parallax and property groups, with the values split into `portrait_*` / `landscape_*`. For the format see caml-syntax.md §6.1.
- **Coordinates**: 1 root unit equals 1 device pixel, the root's centre is aligned with the screen's centre, and the y axis points up. The visible areas are 1398×2034 for the cover screen, 2007×2853 for the inner screen in portrait and 2853×2007 in landscape (`DUO_VIEWS`).
- **The switch for landscape enlargement is in `Wallpaper.plist`** ✅ (device, 2026-11-12):
  - The wallpaper is always laid out in a portrait 669×951 pt window, and in landscape the system rotates the content by 90 degrees.
  - When `Wallpaper.plist` has no `requiresLandscapeScaling`, the system scales the portrait layout up uniformly by 951/669 (about 1.42) to cover the landscape screen, while still applying the `landscape_*` values, so the whole landscape layout ends up enlarged.
  - The stock Clownfish-V68 writes `requiresLandscapeScaling = false`. `package()` adds it automatically for the Duo format and includes it in the identity.
  - **An as-yet unexplained phenomenon**: a file without this key was 1:1 in landscape between late night on 11/8 and early morning on 11/12, after which the same file became 1.42×, whether rebooted, re-applied or rotated from portrait. The root size (890, 3600, 6000) and reducing motion effects have nothing to do with it. So don't calibrate the layout by "how it behaves when the key isn't written".
  - The effect of this key on the old format (a single square root) hasn't been tested, and `package()` adds it only for the Duo format.
- **Use 6000 for the root's side length** (`DUO_R`, the same as the stock file).
- **Behaviour on a device**:
  - Each screen shows its own set of layers, and the Lock / Home / Sleep values and the portrait / landscape values all switch accordingly.
  - Depth (FLOATING over the clock), gyro and AOD (clock on the very top) are all the same as the old format.
  - When folding and unfolding, the two sets of layers don't deform between each other and each screen shows only its own; on the half that is rotating, the system adds dimming and blur.
  - Opening the phone wakes the inner screen from AOD, so the "Sleep → Lock" transition is the animation you can see while folding and unfolding. The stock fold / unfold scaling is guessed to come from here ⚠️.
- **kit**:
  - `duo_tree(name)` builds the top-level tree.
  - `Layer.land(kp, lock, home, sleep)` sets the landscape values.
  - `duo_caml(screens)` writes the output.
  - `make_duo_previews(screens, dir, names)` previews the three postures, with the clock drawn per `DUO_VIEWS`.
- **The user's clock is stretched taller.** Measured from the screen centre to the bottom of the clock (px): cover screen −24, inner screen portrait +369, landscape −57. The width of the digits changes with the time, so for x take the widest one seen.

### F5 One composition, framed per screen ✅ (`build_tendies.py`)
The user rejected "rearranging elements by orientation": in landscape the character stands on one side with the sword on the other, and in AOD the two people are pulled apart, which was called "messy, not tidy, not as good as the original". It was changed to the following:
- **The scene is written only once**: as before, in S×S point coordinates.
- **One copy per screen**: `duo_screens(scene, frames, extras)` makes a copy for each screen, adds the suffix ` ONE` / ` TWO` to every layer name, and puts it into a Frame layer. The Frame's `transform.scale.xy` is pixels per point, and `position.y` decides the height. The inner screen's landscape framing is written on the same Frame with `.land()`.
- **The framing parameters live in `POSTURES`**:
  - `F`: the size.
  - `head`: where the character's head top lands, about a third of the way up from the bottom of the clock. At Lock it relies on depth, with her in front of the clock.
  - `duo_head`, `duo_h`: the head top and full height of the two people in AOD.
  `framing()` uses these to work out the Frame's offset and the scale of the two people in AOD.
- **The vignette follows the shape of the screen**: one elliptical vignette per posture. The inner screen gets two, portrait and landscape, switched by orientation with an opacity state plus `.land()`. With only one square vignette, its edges show in landscape (seen on a device ✅).
- **The background has to cover the widest range**: the background image and the light beams both have to cover the widest range of every posture. The beam image fades out on its left and right sides so that its edges can't be seen in landscape. Landscape is wider, so the pan distance is shortened (`LAND_PAN`).
- **The cover screen's framing is tighter than the inner screen's**, so that when the phone is opened it looks like the camera pulling back.

### F6 AOD figures as half-body ✅
The user asked to "make the people bigger and put them lower, a half-body feeling". The method:
- The two people stand side by side at y = 0, with a total height of `DUO_H`.
- For each posture, a `Duo Zoom` with its anchor at the feet enlarges them, then lifts them so the head tops sit about 60–80 px just below the lower edge of the clock, with the body cropped off at the bottom edge of the screen.
- Only the top 72% (`DUO_KEEP`) could possibly show; the rest is cropped off directly to save memory.
- The sprite uses the original image (about 3800 px tall), scaled down to the largest display size.

### F7 Card-style layout: content hung on the four corners ✅ (personal `ports/build_nina_card.py`)
When the source is a portrait card with a frame (white border, grey panel, stickers all around), in landscape you can't just enlarge and crop, or only one face is left. The method is to make the card widen and grow taller with the screen:
- **The card keeps its original proportions**: the scale is `s = min(screen width / card width, screen height / card height)`. In portrait it exactly fills the width, and in landscape exactly the height.
- **Everything hangs from one corner of the card**: the anchors of four "corner groups" are each at one corner of the card, positioned at the matching corner of the screen, with scale `s`. The layers inside use the original image's pixel coordinates directly, and no longer need to care about the posture. The inner screen's portrait and landscape values are written on the corner groups with `.state()` plus `.land()`.
- **The frame isn't an image**: the panel is a very large grey block, with a very large white block on each of the four sides, hung in the matching corner group; the rounded corners are filled in with four small images. When the screen gets wider, the panel naturally gets wider with it.
- **In landscape, things are split between the two sides' corners**: stickers on the left half of the original go to the bottom-left corner, and the character and the right half's go to the bottom-right corner. In portrait the card exactly fills the width, and the positions of the two corners come out the same, so they separate only in landscape. The first version kept the name sticker next to the character in landscape, and the user said "it looks a bit off"; it had to move to the bottom-left corner to look coordinated, and the user hoped for more use of the Duo per-screen format.
- **After a sticker is moved away, the part of the character it covered shows.** That part was painted in (G5) and must not be shown statically. In landscape enlarge the character and put her lower, so the lower edge of the frame hides that stretch: the `home` entry of `POSE` gives the enlargement factor, and the row of the original image at which the frame cuts.
- **The edge where the frame cuts the character** (the original is drawn that way): the frame's lower edge goes in FLOATING, laid over the character as an occluder. The character's anchor is at the bottom-right corner of the panel, and scaling and raising and lowering all pivot about this point, so the cut edge always stays against the frame. The character's gyro amount has to be the same as the frame's, or the cut edge separates from the frame.
- This is still the same composition (F5): everything in each corner stays in that same corner, and only the panel in the middle gets bigger.

---

## G. Asset pipeline

### G1 Game data ✅
Take ONGEKI as an example (the assets come from game data obtained lawfully by the user, exported with AssetRipper):
- Character data: `StreamingAssets/GameData/A000/chara/charaXXXXXX/Chara.xml`, containing the name, profile, lines and birthday.
- Card data: `card/*/Card.xml`, mapping to the CharaID.
- The cut-out card art is in `ui_card_chara/UI_Card_Chara_<id>.png`, at 768×1052.
- The story sprites are in a Sprite atlas, cropped by `m_Rect`; note that Unity's y axis points up.
- When you meet an image from the official website, first remove the drop shadow: clear the pixels with alpha < 32.

**`ongeki.py`: reading the official assets directly** ✅ (a module inside the repo; the path can be changed with the environment variable `ONGEKI_EXPORT`):
- `card(id, full=False)`: the cut-out card art or the complete illustration, 768×1052.
- `story_sprite(chara, face)` / `story_face(chara, face)`: story sprites, which combine the body and the expression face according to the prefab's RectTransform anchors.
  - Data flow: `textureRect` in `Sprite/*.asset` points at pixels on the atlas (y axis pointing up), and the guid of `texture` maps to `Texture2D/*.png.meta`.
  - The original size of a story sprite is about 509×1449. Enlarged 4× with Real-ESRGAN, at 545 pt tall it comes to about 10 px/pt.
- `chapter_bg(id, layer)`: chapter backgrounds, 1080×1080 squares, which match our root exactly. Some backgrounds also have layered versions, for example `9903401` with the sky `_01`, big tree `_02`, school plaza `_03` and canopy glints `_04`, which can be layered for parallax and day / night versions.
- `texture(name)`: any Texture2D. Usable ones include:
  - Leaves `FX_mm_leaf_01` and `st_2030_leaf`, cut apart with `cut_sprites`.
  - Stars `Star_001` and `st_2015_star_df`, and the starry sky `st_2000_sky_df`.
  - Clouds `st_*_cloud_df` and various glares.
- Additive-brightening textures on a black background (glare, starbursts, flashes) have to be converted to "alpha = brightness" before use, that is `build_chinatsu.glow_alpha`.

**Aligning layered backgrounds** ✅: when the official composite and the layered images have different scales, use `cv2.matchTemplate` (mask = the layer's alpha) to search scale and position between 0.4× and 1.3×, and once found, overlay it semi-transparently on the composite once to confirm. If the school layer differs a lot from the composite (the composite has extra lighting effects added), arrange it with "bottom aligned, full width" instead, and rearrange the layers according to our layout.

### G2 Upscaling ✅
Real-ESRGAN `realesrgan-x4plus-anime` (ncnn-vulkan, about 3 seconds per image on an RTX 5080; kept locally in `tools/realesrgan/` and not in the repo), with the upscaled result saved to `sources/<character>/*_x4.png`. The reference authors' backgrounds were upscaled with tools such as AniScale.

### G3 Intake processing ✅ (`build_arisu.source()`)
1. `trim`
2. `clean_alpha`: clears the alpha < 8 noise after upscaling
3. `edge_fade`: melts away the edges where the card art was cut off
4. `radial_fade`: melts away cropped supporting characters or props with a spotlight shape
5. `resize_premul`: scales down to exactly pt×3

Two more tools: `lum_to_alpha` turns light effects on a black background into alpha, and `extract_shards` cuts shard images into individual shards using connected components.

### G4 Procedurally generated sets ✅ (Arisu; **abstract elements only**)
It is **forbidden** to draw concrete organic objects in code (flowers, plants, tents, telescopes, animals), and don't use AI-generated assets either. Chinatsu's first version was rejected as a whole for this reason; see the design principles in SKILL.md for details. The only things that may be drawn in code are light beams, glows, gradients, vignettes, particles and paper pieces, and regular man-made sets such as curtains and stage floors.
`velvet_panel` (velvet, folds, gold trim, tassels), `valance`, `stage_floor`, `backdrop`, `beam`, `pool`, `soft_glow`, `vignette`, `jelly_star`, `sparkle`, `confetti`, `paw`, `glyph_z`, `cardboard` (cardboard props, with an INK outline and hanging string), and `playbill` (with a song cover placed in it).
- Draw details at 4× size first, then scale down to @3x.
- Dotted textures should be laid on as another layer; don't punch holes in the alpha.
- Don't use `np.roll` to shift a shadow; it wraps the shadow around to the other side.

### G5 Splitting a flat-colour illustration into layers in code ✅ (personal `ports/nina_cutout.py`; stacked back together the average difference from the original is 0.15/255)
Suited to illustrations with a solid-colour base and sharp sticker edges (sticker cards, collage posters). It doesn't rely on a model's guesses; everything is judged by colour and shape:
1. **Background**: the white of the card and the grey of the panel are each a single colour. Count grey only inside the panel and white only outside it, and what connects to the large areas of base colour is background. Small same-colour patches inside the panel are checked one by one: those between strands of hair are cut-outs, and those on a skirt are shadows.
2. **Separate stickers**: after subtracting the background, each connected region is one sticker.
3. **Stickers stacked on one another** are separated by their own outlines:
   - With an outline stroke: the white border inside the line and the content form one closed region, and growing outward by one line width gives the whole sticker.
   - With a pure black outline plus an offset shadow: the sticker outline is pure black (0) and the character's line art is near black (about 20), so a threshold separates them. Fill the outline, and add the shadow colour ring at the bottom right.
   - Photos and labels: measure the four edges and cut with a quadrilateral.
4. **The covered parts must be filled in**, since the layers move relative to each other:
   - White borders and outline strokes: grow outward from the content's outline and redraw.
   - Photos: repeat the nearest visible pixels along the photo's own direction.
   - Characters: `cv2.inpaint`, taking colours only from her own pixels.
   - The filled-in part can withstand only a few pixels of displacement, so give a sticker lying on a character less gyro amount.
5. **Edges**: on the ring where a sticker meets the base colour, the pixels of the original are a mix of the sticker colour and the base colour. The base colour B is known; take the colour within 3 px farthest from B as the sticker colour F, and alpha is how far this pixel has gone from B toward F. What you get is the original's own anti-aliasing, with no white fringe when moved onto a dark background.
6. **Verification**: stack all the layers back in their original front-to-back order and compare pixel by pixel with the original.

---

## H. Performance and version variants

### H1 Zero looping animations at standby (hard rule) ✅
The user reported that the phone gets hot at standby. Using `scripts/measure_backboardd.py`, we read the CPU of backboardd (the system process that composites the screen) from a computer, sitting idle on the Home Screen for 60 seconds:

| Wallpaper | Average CPU |
|---|---|
| Static wallpaper | 5.7% |
| Manosaba, Chinatsu, FX, Arisu (old versions, with looping animations) | 32–38% |
| Chinatsu with all looping animations removed | 5.2% |
| Chinatsu keeping only one 29 pt rotating star | 26.3% |
| Manosaba Duo version (zero loops, all motion in transitions) | **4.0%** |
| Nina sticker card (zero loops; which screen it was sitting on wasn't confirmed when measuring) | 2.9% ⚠️ |

Power use has almost nothing to do with how many animations there are; the key is "whether anything is moving at all": as soon as one thing moves, the whole picture has to be redrawn every frame. So the rule is zero loops at standby, with motion put into transitions (§T).

Other approaches tried (all on top of Chinatsu):

| Approach | Average CPU | Result |
|---|---|---|
| Set the animated layers' opacity to 0 on the Home Screen | 34.7% | Still draws power; it is redrawn even when you can't see it |
| Pause with a `speed` state (E8) | 3.9% | Saves power, but jumps around mid-transition |
| Add frame-rate-limiting settings to the animation (`frameInterval`, `discretizesTime`, `preferredFramesPerSecond`) | 18.5% | Saves only half; which of the three took effect is still unknown ⚠️ |
| Animate only on the Lock screen, with still stand-ins on the Home Screen and AOD (E6 + E7 + E8) | 6.7% | Saves power on the Home Screen, but the Lock screen still draws power, and pulling back down to Lock stutters; vetoed by the user |

When measuring, the phone has to lie flat on the desk without moving, sitting on the Home Screen. A foreground app (such as Discord) pushes the number above 20%, and so do the tiny shakes that the gyro senses when the phone is hand-held.

### H2 Memory and version variants

- **Memory**: the build prints the decoded size (width × height × 4). Arisu is about 77 MB, 36 images.
  Among the reference wallpapers, rosalia has a 7680×3268 image that alone is about 100 MB. The author also notes that models with less than 8 GB of memory should use the "better performance" version.
- **Reference sizes (decoded images, upper bound)** 🔶: Mahiro Oyama about 22 MB, Fragrant Flower about 21 MB, Nazuna Nanakusa about 39 MB, Kaoruko Waguri about 50 MB, Rikka Takanashi about 160 MB, Frieren up to about 1.9 GB. They all ship as one version for every model, with no performance variant. We have not tested any of them on an iPhone 18 Pro.
- **Performance version** 🔶: the same assets at a reduced resolution, for example 7680→2456 px (26 MB→6 MB) and 4961→1966 px (48 MB→6 MB). In our pipeline that amounts to setting `PPT` to 2. Offer it when the user reports stutter or crashes.
- **No-AOD version** 🔶: changes only the layout of Sleep (position / size). The author explains that users who don't turn on AOD should choose this version to avoid animation bugs.
- For now we ship only one version. Add a variant switch when the user needs it, for example a `--perf` argument that uses `PPT=2`.

---

## P. Porting someone else's wallpaper to the Duo ✅ (`ports/`, personal use only, not placed in the repo)

User feedback: the first port was me re-laying it out my own way, and it was called "all the original character is gone"; there were also problems such as characters occluding each other, cut-off text showing in landscape, and the staggered layering of the always-on display disappearing. The principles are as follows:

1. **If the author has an iPad version, port the iPad version.** The iPad version is already a square canvas that works in both portrait and landscape, the same idea as our square root, and the whole thing just needs uniform scaling (`ports/build_gbc_ipad.py`).
   - The scale has to be a little less than filling: the Duo in portrait is narrower than the iPad (0.69 versus 0.75), and when filling, the main title would touch the edge of the cover screen. First measure the extent of the main text, then pick the scale, leaving at least a 20 pt margin.
   - The iPad's Sleep is only the instant of the screen turning off, since the iPad has no AOD; on the Duo Sleep becomes the AOD shown for a long time, so apply the "head below the clock" rule. The way to do it is to keep the original's staggered motion and move the whole group down.
   - When the original has two sets of states, light and dark, don't split them into two files (a user requirement). Lock and Home use light, and the always-on display uses dark.
     - Method: cross-fade only the solid-colour backgrounds. The dark background is underneath and the light one on top, with the light one's opacity state set to (1, 1, 0). The text and patterns shared by the two themes go on a single transparent image laid over both backgrounds.
     - Don't stack two opaque panels and fade them. The light panel of the GBC original is about 0.75 pt larger than the dark one, so at the halfway point of the fade the extra ring of edge turns into a white frame (seen on a device ✅).
     - When the two panels are the same ink laid on different base colours, a difference matte can compute the transparency once: `a = 1 - (light version - dark version) / (light base - dark base)` ✅.
     - The outlined repeated lettering that the original cuts off at the panel edge can be rebuilt from the solid lettering and extended to the full width of the screen (a user requirement) ✅. GBC's outline is an inner outline of about 1.45 px on the solid lettering, with a fixed spacing per row.
     - The character hides down below the screen on both the Home Screen and the always-on display, and can't be seen even after the gyro lifts. When going from the Home Screen into AOD the character pops up for a moment; for the cause and the handling see the beginning of §A.
     - AOD has no depth, so the main title has to move as a group below the clock, centred between "the lowest bottom of the clock" and "the highest bottom of the screen" (`tendies_kit.clock_floor()`) ✅.
2. **When there is only a phone version, map the original's coordinates faithfully; don't re-arrange on your own.**
   - Every element's position is converted from the original's coordinates: portrait stretched wider (for example ×1.3–1.43), height ×0.93, with sizes kept proportional.
   - Elements that depend on one another are handled as a group, keeping the original's relative distances, for example a character and her title (`rel()`).
   - Keep the original's stacking order and signature elements, for example FX's striped window frame: the left and right edges of the window are tucked inside the portrait picture and the top and bottom edges placed outside the landscape crop area, so portrait shows the stripes at top and bottom and landscape shows the stripes at left and right.
   - Also keep the hand-offs the original arranged deliberately, for example Kurumi on Lock and on the always-on display being in the same position, so there is continuity as it goes into the always-on display. In that case the clock may cover the face, and that should be reported to the user so the user can decide.
3. **Text has to be shown in full or hidden completely within every crop range**: check all three states, all three postures and the gyro's tilt limits, with `port_util.text_check()`. Decorative bleed text (such as the outlined lettering at the edges) is excepted.
4. **The original's state switching is a spring animation, and ours is linear interpolation with the finger.** The parked position has to be right where it is just off screen (a short trip), or the middle of the swipe will be completely empty. Large colour blocks should fade in place instead of sliding.
5. **Memory**: use `place_trim()` to crop off the transparent edges, with the position unchanged. An image placed inside a scaling group only needs `PPT × the scale ratio`.

## I. Verification tools

| Tool | Use |
|---|---|
| `make_previews(root, dir, names)` | State × posture overview, GIF, two transition breakdown images, and prints the brightness |
| `transition_strip(root, a, b, path)` | 6 progress points between any two states × postures |
| `state_luminance(root)` | Y and L* of each state, to see the home / lock ratio |
| E3 diff check | Whether the occlusion leaks |
| The user's repair script (oracle) | `python -I tools/fix_caplayground_depth_gyro.py out/X.tendies -o <temp>/check.tendies`: the structure is accepted and the CA resources are identical byte for byte. If the script isn't on the machine, skip it |
| `scripts/ref_*.py` | Analyse reference files; see reference-catalog.md |
| `make_duo_previews(screens, dir, names)` | Overview and transition breakdown images of the Duo per-screen format |
| `scripts/measure_backboardd.py LABEL` | Measures the phone's backboardd CPU from the computer: 60 seconds, prints the mean, median and memory, and logs them to `out/perf/measurements.csv`. Needs: developer mode, `pymobiledevice3`, and `pymobiledevice3 remote tunneld` run as administrator (needed from iOS 17; iOS 27 mounts the developer image by itself) |
| Pushing to AirCard | `pymobiledevice3 apps push --documents com.mak5er.aircard X.tendies /Documents/Tendies/X.tendies` (the bundle id of AirCard Depth Test). On Windows install Apple Devices first; under Git Bash add `MSYS_NO_PATHCONV=1`, or the phone-side path gets rewritten |
| Screenshotting the phone from the computer | `pymobiledevice3 developer core-device get-display-info` lists the screens and their `uniqueId`; `... core-device screen-capture screenshot --display-unique-id <the inner screen's id> out.png` captures the inner screen. `developer dvt screenshot` can capture only the cover screen. When the picture has a lot of detail (a PNG of about 15 MB or more) the service disconnects; instead ask the user to take the screenshot on the phone, then fetch it with `pymobiledevice3 afc pull /DCIM/100APPLE/<file name> <local path>` (get consent first, and take only the specified ones) |
| Seeing how the system loads a wallpaper | Save `pymobiledevice3 syslog live` to a file and search for `CollectionsPoster{WallpaperKit}`. Useful messages: `Parsed variant` (each screen's idealSize and refBounds), `Switching variant`, `Initial orientation of poster`, `CAML warning`. They appear only when you switch wallpapers or lock and then wake the screen |
| No administrator tunnel needed | DVT and CoreDevice commands work with `--userspace` added, with no need to start `remote tunneld` first. `measure_backboardd.py` falls back to it automatically when it can't find a tunneld |
