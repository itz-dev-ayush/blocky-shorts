"""v2 lively cut: 41 shots at 720x1280"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
import re
NORM=[re.sub(r"[^a-z0-9]","",w["w"].lower()) for w in W]
def AT(phrase, nth=0):
    p=[re.sub(r"[^a-z0-9]","",x.lower()) for x in phrase.split()]; hits=[i for i in range(len(NORM)-len(p)+1) if NORM[i:i+len(p)]==p]
    return hits[nth]
shots = []

# ---------------------------------------------------------------- scenes
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
FOG = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0026},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}}
DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.0}, "key": {"color": "#ffc4a4", "intensity": 2.2, "from": [0.4, 0.5, 0.8], "shadow": True}}}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.36, "radius": 0.8, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}
NIGHT_L = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#9a6a60", "ground": "#3a2018", "intensity": 1.5}, "key": {"color": "#ffe8dc", "intensity": 2.8, "from": [0.35, 0.6, 0.8], "shadow": True}}}
KITCH_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
RAIN_L = {"lights": {"hemi": {"sky": "#9aa0a8", "ground": "#4a4e54", "intensity": 1.1}, "key": {"color": "#c8ccd2", "intensity": 1.4, "from": [0.4, 0.55, 0.65], "shadow": True}}}
SCENES = {
    "street":  dict(set="fireStreet", setParams={}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 44}),
    "streetD": dict(set="fireStreet", setParams={"houses": {"lit": 0.4}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -8], "extent": 44}),
    "kitchen": dict(set="kitchen", setParams={}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "plaza":   dict(set="tabletPlaza", setParams={}, look="DAY_COOL", lookOverrides={"sky": BLUE_SKY, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 1.0}, "key": {"color": "#fff0d8", "intensity": 2.8, "from": [0.5, 0.62, 0.62], "shadow": True}}}, shadow={"focus": [0, 0, -4], "extent": 30}),
    "plazaN":  dict(set="tabletPlaza", setParams={}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -4], "extent": 30}),
    "field":   dict(set="nightField", setParams={}, look="RAIN_OVERCAST", lookOverrides=RAIN_L, shadow={"focus": [0, 0, -10], "extent": 50}),
}

# ---------------------------------------------------------------- helpers (copied from long-story-example.py)
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan"}
HELD = lambda clip: (clip, -990)

def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, pan=None, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.05) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += 0.9 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = []
    if whip: keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else: keys += [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    if out:
        keys += [{"u": 0.9, "pos": p1, "target": t1, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t1[0] + out, t1[1], t1[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, push=0.0, shake=None):
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
RAIN = lambda c=(0, 13, -10), n=2600: {"type": "rain", "count": n, "box": [44, 30, 34], "centre": list(c)}
STEAM = lambda pos, n=14, size=7, color="#e6e2de", op=0.35: {"type": "steam", "pos": list(pos), "count": n, "spread": 8, "rise": 9, "size": size, "color": color, "opacity": op}

# our own small helper: a glowing hand-light (the story's central image - not in the template)
def GLOW(x, y, z, color="#ffd34d", glow=2.4, size=0.34):
    return dict(shape="cyl", pos=[x, y, z], size=[size, size * 0.55], color=color, glow=glow)
def CASSEROLE(x, y, z): return [dict(shape="box", pos=[x, y + 0.3, z], size=[1.9, 0.6, 1.3], color="#b0401e"), dict(shape="box", pos=[x, y + 0.64, z], size=[1.7, 0.12, 1.1], color="#e8b040")]
def TOWN(seed=1, cheer=0.0, mood="calm", walk=0.4):
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True)
    return [crowd([-10, -70, 12, -14], 20, "water", 0, cheer, seed, **w), crowd([-10, -70, 12, -14], 16, "fire", 0, cheer, seed + 7, **w)]

def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, **over):
    vfx = list(vfx)
    for i, a in enumerate(actors):
        if a.get('talk') is False: del a['talk']
        elif 'talk' not in a and i == 0 and a['faces'][0]['v'] in TALKERS: a['talk'] = True
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = vfx
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    shots.append(s)

GOLD, WHITE = "#ffd34d", "#f2f5ff"

# ---- v2 look: orange sunset -> midnight navy, streetlight yellow
ORANGE_SKY = {"top": "#5b4a9a", "horizon": "#ff9a52", "gradientHeight": 0.6, "haze": "#ffc27a", "hazeHeight": 0.08, "cloudLight": "#ffd9a0", "cloudDark": "#9a5a7a", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4}
SUN_L = {"sky": ORANGE_SKY, "post": {"toneMapping": "none", "exposure": 1.05, "bloom": {"strength": 0.45, "radius": 0.8, "threshold": 0.88}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.18, "contrast": 1.08, "lift": [0, 0, 0.01], "gain": [1.08, 0.97, 0.86], "gamma": 1, "vignette": 0.12}},
         "lights": {"hemi": {"sky": "#ffb48a", "ground": "#5a3a3a", "intensity": 1.1}, "key": {"color": "#ff9a4a", "intensity": 3.0, "from": [0.7, 0.28, 0.5], "shadow": True}}}
NAVY_SKY = {"top": "#050a24", "horizon": "#1f2f6a", "gradientHeight": 0.6, "haze": "#2a3c80", "hazeHeight": 0.06, "cloudLight": "#3a4a8a", "cloudDark": "#0a1030", "cloudCover": 0.3, "cloudScale": 1.2, "cloudSeed": 7}
NAVY_L = {"sky": NAVY_SKY, "post": {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.4, "radius": 0.8, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.1, "contrast": 1.12, "lift": [0, 0.01, 0.04], "gain": [0.92, 0.98, 1.15], "gamma": 1, "vignette": 0.25}},
          "lights": {"hemi": {"sky": "#4a64c0", "ground": "#10142e", "intensity": 1.15}, "key": {"color": "#ffd070", "intensity": 2.4, "from": [-0.4, 0.5, 0.7], "shadow": True}}}
SCENES["street"] = dict(set="fireStreet", setParams={}, look="DUSK_MAGENTA", lookOverrides=SUN_L, shadow={"focus": [0, 0, -8], "extent": 44})
SCENES["plaza"] = dict(set="tabletPlaza", setParams={}, look="DUSK_MAGENTA", lookOverrides=SUN_L, shadow={"focus": [0, 0, -4], "extent": 30})
SCENES["plazaN"] = dict(set="tabletPlaza", setParams={}, look="NIGHT_EMBER", lookOverrides=NAVY_L, shadow={"focus": [0, 0, -4], "extent": 30})
SCENES["streetN"] = dict(set="fireStreet", setParams={"houses": {"lit": 0.9}}, look="NIGHT_EMBER", lookOverrides=NAVY_L, shadow={"focus": [0, 0, -8], "extent": 44})
LAMP = lambda x, z: props(dict(shape="cyl", pos=[x, 6.2, z], size=[0.5, 0.3], color="#ffd070", glow=3.0))

def Z(target, frm, to, ease="easeOutCubic", roll=0, fov=47, shake=None, tto=None):
    """snap/creep zoom: camera goes frm -> to over the shot, optional Dutch roll"""
    c = {"fov": fov, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": list(to), "target": list(tto or target), "ease": ease}]}
    if roll: c["roll"] = roll
    if shake: c["shake"] = shake
    return c
def R(c, roll):
    c["roll"] = roll; return c
def T(id, phrase, scene, actors, camera, nth=0, **kw): S(id, AT(phrase, nth), scene, actors, camera, **kw)


HG = lambda w0, color=GOLD, hand="both", power=2.4, w1=None, scale=1: [{"hand": hand, "color": color, "power": power, "word0": w0, **({"word1": w1} if w1 is not None else {}), **({"scale": scale} if scale != 1 else {})}]
HO = lambda item, hand="R", w0=0, w1=None, color=None: {"hand": hand, "item": item, "word0": w0, **({"word1": w1} if w1 is not None else {}), **({"color": color} if color else {})}
W_ = AT  # alias



OFFICE = props(dict(shape="box", pos=[-2.4, 1.3, -4.0], size=[3.0, 1.3, 1.4], color="#6a4a2a"), dict(shape="box", pos=[-3.0, 4.6, -7.2], size=[2.0, 2.6, 0.12], color="#f2ead0"), dict(shape="box", pos=[2.6, 4.2, -7.0], size=[2.6, 3.8, 0.12], color="#b6e6ff", glow=1.0))
BELL = lambda x, z: props(dict(shape="box", pos=[x, 2.2, z], size=[0.5, 4.4, 0.5], color="#4a3320"), dict(shape="cyl", pos=[x, 4.9, z], size=[1.0, 1.3], color="#ffd34d", glow=1.6))
DOOR = lambda x, z, c="#8a3a2a": props(dict(shape="box", pos=[x, 3.0, z], size=[2.6, 6.0, 0.3], color=c), dict(shape="cyl", pos=[x + 0.9, 3.0, z + 0.25], size=[0.22, 0.2], color="#ffd34d", glow=0.8), dict(shape="box", pos=[x, 4.6, z + 0.2], size=[1.0, 1.0, 0.1], color="#9ad0e8"))
LOCKS = lambda x, z: props(*[dict(shape="box", pos=[x - 0.7, y, z + 0.25], size=[0.7, 0.3, 0.15], color="#c0c0c8", glow=0.3) for y in (2.0, 3.0, 4.0)])
ROPE = lambda x, z: props(dict(shape="box", pos=[x, 4.0, z], size=[0.12, 3.4, 0.12], color="#d8c9a0"))
WIN = lambda x, z: props(dict(shape="box", pos=[x, 4.4, z], size=[3.0, 2.6, 0.2], color="#b6e6ff", glow=0.5), dict(shape="box", pos=[x - 1.1, 4.4, z + 0.2], size=[1.0, 2.6, 0.12], color="#2f4a9e"), dict(shape="box", pos=[x + 1.1, 4.4, z + 0.2], size=[1.0, 2.6, 0.12], color="#2f4a9e"))
RUN = lambda seed: [crowd([-10, -70, 12, -14], 20, "water", 0, 0.0, seed, mood="worried", walk=1.0, walkDir=90, bothWays=True, speed=0.42, run=True), crowd([-10, -70, 12, -14], 16, "fire", 0, 0.0, seed + 7, mood="worried", walk=1.0, walkDir=90, bothWays=True, speed=0.42, run=True)]
QUIET = lambda seed: [crowd([-10, -70, 12, -14], 10, "water", 0, 0.0, seed, mood="calm", walk=0.5, walkDir=90, bothWays=True)]
T("town", "In this town", "streetN", [A("kidA", 0, -8, 12, "bigHappy", clips=[("wave", AT("In this town"))]), A("girlA", -4, -10, -20, "dotSmile"), A("dad", 7, -9, -30, "bigHappy")], Z([0, 4.2, -8], [7, 8, 22], [2.5, 5, 6]), crowds=QUIET(1), vfx=[LAMP(-5, -6)], sound="whoosh")
T("bell1", "the bell", "streetN", [A("kidA", -3, -8, 30, "worried", look=[0.3, 0])], Z([0, 4.4, -8], [3, 5, 6], [0.5, 4.6, -3.5]), vfx=[BELL(0, -9)], sound="hit")
T("twice", "rings twice", "streetN", [A("kidA", 0, -8, 12, "scream", clips=[("runLeaning", AT("rings twice"))])], R(Z([0, 3.8, -8], [3, 4.6, 3], [1.2, 3.9, -2.5]), -7), crowds=RUN(2), vfx=[BELL(2.5, -10)], sound="whoosh")
T("nobody", "nobody leaves", "streetN", [A("girlA", -1.5, -8, 10, "nervous", clips=[("clasp", AT("nobody leaves"))])], med(-1.5, -8, side=3, push=0.2, ty=3.9), vfx=[DOOR(1.8, -10.2)])
T("rule", "Everyone knows", "streetN", [A("kidA", 0, -8, 8, "worried", clips=[("showHands", AT("Everyone knows"))])], Z([0, 3.8, -8], [3, 4.6, 3], [1.2, 3.9, -2.5], roll=-5), crowds=QUIET(3), sound="hit")
T("mom", "Mom learned", "kitchen", [A("mom", 2.0, -5, -14, "angryTalk", clips=[("pointUp", AT("Mom learned"))]), A("kidA", -1.8, -5, 14, "worried")], R(med(0, -5, side=-3, dist=12, push=0.2, ty=3.7), 5))
T("dad", "Dad locks", "kitchen", [A("dad", 1.0, -5, -10, "nervous", clips=[("reachForward", AT("Dad locks"))]), A("mom", -2.4, -5, 14, "worried")], Z([1.0, 3.9, -5], [6, 4.8, 4], [3.2, 4.2, -0.5], roll=-5), vfx=[DOOR(0.6, -7.2), LOCKS(0.6, -7.2)], sound="hit")
T("ollie", "But Ollie", "streetN", [A("coach", 0, -8, 12, "bigHappy", clips=[("wave", AT("But Ollie"))], look=[0, 0.05])], R(med(0, -8, side=3, push=0.2, ty=3.9), -6), vfx=[BELL(-4, -12)])
T("belr", "The bell rang", "streetN", [A("coach", 0, -8, 8, "hollowShock")], Z([0, 3.4, -8], [0.4, 3.8, -2], [0.2, 3.5, -5.2], ease="easeInQuart"), vfx=[BELL(2.0, -10)], sound="hit", )
T("windows", "Every window", "streetN", [A("kidB", 4, -11, 25, "hollowShock", clips=[("runLeaning", AT("Every window"))]), A("girlA", -4, -10, -20, "scream", clips=[("runLeaning", AT("Every window"))]), A("coach", 0, -8, 0, "hollowShock")], Z([0, 4.4, -9], [10, 7, 22], [3, 5, 8], ease="linear"), crowds=RUN(4))
T("shut", "slammed shut", "streetN", [], Z([0, 4.0, -9], [3, 4.6, 6], [0.5, 4.2, -0.5], shake=IMPACT()), vfx=[WIN(-1.8, -11), WIN(1.8, -11)], sound="hit")
T("sheriff", "The sheriff said", "kitchen", [A("mayor", 0, -5.2, 10, "worried", clips=[("pointUp", AT("The sheriff said"))])], close(0, -5.2, push=0.15, ty=3.9), vfx=[OFFICE])
T("save", "save him", "kitchen", [A("mayor", 0, -5.2, 10, "sad" if False else "worried", clips=[("clasp", AT("save him"))])], R(med(0, -5.2, side=-3, push=0.2, ty=3.8), 5), vfx=[OFFICE])
T("ran", "Ollie ran", "streetN", [A("coach", 0, -8, 12, "scream", clips=[("runLeaning", AT("Ollie ran"))])], R(close(0, -8, push=0.2, ty=3.9), 7))
T("knock", "Nobody opened", "streetN", [A("coach", 0, -8, 12, "scream", clips=[("shakeHands", AT("Nobody opened"))])], med(0, -8, side=3, push=0.2, ty=3.9), vfx=[DOOR(0.2, -10.2)], sound="hit")
T("kid", "The kid wanted", "kitchen", [A("kidA", -1.5, -5, 12, "worried", clips=[("reachForward", AT("The kid wanted"))])], med(-1.5, -5, side=3, push=0.2, ty=3.7), vfx=[WIN(-1.5, -7.5)])
T("mom2", "Mom said", "kitchen", [A("mom", 1.5, -5, -12, "angryFrown", clips=[("shrugOut", AT("Mom said"))]), A("kidA", -2, -5, 14, "nervous")], R(med(0, -5, side=-3, push=0.15, ty=3.7), 5), sound="hit")
T("mir", "The bell never", "kitchen", [A("mayor", 0.0, -5.2, 10, "smug"), A("mayor", 2.6, -6.6, 190, "smug", clips=[("wave", AT("The bell never"))])], Z([1.3, 3.8, -5.6], [4, 4.4, 4], [1.8, 3.9, 0.5], roll=-5), vfx=[OFFICE], sound="hit")
T("ring", "rings it", "kitchen", [A("mayor", 0, -5.2, 10, "laugh", clips=[("reachForward", AT("rings it"))])], R(close(0, -5.2, push=0.2, ty=3.9), -6), vfx=[OFFICE, BELL(-2.2, -6), ROPE(-1.2, -6)], sound="hit")

def variant(cam):
    c = json.loads(json.dumps(cam)); 
    for k in c["keys"]:
        t = k["target"]; p = k["pos"]
        k["pos"] = [t[0] - (p[0] - t[0]) * 0.9, p[1] + 0.25, t[2] + (p[2] - t[2]) * 0.72]
    c["roll"] = -(cam.get("roll") or 5) if abs(cam.get("roll") or 0) >= 1 else 5
    c.pop("shake", None)
    return c
out = []
for i, s in enumerate(shots):
    out.append(s)
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) >= 42 and nxt - s["cue"] >= 4 and s["actors"]:
        b = json.loads(json.dumps(s)); b["id"] = s["id"] + "b"; b["cue"] = s["cue"] + (nxt - s["cue"]) // 2
        b["camera"] = variant(s["camera"]); b.pop("sound", None)
        for a in b["actors"]: a["faces"] = [f for f in a["faces"] if "word" not in f or f["word"] < b["cue"]]
        out.append(b)
shots[:] = out
for n, s in enumerate(shots): s["id"] = f"{n+1:02d}_" + s["id"].split("_", 1)[1]

for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
story = {"audio": "audio/bell_town.wav", "width": 720, "height": 1280, "names": ["Ollie", "Sheriff"], "sfx": [], "endHoldFrames": 20, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots; words {len(W)}; length {W[-1]['end']:.1f}s")
