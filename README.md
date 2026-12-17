# A possible planet orbiting two stars

Every 27.93 days or so, the light from **CM Draconis** appears to dip twice. The time between dips changes. If a planet passes in front of both red dwarfs, the second star can move toward the planet or away from it during the first crossing.

We used 13 pairs of dips to reconstruct a possible orbit. Before opening a separate set of NASA TESS observations, we [saved a prediction][forecast]. The object would cross one star, then the other **8 hours and 38 minutes later**. TESS recorded less light in both windows.

**One earlier observation is hard to reconcile with that orbit.** The signal is unconfirmed. If the planet interpretation holds, the model gives a radius of roughly 1.55 Earth radii.

![Model of the two stars at transit and actual TESS measurements. The first window averages 0.128% dimmer and the second 0.101% dimmer.](figures/crossings.png)

[Read the three-page report](analysis/CM-Draconis-review.pdf) · [Reconstruct the forecast](analysis/README.md) · [Inspect the measurements](analysis/cmreviewdata.csv) · [Review the original search][guide]

## What TESS saw

TESS measures the combined light of both stars. The orange disks above illustrate the model at each predicted crossing. The gray dots are individual measurements after removing a local brightness trend. The white dots average ten minutes at a time. The teal curves show the prediction, with no adjustment to line up the dips.

| September 2022 · Sector 56 | Predicted mean loss | Measured mean loss | Two-minute samples |
| --- | ---: | ---: | ---: |
| Crossing of star 2 | 0.155% | 0.128% | 21 |
| Crossing of star 1 | 0.159% | 0.101% | 26 |

We averaged only the times when the model predicted a loss above 0.08%. Both dips were shallower than predicted. In a [separate check of the detector pixels](analysis/cmreviewraw.csv), the pair showed the strongest dimming among 17 dates when the stars were in similar positions. Removing the pixel with the strongest stellar eclipse signal left the pair in first place. This checks whether one pixel drove the result. It uses the same light, so it adds no independent sighting.

## The crossing we can't explain

TESS also observed CM Draconis in 2020. We left those Sector 26 observations out of six orbit fits and asked what each would predict. All six expected two crossings. The measurements favored neither.

A [catalog of stellar flares][flares] gives us a possible explanation for the later one. A flare brightened the system just as a crossing should have dimmed it. We repeated the comparison after excluding different amounts of time around the flare peak.

![Six orbit fits favor no transit for both crossings. Excluding 20 minutes either side of the flare still favors no transit. Excluding 40 minutes reverses the later result.](figures/miss.png)

Removing 40 minutes on either side changes the answer for the later crossing, but leaves only six to eight measurements where the predicted dip was strongest. **The earlier, hours-long crossing remains unexplained.** No cataloged flare peaks in that window. The six fits share observations and are variations of the same test.

## Could the nearby white dwarf be responsible?

We [checked the earlier TEP survey, screened for flares and separated the light of nearby stars](analysis/checks/README.md). Four complete pairs survived the spike and coverage checks. In three, the strongest paired dimming at the red dwarfs fell on the predicted date. In Sector 84 the white dwarf ranked first instead. Stellar activity remains a possible explanation.

## What would settle it?

An observation from another telescope covering both predicted crossings would be especially useful. A reviewer could also test whether starspots or other activity on these rapidly orbiting stars reproduce the timing. The [full investigation][review] includes alternative explanations, timing controls and a [correction to the original direction labels][correction]. We have no reliable probability that this is a planet.

Please [open an issue](https://github.com/Krishiv-Thakuria/CM-Draconis/issues) with an independent measurement, a prior report or a problem with the reconstruction.

---

NASA TESS observations of TIC 199574208 via [MAST](https://archive.stsci.edu/missions-and-data/tess). Flare times from [Seli et al. (2024)][flares]. Krishiv Thakuria analyzed the public observations with assistance from OpenAI Codex.

[flares]: https://doi.org/10.5281/zenodo.14179313
[forecast]: https://github.com/Krishiv-Thakuria/wonder/blob/04f898b725f1dad7ae17e217b8854ad124d0023e/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/cmforecast.csv
[guide]: https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMGUIDE.md
[review]: https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMREVIEW.md
[correction]: https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMORIENTATION.md
