# -*- coding: utf-8 -*-
"""Survey .tendies reference files without extracting or running anything from them.

Usage:  python -I scripts/ref_scan.py [--json OUT.json] FILE.tendies [FILE.tendies ...]

Reads each zip in memory (size-capped), parses plists with plistlib and the CAML with regular
expressions, and prints one report per file: format, device filter, tool signature, layers, states,
transitions, animations, filters, emitters, images and decoded memory.
Reference files are other creators' work: this script is for learning techniques, not for copying.
"""
import io
import json
import plistlib
import re
import struct
import sys
import zipfile
from collections import Counter

MAX_MEMBER = 400 * 1024 * 1024      # refuse single members larger than this
MAX_TOTAL = 1500 * 1024 * 1024      # refuse archives that expand beyond this
KEYS = ("name", "bounds", "position", "opacity", "anchorPoint", "zPosition", "hidden")
LAYER_TAGS = ("CALayer", "CATransformLayer", "CAEmitterLayer", "CAGradientLayer", "CATextLayer", "CAShapeLayer",
              "CAReplicatorLayer", "AVPlayerLayer")


def png_size(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    return None


def webp_size(d):
    if d[:4] != b"RIFF" or d[8:12] != b"WEBP" or len(d) < 30:
        return None
    k = d[12:16]
    if k == b"VP8X":
        return (1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little"))
    if k == b"VP8L" and d[20] == 0x2F:
        b = int.from_bytes(d[21:25], "little")
        return (1 + (b & 0x3FFF), 1 + ((b >> 14) & 0x3FFF))
    if k == b"VP8 " and d[23:26] == b"\x9d\x01\x2a":
        return (struct.unpack("<H", d[26:28])[0] & 0x3FFF, struct.unpack("<H", d[28:30])[0] & 0x3FFF)
    return None


def jpeg_size(d):
    if d[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(d):
        if d[i] != 0xFF:
            i += 1
            continue
        m = d[i + 1]
        if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            return (struct.unpack(">H", d[i + 7:i + 9])[0], struct.unpack(">H", d[i + 5:i + 7])[0])
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            i += 2
            continue
        i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    return None


def attrs(s):
    return dict(re.findall(r'([\w.:]+)="([^"]*)"', s))


def plist_or_none(data):
    try:
        return plistlib.loads(data)
    except Exception:
        return None


def archived_root(p):
    """Flatten an NSKeyedArchiver plist root one level, enough to read booleans and strings."""
    try:
        objs = p["$objects"]
        return objs[p["$top"]["root"].data if hasattr(p["$top"]["root"], "data") else int(p["$top"]["root"])]
    except Exception:
        return None


def scan_caml(text):
    r = {}
    layers = []
    for m in re.finditer(r"<(%s)\s([^>]*)>" % "|".join(LAYER_TAGS), text):
        a = attrs(m.group(2))
        layers.append((m.group(1), a))
    r["layers"] = len(layers)
    r["layer_types"] = dict(Counter(t for t, _ in layers))
    r["names"] = [a.get("name", "")[:40] for _, a in layers][:40]
    r["banner"] = "CAPlayground" in text
    r["images"] = len(re.findall(r"<CGImage ", text))
    r["gradient_or_color_layers"] = sum(1 for _, a in layers if "backgroundColor" in a)
    r["states"] = re.findall(r'<LKState name="([^"]+)"', text)
    sv = re.findall(r'<LKStateSetValue targetId="[^"]*" keyPath="([^"]+)"', text)
    r["state_values"] = len(sv)
    r["state_keypaths"] = dict(Counter(sv))
    r["transition_elements"] = len(re.findall(r"<LKStateTransitionElement ", text))
    r["transition_anims"] = dict(Counter(re.findall(r'<animation[^>]*type="(CASpringAnimation|CABasicAnimation)"', text)))
    # CAPlayground writes the first animation as <animation key="animation-0"> and later ones as <p key="animation-N">,
    # but frame-sequence layers have <animation type="CAKeyframeAnimation" ...> with no key at all, so match on type.
    anims = re.findall(r"<(?:animation|p)\s([^>]*type=\"CAKeyframeAnimation\"[^>]*)>", text)
    loops = [attrs(a) for a in anims]
    r["layer_animations"] = len(loops)
    r["looping"] = sum(1 for a in loops if a.get("repeatCount") == "inf" or a.get("repeatDuration") == "inf")
    r["anim_keypaths"] = dict(Counter(a.get("keyPath", "?") for a in loops))
    r["anim_durations"] = sorted({a.get("duration") for a in loops if a.get("duration")}, key=float)[:12]
    r["frame_contents_anims"] = sum(1 for a in loops if a.get("keyPath") == "contents")
    r["blend_modes"] = dict(Counter(re.findall(r'compositingFilter[^>]*filter="(\w+)"', text)))
    r["filters"] = dict(Counter(re.findall(r'<CAFilter[^>]*filter="(\w+)"', text)))
    r["emitters"] = len(re.findall(r"<CAEmitterLayer", text))
    r["emitter_cells"] = len(re.findall(r"<CAEmitterCell", text))
    r["parallax_groups"] = len(re.findall(r"<keyPath type=\"string\" value=\"transform\.translation", text))
    r["property_groups"] = len(re.findall(r"<(?:v_lock|v_home|v_sleep|portrait_lock) ", text))
    r["has_style_block"] = "<style>" in text
    r["scripts"] = "scriptComponents" in text and "<scriptComponents/>" not in text
    r["text_layers"] = len(re.findall(r"<CATextLayer", text))
    r["video"] = "AVPlayerLayer" in text
    return r


def scan(path):
    out = {"file": path}
    with open(path, "rb") as fh:
        raw = fh.read()
    out["zip_bytes"] = len(raw)
    z = zipfile.ZipFile(io.BytesIO(raw))
    infos = [i for i in z.infolist() if not i.is_dir()]
    total = sum(i.file_size for i in infos)
    out["expanded_bytes"] = total
    if total > MAX_TOTAL or any(i.file_size > MAX_MEMBER for i in infos):
        out["error"] = "archive too large to scan safely"
        return out
    names = [i.filename for i in infos]
    out["junk"] = sorted({n.split("/")[-1] for n in names if n.endswith(".DS_Store")} | ({"__MACOSX"} if any("__MACOSX" in n for n in names) else set()))
    out["dir_entries_for_every_level"] = any(i.is_dir() for i in z.infolist())
    out["descriptors"] = sorted({n.split("/")[1] for n in names if n.startswith("descriptors/") and n.count("/") > 1})
    out["version_dirs"] = sorted({n.split("/versions/")[1].split("/")[0] for n in names if "/versions/" in n})
    out["runtime_snapshots"] = any("RuntimeSnapshotMetadata" in n for n in names)
    out["hidden_configurableOptions"] = any(n.endswith(".com.apple.posterkit.provider.contents.configurableOptions.plist") for n in names)
    for n in names:
        b = n.rsplit("/", 1)[-1]
        if b == "Wallpaper.plist":
            p = plist_or_none(z.read(n)) or {}
            d = (p.get("assets", {}).get("lockAndHome", {}) or {}).get("default", {})
            out["wallpaper"] = {k: p.get(k) for k in ("identifier", "name", "family", "logicalScreenClass", "productTypes", "version",
                                                     "contentVersion", "wantsDeviceMotion", "appearanceAware", "requiresLandscapeScaling")}
            out["wallpaper"]["type"] = d.get("type")
            out["wallpaper"]["assetFileName"] = d.get("assetFileName")
            out["wallpaper"]["has_productTypes_key"] = "productTypes" in p
        if b == "com.apple.posterkit.role.identifier":
            out["role"] = z.read(n).decode("utf-8", "replace")
        if b.endswith("titleStyleConfiguration.plist"):
            p = plist_or_none(z.read(n))
            root = archived_root(p) if p else None
            if isinstance(root, dict):
                out["titleStyle"] = {"alternateDateEnabled": root.get("alternateDateEnabled"),
                                     "timeNumberingSystem_is_null": str(root.get("timeNumberingSystem")) in ("UID(0)", "$null"),
                                     "userConfigured": root.get("userConfigured")}
    bundles = {}
    for n in names:
        m = re.search(r"/([^/]+\.ca)/", n)
        if m:
            bundles.setdefault(m.group(1), []).append(n)
    out["bundles"] = {}
    total_dec = 0
    for bname, files in sorted(bundles.items()):
        b = {"clownfish_in_name": "Clownfish" in bname}
        main = [f for f in files if f.endswith("main.caml")]
        if main:
            b["caml"] = scan_caml(z.read(main[0]).decode("utf-8", "replace"))
        imgs = []
        for f in files:
            if "/assets/" in f and not f.endswith("/"):
                ext = f.rsplit(".", 1)[-1].lower()
                size = png_size(z.read(f)) if ext == "png" else (webp_size(z.read(f)) if ext == "webp" else (jpeg_size(z.read(f)) if ext in ("jpg", "jpeg") else None))
                imgs.append({"file": f.rsplit("/", 1)[-1][:28], "ext": ext, "bytes": z.getinfo(f).file_size, "size": size})
                if size:
                    total_dec += size[0] * size[1] * 4
        b["assets"] = imgs
        out["bundles"][bname] = b
    out["decoded_mb"] = round(total_dec / 1e6, 1)
    # tool signature
    blob = b"".join(z.read(n) for n in names if n.endswith("main.caml"))[:2_000_000]
    sig = []
    if b"CAPlayground" in blob:
        sig.append("CAPlayground banner")
    if any(n.endswith("Root_Layer.js") for n in names):
        sig.append("Root_Layer.js (CAPlayground script template)")
    if out.get("wallpaper", {}).get("identifier") == 7400:
        sig.append("stock WWDC 2022 shell (id 7400)")
    if any("Gemini_Generated" in n for n in names):
        sig.append("file name 'Gemini_Generated_Image' (AI-generated art)")
    out["signature"] = sig
    return out


def show(o):
    print("=" * 78)
    print(o["file"])
    if "error" in o:
        print("  ERROR:", o["error"])
        return
    w = o.get("wallpaper", {})
    print(f"  zip {o['zip_bytes']/1e6:.1f} MB, expanded {o['expanded_bytes']/1e6:.1f} MB, decoded images (png/webp/jpeg) {o['decoded_mb']} MB")
    print(f"  type={w.get('type')} id={w.get('identifier')} family={w.get('family')} screenClass={w.get('logicalScreenClass')}")
    print(f"  productTypes={'<no key: all devices>' if not w.get('has_productTypes_key') else w.get('productTypes')}  "
          f"wantsDeviceMotion={w.get('wantsDeviceMotion')}  requiresLandscapeScaling={w.get('requiresLandscapeScaling')}")
    print(f"  versions={o['version_dirs']} hidden_configurableOptions={o['hidden_configurableOptions']} "
          f"runtimeSnapshots={o['runtime_snapshots']} junk={o['junk']} titleStyle={o.get('titleStyle')}")
    print(f"  signature: {o['signature'] or 'none found'}")
    for bn, b in o["bundles"].items():
        c = b.get("caml", {})
        print(f"  [{bn[:60]}]{' CLOWNFISH' if b['clownfish_in_name'] else ''}")
        if c:
            print(f"     layers={c['layers']} {c['layer_types']} images={c['images']} colorLayers={c['gradient_or_color_layers']}")
            print(f"     states={c['states']} setValues={c['state_values']} keyPaths={c['state_keypaths']}")
            print(f"     transitionElems={c['transition_elements']} transitionAnims={c['transition_anims']}")
            print(f"     animations={c['layer_animations']} looping={c['looping']} keyPaths={c['anim_keypaths']} durations={c['anim_durations']}")
            print(f"     emitters={c['emitters']} cells={c['emitter_cells']} blend={c['blend_modes']} filters={c['filters']} "
                  f"parallaxGroups={c['parallax_groups']} propertyGroups={c['property_groups']} frameContents={c['frame_contents_anims']} "
                  f"text={c['text_layers']} video={c['video']} scripts={c['scripts']}")
            print(f"     names: {c['names'][:12]}")
        groups = {}
        for a in b["assets"]:
            if a["ext"] == "js":
                continue
            key = (re.sub(r"[\d_ ()-]+(?=\.|$)", "", a["file"].rsplit(".", 1)[0]) or a["file"], a["ext"])
            g = groups.setdefault(key, {"n": 0, "bytes": 0, "size": a["size"]})
            g["n"] += 1
            g["bytes"] += a["bytes"]
        for (prefix, ext), g in sorted(groups.items(), key=lambda kv: -kv[1]["bytes"])[:14]:
            print(f"     assets {prefix[:30]:<30} {ext:<5} x{g['n']:<4} {g['bytes']/1e3:>8.0f} KB  {g['size']}")
        if len(groups) > 14:
            print(f"     ... {len(groups) - 14} more asset groups")


def main(argv):
    out_json = None
    if argv[:1] == ["--json"]:
        out_json, argv = argv[1], argv[2:]
    if not argv:
        print(__doc__)
        return 2
    results = []
    for p in argv:
        try:
            r = scan(p)
        except Exception as e:      # a damaged reference file must not stop the survey
            r = {"file": p, "error": "%s: %s" % (type(e).__name__, e)}
        results.append(r)
        show(r)
    if out_json:
        with open(out_json, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=1, ensure_ascii=False, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
