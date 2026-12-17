#!/usr/bin/env python3
"""Scanne le dossier media/ et genere media.js (photos + videos)."""
import json, re, pathlib
NEWEST_FIRST = False   # True = les derniers fichiers ajoutes apparaissent en premier
root = pathlib.Path(__file__).parent
IMG = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif"}
VID = {".mp4", ".webm", ".mov", ".m4v"}
try: caps = json.loads((root / "captions.json").read_text("utf-8"))
except Exception: caps = {}
files = [p for p in (root / "media").rglob("*") if p.is_file()]
prof = next((p for p in files if p.stem.lower() in {'profil','profile'} and p.suffix.lower() in IMG), None)
files = [p for p in files if p != prof]
vids = [p for p in files if p.suffix.lower() in VID]
vstems = {v.stem for v in vids}
def is_poster(p):
    return p.suffix.lower() in IMG and (re.match(r"(poster|affiche)", p.stem, re.I)
        or re.search(r"[-_]poster$", p.stem, re.I) or p.stem in vstems)
posters = [p for p in files if is_poster(p)]
photos = [p for p in files if p.suffix.lower() in IMG and not is_poster(p)]
rel = lambda p: p.relative_to(root).as_posix()
nat = lambda p: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]
order = (lambda L: sorted(L, key=lambda p: -p.stat().st_mtime)) if NEWEST_FIRST else (lambda L: sorted(L, key=nat))
def caption(p):
    c = caps.get(p.name)
    if isinstance(c, str): return {"fr": c, "en": c, "it": c}
    if isinstance(c, dict):
        f = c.get("fr", c.get("en", "")); e = c.get("en", f)
        return {"fr": f, "en": e, "it": c.get("it", e)}
    if re.fullmatch(r"(photo|img|image|video|vid|dsc)?[-_ ]?\d*", p.stem, re.I): return {"fr": "", "en": "", "it": ""}
    n = re.sub(r"[-_]+", " ", p.stem).strip().capitalize()
    return {"fr": n, "en": n, "it": n}
def poster_for(v):
    c = {v.stem, v.stem + "-poster", v.stem + "_poster", v.stem.replace("video", "poster")}
    return next((rel(p) for p in posters if p.stem in c), "")
items = [{"type": "photo", "src": rel(p), **caption(p)} for p in order(photos)]
items += [{"type": "video", "src": rel(v), "poster": poster_for(v), **caption(v)} for v in order(vids)]
(root / "media.js").write_text("window.PROFILE = " + json.dumps(rel(prof) if prof else "") + ";\nwindow.MEDIA = " + json.dumps(items, ensure_ascii=False, indent=1) + ";\n", "utf-8")
print(f"OK : {len(photos)} photos, {len(vids)} videos, profil: {'oui' if prof else 'non'} -> media.js")
