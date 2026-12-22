"""Sounds of the ultimates, thrown skills and perks: python Tools/Arms/feats.py"""
from voice import SR, Voice, np
rng = np.random.default_rng(44)


def shape(v, *points):
    v.y *= np.interp(v.t, [p[0] for p in points], [p[1] for p in points]); return v


def dull(v, hz):
    k = 1 - np.exp(-2 * np.pi * hz / SR); y = v.y; o = np.empty(len(y)); a = 0.
    for i in range(len(y)): a += k * (y[i] - a); o[i] = a
    v.y = o; return v


def drops(v, start, stop, count, gain, low=700, high=2400, size=.012):
    for at in rng.uniform(start, stop, count):
        f = rng.uniform(low, high); v.y += gain * rng.uniform(.3, 1) * np.sin(2 * np.pi * (f + 900 * np.maximum(v.t - at, 0) / size * .3) * np.maximum(v.t - at, 0)) * v.env(.001, size, at)
    return v


v = Voice(3.1).air(90, 240, 1, .05, .55, 0, 170).tone(58, 41, .3, .7, .02, .5, [1, .5, .2], wobble=.03).air(2600, 3300, .34, .5, 99, .2).air(500, 380, .3, .12, .9, .1)
dull(shape(drops(v, .35, 2.9, 90, .10), (0, 1), (2.5, .9), (3.1, 0)), 3200).save('Thunder', .10)
v = Voice(2.5).air(170, 260, 1, .42, 1.1, 0, 760).tone(52, 38, .5, .6, .3, .9, [1, .4]).air(1700, 2300, .30, .5, 1.0, .1, 3200).wet('Flow', .5, .4, .1).wet('Flow', .62, .35, .9)
dull(shape(drops(v, .6, 2.3, 36, .07), (0, 1), (1.7, .85), (2.5, 0)), 3400).save('Surge', .11)
v = Voice(3.75); call = np.interp(v.t, [0, .18, .42, .55], [150, 205, 390, 330]); ph = 2 * np.pi * np.cumsum(call * (1 + .012 * np.sin(v.t * 41))) / SR
v.add((np.sin(ph) + .45 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * np.interp(v.t, [0, .08, .42, .62], [0, .8, 1, 0]), .75)
jet = Voice(3.75).air(520, 640, 1, .05, 99, .44, 780).tone(61, 55, .5, .55, .05, 99, [1, .6, .35], .44, .05).air(2300, 2900, .42, .06, 99, .44)
v.y += jet.y * (1 + .22 * np.sin(2 * np.pi * 11 * v.t)); v.wet('Blast', .7, 1, .43)
dull(shape(v, (0, 1), (3.5, 1), (3.75, 0)), 3600).save('Whale', .115)
v = Voice(3.1).air(300, 420, 1, .2, 99, 0, 560).air(1300, 1800, .35, .3, 99).tone(74, 66, .4, .4, .2, 99, [1, .5])
v.y *= .62 + .38 * np.sin(2 * np.pi * np.cumsum(np.interp(v.t, [0, .8, 3.1], [2.2, 4.6, 5.4])) / SR)
dull(shape(drops(v, .3, 2.8, 40, .06, 500, 1500, .02), (0, .5), (.4, 1), (2.8, 1), (3.1, 0)), 3000).save('Spout', .09)
v = Voice(1.25)
for f, at in ((196, 0), (294, .26)): v.tone(f * .94, f, .05, .8, .06, .34, [1, .75, .42, .3, .14, .08], at, .012)
v.air(700, 900, .16, .05, .4).wet('Blast', .7, .4).save('Conch', .10)
v = Voice(1.1).wet('Blast', .85, .7)
for i in range(5): v.tone(620 + 40 * i, 2500 + 130 * i, .16, .34, .01, .13, [1, .2], .09 + .075 * i, .03).air(1800, 4200, .20, .01, .08, .09 + .075 * i)
v.save('Rocket', .085)
v = Voice(3.5).air(210, 260, 1, .1, 99, 0, 320).tone(96, 118, .5, .5, .08, 99, [1, .7, .4, .2], wobble=.04).air(1500, 1700, .22, .1, 99)
v.y *= .55 + .45 * np.abs(np.sin(np.pi * np.cumsum(np.interp(v.t, [0, .5, 3.5], [4, 10, 9])) / SR))
dull(shape(v, (0, 1), (3.25, 1), (3.5, 0)), 2800).save('Whirl', .075)
Voice(.52).air(1500, 900, 1, .012, .11, 0, 4900).tone(1760, 1760, 0, .22, .006, .15, [1, .4, .2], .015).tone(2637, 2637, 0, .14, .006, .18, at=.05).wet('Dive', 1.5, .4, .02).save('Moon', .085)
Voice(.30).tone(230, 640, .06, 1, .002, .075, [1, .35, .15], wobble=.22).tone(105, 60, .03, .55, .001, .04).wet('Plop', 1.1, .35).save('Boing', .09)
Voice(.20).wet('Plop', .8, 1).tone(1900, 700, .012, .4, .0006, .014, [1, .4]).tone(160, 90, .02, .5, .001, .035).save('Stick', .09)
Voice(.085).tone(1865, 1865, 0, 1, .002, .028, [1, .3, .12]).save('Beep', .06)
v = Voice(1.35).air(4600, 1500, 1, .012, .34).tone(230, 90, .05, .4, .002, .07).wet('Dive', .7, .35, .05)
dull(drops(v, .15, 1.1, 16, .05, 400, 900, .03), 4200).save('Mist', .075)
Voice(.22).tone(520, 330, .02, .9, .0008, .05, [1, .5, .5, .1]).tone(1240, 1210, .02, .3, .0006, .06, [1, .5]).wet('Blast', 1.4, .5).air(2400, 900, .3, .001, .03).save('Guard', .095)
Voice(.32).air(480, 520, 1, .05, .10, 0, 1750).wet('Dive', 1.2, .4, .03).tone(150, 95, .05, .3, .01, .06).save('Roll', .075)
v = Voice(1.25).tone(108, 38, .05, 1, .001, .16, [1, .4]).air(1500, 260, .8, .002, .13).wet('Blast', .8, .6)
for at in rng.uniform(.13, 1.05, 46): v.y += .20 * rng.uniform(.3, 1) * (1.2 - at) * rng.normal(size=len(v.t)) * v.env(.0005, .006, at)
dull(v, 5200).save('Firework', .12)
v = Voice(.95).wet('Blast', .8, .8).air(500, 3200, .4, .16, .12)
for i, f in enumerate((523, 659, 784, 1047, 1319)): v.tone(f, f, 0, .42, .004, .16 + .03 * i, [1, .45, .22, .1], .05 * i)
v.save('Cast', .10)
