# CAML and .tendies format cheat sheet

Every snippet in this file is copied from real files: the `Suzushima-Arisu-Fold.tendies` we built, and the reference wallpapers.
- 🔶: seen only in reference wallpapers (LayeredAnimation).
- ✅: our kit emits it and it has been verified on a device.

## 1. Package structure

### 1.1 Our ParameterizedCA ✅ (produced by `tendies_kit.package()`)

```
descriptors/<UUID>/                         ← every directory level inside the zip needs an explicit entry (Nugget counts descriptors/X/)
  com.apple.posterkit.provider.descriptor.identifier
  com.apple.posterkit.provider.identifierURL.suggestionMetadata.plist
  com.apple.posterkit.role.identifier
  providerInfo.plist
  versions/0/
    com.apple.posterkit.provider.instance.renderingConfiguration.plist      ← iOS 27 fix: turns on depth and motion effects
    com.apple.posterkit.provider.instance.complicationLayout.plist
    com.apple.posterkit.provider.instance.titleStyleConfiguration.plist
    supplements/0/com.apple.posterkit.provider.supplementURL.homescreenConfiguration.plist
    contents/
      .com.apple.posterkit.provider.contents.configurableOptions.plist      ← hidden file, stores preferredRenderingConfiguration
      com.apple.posterkit.provider.contents.otherMetadata.plist
      com.apple.posterkit.provider.contents.userInfo
      7400.WWDC_2022-390w-844h@3x~iphone.wallpaper/
        Wallpaper.plist
        <identity>.Clownfish_Gyro.ca/       ← the name must contain "Clownfish" with exactly this capitalisation
          index.xml  (rootDocument = main.caml)
          main.caml
          assetManifest.caml
          assets/*.png
```

`Wallpaper.plist` (our version):
```python
{'assets': {'lockAndHome': {'default': {'assetFileName': '727037.Clownfish_Gyro.ca', 'identifier': 7920,
                                        'name': 'Lavender', 'type': 'ParameterizedCA'}}},
 'family': 'Marble', 'logicalScreenClass': 'any', 'appearanceAware': False, 'identifier': 727037,
 'productTypes': ['iPhone18,3', 'iPhone19,4', 'iPhone18,4'], 'wantsDeviceMotion': True, 'version': 6,
 'contentVersion': 1.07, 'preferredProminentColor': {'default': '#FFFFFF'}, 'preferredTitleColor': ['#FFFFFF02'],
 'name': 'Lavender'}
```

- The identity and the two UUIDs are all derived from the SHA-256 of the CAML plus the PNGs. If the content doesn't change, neither does the identity, so the identity can also be used to tell quickly whether "the output changed after a refactor".
- Changing only the outer file name or `family` has no effect on iOS 27's depth check.

### 1.2 LayeredAnimation 🔶 (CAPlayground export; nearly all reference wallpapers)

```python
{'assets': {'lockAndHome': {'default': {'type': 'LayeredAnimation', 'identifier': 7400, 'name': 'WWDC 2022',
    'backgroundAnimationFileName': '7400.WWDC_2022_Background-390w-844h@3x~iphone.ca',
    'floatingAnimationFileNameKey': '7400.WWDC_2022_Floating-390w-844h@3x~iphone.ca',
    'foregroundAnimationFileName': '7400.WWDC_2022_Foreground-390w-844h@3x~iphone.ca'}}},
 'family': 'WWDC22', 'logicalScreenClass': '390w-844h@3x~iphone', 'appearanceAware': False, 'identifier': 7400, 'version': 1}
```

- The three `.ca` bundles each have a complete layer tree and states: Background (below the clock), Floating (above the clock) and Foreground. The Foreground in the reference wallpapers is always empty.
- **It loses gyro on iOS 27, so we don't use it.** When reading a reference, just map its Background / Floating to the `BACKGROUND` / `FLOATING` groups under our root.
- CAPlayground exports use the stock WWDC 2022 carrier (id 7400, `390w-844h@3x~iphone`), write no `productTypes`, and put the descriptor under `versions/1/`; the recognition checklist is in reference-catalog.md §6.
- CAPlayground canvas sizes vary:
  - Phone ones are commonly 1216×2160, 2000×3840, 1900×3840, or use 390×844 coordinates directly.
  - iPad versions use a square: 3176², 5435², 7680².
  - The root is always `geometryFlipped="0"` with the y axis pointing up, the same as ours.

