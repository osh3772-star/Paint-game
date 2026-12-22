"""Shot sounds of the hand tools: python Tools/Arms/sound.py
Wet layers are the game's own water recordings in FlowFX, the voice of each tool is synthesised."""
from voice import SR, Voice, np

brass = [1, .8, .62, .5, .3, .2, .1]
Voice(.17).tone(233, 185, .03, 1, .006, .05, [.7, 1, .9, .5, .4, .2], wobble=.02).tone(117, 92, .03, .5, .006, .06, [1, .5]).wet('Blast', 1.5, .7).save('Foghorn', .085)
Voice(.27).air(700, 1900, 1, .004, .045).wet('Dive', 1.35, 1, .012).tone(170, 70, .05, .4, .002, .05).save('Flick', .10)
Voice(.17).wet('Flow', .85, 1).tone(92, 74, .05, .45, .02, .06).wet('Plop', .7, .35, .05).save('Rolling', .05)
Voice(.32).tone(2600, 250, .05, .9, .001, .075, [1, .25, .3]).tone(3900, 380, .045, .35, .001, .05).wet('Blast', 1.25, .8).tone(1568, 1568, 0, .16, .002, .09, [1, 0, .3], .05).save('Prism', .115)
v = Voice(.42).air(380, 800, .7, .012, .10).wet('Dive', .82, 1, .012).wet('Blast', .9, .45, .05).tone(210, 95, .04, .35, .002, .06)
for f in (1870, 2790, 4260): v.tone(f, f, 0, .10, .001, .05, at=.012)
v.save('Pail', .11)
Voice(.11).tone(250, 88, .018, 1, .001, .032, [1, .25]).air(3800, 5000, .32, .002, .014, .038).wet('Spray', 1.2, .5).save('Drum', .075)
v = Voice(.38).tone(330, 140, .03, .5, .001, .04, [1, .6, .4]).wet('Spray', .9, .45)
for i, f in enumerate((392, 494, 587)): v.tone(f, f, 0, .62, .008, .085, brass, .018 * i + .004, .006)
v.save('Fanfare', .10)
Voice(.25).tone(190, 62, .035, 1, .003, .055, [1, .4]).air(900, 260, .7, .006, .06).wet('Blast', 1.1, .7).save('Parasol', .115)
Voice(.09).tone(480, 1250, .035, 1, .001, .022, [1, .2]).air(3200, 5000, .35, .001, .02, .012).wet('Spray', 1.35, .7).save('Citrus', .07)
Voice(.18).air(900, 2300, .9, .005, .045).wet('Flow', 1.5, .8, .01).wet('Plop', 1.1, .3, .05).save('Brush', .075)
Voice(.27).air(1900, 1100, 1, .006, .055, 0, 4400).tone(2637, 2637, 0, .16, .004, .08, [1, .5], .03).wet('Dive', 1.6, .5, .05).save('Blade', .095)
Voice(.12).wet('Spray', 1.05, 1, -.0055).tone(620, 165, .014, .75, .0008, .020, [1, .3]).air(3000, 4600, .22, .001, .016).save('Coral', .075)
Voice(.30).tone(128, 43, .03, 1, .0015, .07, [1, .35]).wet('Blast', .95, .75).wet('Plop', .62, .5, .015).air(420, 160, .4, .003, .06).save('Slam', .125)
Voice(.045).tone(2350, 2100, .01, .55, .0004, .005, [1, 0, .4]).tone(520, 360, .008, 1, .0006, .009, [1, .3]).save('Tick', .05)
v = Voice(.44); f = np.interp(v.t, [0, .44], [26, 74]); grip = (np.cumsum(f) / SR) % 1; pull = np.exp(-grip * 7) * np.sin(2 * np.pi * np.cumsum(np.interp(v.t, [0, .44], [520, 830])) / SR)
v.add(pull * np.interp(v.t, [0, .05, .3, .44], [.3, 1, .8, 0]), 1).air(900, 1500, .12, .08, .2).save('Creak', .035)
