"""Writes Tools/UI/covers.json: the posed shots behind the mode covers. Camera and actors are placed relative to a spot and a heading.
python Tools/UI/stage.py [draft]   draft = quarter size"""
import json, math, sys

def look(body=0, hair=0, clothes=0, hat=0, phones=0, glasses=0, fry=0, finish=0, sub=0, tone=0):
    return 128 + body % 3 + 1749600 * (body // 3) + 3 * hair + 15 * clothes + 75 * hat + 225 * phones + 675 * glasses + 2025 * fry + 4050 * finish + 32400 * sub + 194400 * tone

def shot(name, size, eye, heading, tilt, lens, cast, ink=(), roll=0, settle=1.5, map=0, island=-1, palette=0, buddy=None, bturn=0):
    """heading: degrees the camera looks along (0 = +z). Actors: (right, up, ahead, turn, pitch, kit, look, team, shoot, mx, mz, extra); turn 0 faces the camera."""
    h = math.radians(heading); f = (math.sin(h), math.cos(h)); r = (math.cos(h), -math.sin(h))
    at = lambda a, u, d: (round(eye[0] + r[0] * a + f[0] * d, 3), u, round(eye[2] + r[1] * a + f[1] * d, 3))
    t = {"name": name, "map": map, "island": island, "width": size[0], "height": size[1], "palette": palette, "lens": lens, "roll": roll, "settle": settle,
         "ex": eye[0], "ey": eye[1], "ez": eye[2], "ax": eye[0] + f[0] * 10, "ay": eye[1] + 10 * math.tan(math.radians(tilt)), "az": eye[2] + f[1] * 10, "cast": [], "ink": []}
    for (a, u, d, turn, pitch, kit, code, team, shoot, mx, mz), extra in cast:
        x, y, z = at(a, u, d)
        t["cast"].append({"x": x, "y": y, "z": z, "yaw": (heading + 180 + turn) % 360, "pitch": pitch, "kit": kit, "look": code, "team": team, "shoot": shoot, "mx": mx, "mz": mz, **extra})
    for a, d, s, team in ink:
        x, y, z = at(a, 9, d); t["ink"].append({"x": x, "y": y, "z": z, "dx": 0, "dy": -1, "dz": 0, "size": s, "team": team})
    t["bturn"] = bturn
    if buddy: t["bx"], t["by"], t["bz"] = at(*buddy)
    return t

def actor(a, d, turn=0, pitch=0, kit=0, code=None, team=1, shoot=False, up=.05, mx=0, mz=0, **extra):
    return (a, up, d, turn, pitch, kit, look() if code is None else code, team, shoot, mx, mz), extra

BIG, WIDE = (3216, 1422), (3072, 1920)
takes = [
    shot("match", BIG, (15, .62, -19.5), -40, 10, 36,
         [actor(.40, 2.35, 24, 4, 0, look(3), shoot=True), actor(-1.08, 3.2, -24, 0, 4, look(0), shoot=True), actor(1.95, 3.5, 34, 0, 5, look(2, 0, 1)),
          actor(-3.05, 5.4, -20, 0, 7, look(1, 1, 2), team=2)],
         [(0, 3, 2.6, 1), (-1.5, 4, 2, 1), (1.8, 4.5, 2.2, 1), (3.5, 7, 2, 2), (-3, 8, 2.4, 2), (.8, 6, 1.6, 1)], roll=-6, settle=2.2),
    shot("campaign", BIG, (3.4, .75, -7), -28, 9, 38,
         [actor(-.72, 2.35, -30, 2, 0, look(1))], [(-.7, 2.6, 1.6, 1), (1, 4, 2, 1), (-2, 5, 2, 1)], roll=4, island=5, buddy=(.62, .62, 2.6)),
    shot("shore", WIDE, (1.5, 1.05, -4.5), 0, 4, 44,
         [actor(.55, 2.7, 16, 0, 0, look(3), cheer=True), actor(1.95, 3.8, 26, 0, 0, look(2), cheer=True)], [], island=0, buddy=(-.7, .55, 2.5)),
]
if "draft" in sys.argv:
    for t in takes: t["width"] //= 2; t["height"] //= 2
json.dump({"takes": takes}, open("Tools/UI/covers.json", "w"), indent=1)