## 2. Layers

```xml
<CALayer id="..." name="unique name" bounds="0 0 W H" position="X Y" anchorPoint="0.5 1" zPosition="0"
         geometryFlipped="0" masksToBounds="0" opacity="1" transform.rotation.z="0.1"
         transform="rotate(5.7deg) scale(1.2, 1.2, 1)" backgroundColor="0.02 0.02 0.07" minificationFilter="trilinear"
         allowsEdgeAntialiasing="1" allowsGroupOpacity="1" contentsFormat="RGBA8" cornerCurve="circular">
  <contents><CGImage src="assets/x.png"/></contents>
  <sublayers> ... </sublayers>
  <animations> ... </animations>
</CALayer>
```

- `position` is where the anchor point sits in the parent's coordinates.
- CAPlayground group layers often have `bounds="0 0 0 0"`. The children are drawn as usual; the group itself just has no content.
- A group with `kind="CATransformLayer"` does not flatten its children. We put all the gyro parallax on groups like this.
- `minificationFilter="trilinear"` stops a shrunken large image from flickering; use it on large areas of fine texture, such as floors and curtains.

## 3. Animations

### 3.1 What our kit emits ✅
```xml
<animations>
  <animation key="animation-0" type="CAKeyframeAnimation" keyPath="transform.rotation.z" autoreverses="1"
             beginTime="1e-100" duration="7" speed="1" removedOnCompletion="0" repeatCount="inf"
             repeatDuration="inf" calculationMode="linear" timingFunction="easeInEaseOut" timeOffset="2.5">
    <keyTimes><real value="0"/> ... </keyTimes>          <!-- only emitted when key_times is given -->
    <values><real value="-0.02"/><real value="0.02"/></values>
  </animation>
</animations>
```

- `beginTime="1e-100"` plus `repeatCount/repeatDuration="inf"` is the standard way to write an endless loop.
- `timeOffset` is used to stagger the phase of objects of the same kind.
- Value types:
  - `position` uses `<CGPoint value="x y"/>`.
  - `position.x` / `position.y` use `<integer>`: the kit rounds them, and CAPlayground writes it the same way.
  - Everything else uses `<real>`.
- `timingFunction` is applied to every keyframe segment, for example `easeInEaseOut`, `linear`, `easeOut`.
- keyPaths the kit is verified to use:
  - `position`, `position.x`, `position.y`
  - `transform.rotation.z`, `transform.scale`
  - `opacity`

### 3.2 Using keyTimes for "pause → move" 🔶✅
FX-Fighter's signboard has a 20-second loop that holds still for the first 98% and slides in the last 2%:
```xml
<animation ... keyPath="position.x" autoreverses="0" duration="20" calculationMode="linear" timingFunction="linear">
  <keyTimes><real value="0"/><real value="0.98"/><real value="1"/></keyTimes>
  <values><integer value="232"/><integer value="232"/><integer value="249"/></values>
</animation>
```
In the kit this is written `layer.animate("position.x", [232, 232, 249], 20, autoreverses=False, timing="linear", key_times=[0, .98, 1])`. Our mascot's little hop and the paw prints both use keyTimes (✅).

### 3.3 Several animations on one layer 🔶
CAPlayground writes the first animation as `<animation key="animation-0">`, and **the later ones as `<p key="animation-1">`, `<p key="animation-2">`**, with exactly the same attributes:
```xml
<animations>
  <animation key="animation-0" type="CAKeyframeAnimation" keyPath="position.y" duration="3.6" ...>...</animation>
  <p key="animation-1" type="CAKeyframeAnimation" keyPath="position.x" duration="4.52" ...>...</p>
  <p key="animation-2" type="CAKeyframeAnimation" keyPath="transform.rotation.z" duration="6" ...>...</p>
</animations>
```
- Reference wallpapers use this a lot; for example a blink layer has both a position and an opacity animation.
- The kit currently emits only one animation per layer and uses nested layers instead. To support it: change `Layer.anim` into a list, and make `anim_xml` use `<p key="animation-{i}">` for i ≥ 1. The first time it is used, ask the user to confirm on the device.

### 3.4 Per-frame contents 🔶
```xml
<contents><CGImage src="assets/0.jpg"/></contents>
<animations>
  <animation type="CAKeyframeAnimation" calculationMode="linear" keyPath="contents" beginTime="1e-100" duration="6.5"
             removedOnCompletion="0" repeatCount="inf" autoreverses="1">
    <values><CGImage src="assets/0.jpg"/><CGImage src="assets/1.jpg"/> ... </values>
  </animation>
</animations>
```
XeleidScope used 390 frames and the file is 292 MB, which is far too heavy. Animations with only a few frames can use stacked-layer page flipping instead (techniques C8).

### 3.4b CAPlayground "video" layers 🔶 (Frieren)
CAPlayground can turn an image sequence into a layer that steps through the frames. In the CAML it is a normal layer with extra attributes and a discrete `contents` animation:
```xml
<CALayer name="Right Braid Full" ... caplayFrameExtension=".webp" caplaySyncWWithState="0" caplaySyncStateFrameMode="{}">
  <contents type="CGImage" src="assets/HairVideo_RightBraidFull_0.webp"/>
  <animations>
    <animation type="CAKeyframeAnimation" calculationMode="discrete" keyPath="contents" beginTime="1e-100" duration="4"
               removedOnCompletion="0" repeatCount="inf" repeatDuration="0" speed="1" timeOffset="0" autoreverses="0">
      <values><CGImage src="assets/HairVideo_RightBraidFull_0.webp"/> ... 100 frames ...</values>
    </animation>
  </animations>
</CALayer>
```
- CAPlayground marks such a layer with its own attributes: `caplayKind="video"`, `caplayFrameCount`, `caplayFPS`, `caplayDuration`, `caplayAutoReverses`, `caplayFramePrefix`, `caplayFrameExtension`, `caplaySyncWWithState` and `caplaySyncStateFrameMode`. iOS ignores them; they are the editor's bookkeeping.
- Variants seen: Frieren steps with `calculationMode="discrete"`, Akame ga Kill uses `linear` on a 91-frame, 15 fps, 6.08 s loop (1080×1920 WebP). When a video is imported as a file (Makeine, layer named `345245.mp4 1`), CAPlayground writes one child layer per frame (`<id>_frame_N`, 281 of them) instead of a `contents` animation, and sets `caplaySyncWWithState="1"`; see techniques.md C12.
- The frames are **WebP**, 20 to 90 KB each, 100 frames over 4 seconds (25 fps). The reference loads them from `assets/`; we have not tried WebP, or `calculationMode="discrete"`, in our pipeline.
- Frieren has five such layers, so the zip is 28 MB but the decoded size is large (reference-catalog.md §6).
- Same standby cost as any other loop (techniques.md §H1).

### 3.5 Dense value lists to imitate stepping 🔶
The reference wallpapers don't use keyTimes. They use "lots of 0s and a few 1s" with linear to make blinks or lightning; for example `blink` is 140 values over 2 seconds with autoreverse, and only the last 6 are 1. The effect is the same, but the file is long-winded; we use keyTimes instead.

## 4. Blend modes and filters 🔶 (not supported by the kit yet)

```xml
<CALayer name="Light Leak" ...>
  <compositingFilter type="CAFilter" filter="overlayBlendMode" name="overlayBlendMode"/>
  <filters>
    <CAFilter filter="gaussianBlur" name="Gaussian Blur 1" enabled="true" inputRadius="20"/>
  </filters>
  <contents><CGImage src="assets/light.png"/></contents>
</CALayer>
```

- `filter` values seen:
  - `normalBlendMode`, `lightenBlendMode`, `overlayBlendMode`, `multiplyBlendMode`
  - `colorDodgeBlendMode`, `colorBurnBlendMode`, `saturationBlendMode`, `colorBlendMode`
- `filters` seen:
  - `gaussianBlur` (`inputRadius`)
  - `colorHueRotate` (`inputAngle`; only 0 has been seen in the references)
- Both elements go before `<contents>`.
- How to extend the kit: add `blend` and `blur` fields to `Layer`, and have `layer_xml` emit the two snippets above from those fields. The preview renderer (`render`) doesn't simulate blend modes, so keep that in mind when looking at previews.

## 5. Particle emitters

### 5.1 What the kit emits ✅
- The emitter is a rectangle, `emitterPosition` is at the centre of the layer, and `emissionRange` is 2π.
- Cell attributes are taken from `Layer.emitter["cells"]`, with the fields: `name`, `img`, `birthRate`, `lifetime`, `lifetimeRange`, `velocity`, `velocityRange`, `scale`, `scaleRange`, `alphaSpeed`, `spinRange`, `color`, `alpha`.

### 5.2 The reference wallpapers' full form 🔶
Selector's star rain:
```xml
<CAEmitterLayer name="Emitter" bounds="0 0 2000 3840" position="850 1920" speed="3"
                emitterPosition="1150 4000" emitterSize="2000 86" emitterShape="rectangle" emitterMode="volume"
                renderMode="additive" birthRate="1" ...>
  <emitterCells>
    <CAEmitterCell name="Cell 1" color="1 1 1" contentsScale="1.2" birthRate="0.65" lifetime="20" velocity="250"
                   emissionRange="0" emissionLongitude="-1.5707963267948966" emissionLatitude="0" scale="1" scaleRange="0"
                   scaleSpeed="0" alphaRange="0" alphaSpeed="0.1" spin="0" spinRange="0" xAcceleration="0" yAcceleration="0"
                   redRange="0" greenRange="0" blueRange="0" redSpeed="0" greenSpeed="0" blueSpeed="0">
      <contents><CGImage src="assets/star.png"/></contents>
    </CAEmitterCell>
  </emitterCells>
</CAEmitterLayer>
```
- Possible values: `emitterShape` is `point` or `rectangle`; `emitterMode` is `volume`, `surface` or `outline`; `renderMode` is `unordered` or `additive`.
- The layer's `speed` speeds up the whole emitter's time.
- `emissionLongitude` is an angle in the xy plane; -π/2 means downward (the y axis points up).

## 6. The ParameterizedCA root `<style>` ✅

```xml
<style>
  <wallpaperBackgroundAssetNames type="NSArray"/>
  <wallpaperFloatingAssetNames type="NSArray"/>
  <wallpaperParallaxGroups type="NSArray">
    <NSDictionary>                                   <!-- one entry each for x and y, per layer -->
      <axis type="string" value="x"/>
      <image type="string" value="null"/>
      <keyPath type="string" value="transform.translation.x"/>
      <layerName type="string" value="Backdrop Parallax"/>
      <mapMaxTo type="integer" value="6"/><mapMinTo type="integer" value="-6"/>
      <title type="string" value="Gyro"/>
      <view type="string" value="Background"/>       <!-- Background or Floating, depending on the top-level group it belongs to -->
    </NSDictionary>
  </wallpaperParallaxGroups>
  <wallpaperPropertyGroups type="NSArray">
    <NSDictionary>                                   <!-- one entry per (layer, keyPath) state -->
      <image type="null"/>
      <keyPath type="string" value="opacity"/>
      <layerName type="string" value="Set Glow"/>
      <v_home type="real" value="0.35"/><v_lock type="real" value="0"/><v_sleep type="real" value="0"/>
      <view type="string" value="Background"/>
    </NSDictionary>
  </wallpaperPropertyGroups>
</style>
```

- Layers are **matched by name**, so names must be unique.
- State keyPaths verified on a device: `opacity`, `position.x`, `position.y`, `transform.scale.xy`, `transform.rotation.z` (Chinatsu's hand, FX's whirlpool), and also:
  - `speed`: setting it to 0 pauses the looping animations underneath, but it jumps around mid-transition (techniques.md E8).
  - `hidden`: an interpolated in-between value counts as hidden as long as it isn't 0 (E6).
- An `opacity` state value above 1 is clamped to 1 (E7).
- Reference wallpapers (LayeredAnimation) also use the keyPaths below, which are ⚠️ unverified in ParameterizedCA:
  - `bounds.size.width` / `bounds.size.height`
  - `zPosition`
  - `backgroundColor`
  - `cornerRadius`
- The kit can emit a static `zPosition` and `sublayerTransform` (`Layer(z=..., sublayer="perspective(1250)")`). Apple's Duo wallpapers use them for a 3D effect where "the whole scene pulls back in AOD"; we haven't verified it on a device ⚠️.

### 6.1 The `<style>` of the Duo per-screen format ✅ (`duo_caml`)

```xml
<style>
  <wallpapers type="NSArray">
    <NSDictionary>                                   <!-- cover screen; the second dictionary is the Inner Display (ONE) -->
      <backgroundAssetNames type="NSArray"/>
      <backgroundLayerName type="string" value="BACKGROUND TWO"/>
      <backgroundParallaxGroups type="NSArray"> ...same format as wallpaperParallaxGroups... </backgroundParallaxGroups>
      <backgroundPropertyGroups type="NSArray">
        <NSDictionary>                               <!-- no view key; values split into portrait and landscape -->
          <keyPath type="string" value="opacity"/>
          <landscape_home type="real" value="0"/><landscape_lock type="real" value="0.24"/><landscape_sleep type="real" value="0.1"/>
          <layerName type="string" value="Tint Hiro TWO"/>
          <portrait_home type="real" value="0"/><portrait_lock type="real" value="0.24"/><portrait_sleep type="real" value="0.1"/>
        </NSDictionary>
      </backgroundPropertyGroups>
      <floatingAssetNames type="NSArray"/>
      <floatingLayerName type="string" value="FLOATING TWO"/>
      <floatingParallaxGroups type="NSArray"> ... </floatingParallaxGroups>
      <floatingPropertyGroups type="NSArray"> ... </floatingPropertyGroups>
      <idealHeight type="integer" value="678"/><idealWidth type="integer" value="466"/>
      <pixelHeight type="integer" value="2034"/><pixelParallaxBleed type="integer" value="64"/>
      <pixelSquareWithParallax type="integer" value="3553"/><pixelSquareWithoutParallax type="integer" value="3489"/>
      <pixelWidth type="integer" value="1398"/>
      <retinaMultiplier type="integer" value="3"/>
      <screenName type="string" value="Cover Screen"/>
      <supportsLandscape type="integer" value="1"/>
    </NSDictionary>
  </wallpapers>
</style>
```

- The screen values are copied from Apple's original file (`DUO_SCREENS`). `pixelSquareWithoutParallax` 3489 is the pixel length of the inner screen's diagonal.
- The parallax dictionaries keep the old format (including the `view` key), which works on a device.
- `Wallpaper.plist` imports fine with the old template. The root's sublayers follow Apple's order, with the two inner-screen trees first.
- Coordinates and visible areas are in techniques.md §F4.

## 7. LayeredAnimation's state machine 🔶 (only for reading the references)

```xml
<states>
  <LKState name="Locked"><elements>
    <LKStateSetValue targetId="<layer id>" keyPath="position.y"><value type="integer" value="0"/></LKStateSetValue>
  </elements></LKState>
  <LKState name="Unlock"> ... </LKState>
  <LKState name="Sleep"> ... </LKState>
</states>
<stateTransitions>
  <LKStateTransition fromState="*" toState="Unlock"><elements>
    <LKStateTransitionElement targetId="<layer id>" key="opacity">
      <animation type="CASpringAnimation" damping="50" mass="2" stiffness="300" velocity="0" duration="0.8"
                 fillMode="backwards" keyPath="opacity" mica_autorecalculatesDuration="1"/>
    </LKStateTransitionElement>
  </elements></LKStateTransition>
  ...                                                <!-- one *→X and one X→* per state -->
</stateTransitions>
```

- States address layers by `targetId` (the layer id), not by name.
- The state names are `Locked` / `Unlock` / `Sleep`. GBC-iPad also has light and dark versions such as `Locked Light` and `Locked Dark`.
- A transition is a spring animation played after the state is reached (CAPlayground's defaults are mass 2, stiffness 300, damping 50, 0.8 seconds); it does **not** follow the progress of the finger's swipe. This is fundamentally different from ParameterizedCA's linear interpolation. When bringing a reference wallpaper's design over, recheck the in-between frames.

### 7.1 Extra things the CAPlayground examples do with states 🔶
- State keyPaths seen beyond ours: `bounds.size.width`, `bounds.size.height`, `cornerRadius`, `zPosition`, plus `position`, `transform.scale.xy`, `transform.rotation.z` and `opacity`. All are LayeredAnimation and say nothing about ParameterizedCA.
- A state can switch a **particle emitter** on and off through its `opacity` (Rikka: on in Locked, off in Unlock and Sleep).
- Transitions are optional. Kaoruko and Mahiro define none at all; Rikka, Nazuna and Fragrant Flower define `CASpringAnimation` transitions (we checked the keyPath and spring values only on Rikka: `opacity`, damping 50, mass 2, stiffness 300, 0.8 s). What iOS does for a state with no transition element has not been observed by us.
- `<LKStateSetValue>` values can be typed `integer` or `real`; CAPlayground also writes `value="undefined"` for a keyPath it never set for that state (seen on `transform.scale.xy`). Its meaning is unconfirmed; we assume it means "no value".

## 8. `tendies_kit` API cross-reference

| kit | Output |
|---|---|
| `Layer(name, w, h, x, y, kind, img, color, opacity, rot, scale, anchor, trilinear, z, sublayer)` | the layer's attributes and `<contents>`; `z` is `zPosition`, `sublayer` is a `sublayerTransform` string ⚠️ |
| `.add(*children)` | `<sublayers>` |
| `.animate(kp, values, dur, autoreverses=True, timing="easeInEaseOut", key_times=None, offset=0)` | one `<animation>` |
| `.state(kp, lock, home, sleep)` | one entry of `wallpaperPropertyGroups` |
| `.land(kp, lock, home, sleep)` | the `landscape_*` values of the Duo format (needs a `.state()` first) |
| `.parallax = N` | one x and one y entry in `wallpaperParallaxGroups` |
| `.emitter = dict(size, mode, render, cells=[...])` | the CAEmitterLayer's attributes and cells (`kind="CAEmitterLayer"`) |
| `group(name, kind, w=S, h=S, x=C, y=C)` | by default a full-size S×S group |
| `image_layer(name, key, h=None, w=None, x, y)` | fills in the other side from the image's aspect ratio |
| `asset(name, PIL.Image)` | registers `assets/name` |
| `build_caml(root)` → `package(caml, out, build_dir)` | outputs `(out, ident, desc_uuid, ca_name)`; raises an error on looping animations unless `allow_loops=True` |
| `duo_tree(name)`, `duo_caml({"inner": (bg, fl), "cover": (bg, fl)})` | the Duo per-screen format (§6.1) |
| `duo_screens(scene, frames, extras)` → `(screens, per)` | copies the S×S scene to each screen and frames it; `per(name, kp, {posture: value or (lock, home, sleep)})` sets values that differ per posture |
| `first_frame(values, duration, ...)` | the value of a looping animation at second 0: use it when turning an old loop into a still, so the layout doesn't change |
| `make_duo_previews(screens, dir, names)` | the overview and transition strips for the Duo's three postures |
| `package()` | for the Duo format, writes `requiresLandscapeScaling = false` into `Wallpaper.plist` (techniques.md §F4) |
