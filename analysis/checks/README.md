# Could earlier surveys, flares or the white dwarf explain the signal?

**Three visits still show a pair of dips near the red dwarfs after both checks. A fourth is ambiguous.** These are retrospective tests of the same TESS observations. They cannot establish that a planet exists or that the pattern is new.

## What the earlier surveys could detect

The [TEP team's 1999 study](https://research.iac.es/proyecto/tep/papers1999/tdapaper_html/apjpaper99final.html) covered 1,014 hours across 1994–1998. It searched periods including 28 days. It reported about 90% detection probability for coplanar transiting planets **significantly larger than three Earth radii** over the studied periods. The unit was radius. The paper describes the difficulty of detecting even two-Earth-radius planets and used a 2.5-Earth-radius model for its full scan. [Later observations](https://research.iac.es/proyecto/tep/) followed up individual candidates.

Our conditional estimate is 1.55 Earth radii. At equal geometry that blocks about 38% as much area as a 2.5-Earth-radius planet. The measured light loss in Sector 56 is around 0.1%, compared with TEP's reported 0.2–0.7% precision per point. Multiple observations improve sensitivity. We have not injected the proposed orbit into the TEP data, so we cannot say exactly how often TEP would have missed it. The 1999 result alone does not exclude it.

## Which object lost light?

[Martin et al.](https://academic.oup.com/mnras/article/528/1/963/7513778) discuss the white dwarf WD 1633+572, roughly 26 arcseconds away. Its light blends with the binary in TESS. We tested whether the dimming could be coming from that location. This is a test of light contamination. It does not model long-term orbital perturbations by the white dwarf.

![Light losses assigned to each source, showing the exception in Sector 84](sources.png)

For each of 16 windows in eight visits we used the known stellar eclipses to measure how TESS spreads the binary's light across the detector. We moved this image to the positions of the two neighbors using [Gaia DR3 coordinates and proper motions](gaia.csv). We fitted all three sources and a uniform background simultaneously, allowing each source to brighten or dim. Each pixel's local trend and the telescope pointing enter the initial difference measurement. The two windows per row follow the stored slot order, which need not be chronological. Losses are parts per million of the total light within the extraction, not percentages of the white dwarf's own flux.

The mean loss was **1,297 ppm at the binary and 17 ppm at the white dwarf**. Switching from linear to cubic interpolation gave 1,283 and 18 ppm. For comparison, averaging eight randomly chosen complete pairs from other dates at the same binary phases gave a central 95% range of −517 to 924 ppm for the binary and −149 to 163 ppm for the white dwarf. These are descriptive controls, not confidence intervals. A shifted image is only an approximation of how TESS records a neighbor of a different color and position.

A separate [comparison of one source at a time](sources.csv) on the 14 original 2024 windows favored the binary over the white dwarf in 12. The exceptions were slot 1 in Sectors 76 and 84. Removing the brightest binary pixel also gave 12 of 14. The windows share data with the simultaneous fits.

## What happens if we discard possible flares?

We tested the two Sector 56 predictions and seven pairs from the original 2024 test set. We kept the timing fixed. At each window we estimated a straight baseline through the median brightness on either side, excluding stellar eclipses and a ten-minute buffer. One of 16 windows lacked enough usable coverage. We then rejected the **entire** four-hour window if one point rose above five times the local scatter or two consecutive points averaged above three times that scatter. We estimated scatter from successive differences outside the crossing. This screen detects spikes, including noise, and can miss slow activity.

Twelve windows survived, all with lower mean and median light inside. Four complete pairs remained. Requiring both windows to pass and ranking each date by its shallower loss prevents one deep dip from carrying a pair. Comparison dates shift both windows by whole 1.268390011-day binary orbits within each sector. We applied the same cuts to the comparison dates.

| Sector | Dates including prediction | Combined light rank | Binary rank after separating sources | White dwarf rank |
|---|---:|---:|---:|---:|
| 78 | 6 | 1 | 1 | 5 |
| 79 | 12 | 1 | 1 | 9 |
| 82 | 14 | 1 | 1 | 8 |
| 84 | 8 | 1 | 3 | 1 |

**Sector 84 is a warning.** In one window the binary contribution nearly disappears after source separation. The white dwarf ranks first among eight dates for the pair. This could reflect noise or imperfect separation. We cannot attribute every dip to the binary.

A stricter spike threshold of 4 and 2.5 left two complete pairs. A looser threshold of 6 and 4 left five. These thresholds are exploratory. The ranks cannot be multiplied into odds of a planet.

### The September 2022 spike

The second Sector 56 crossing failed our spike screen. A bright point lies 62 minutes after its predicted center. Fitting a straight line without clipping gave a 1,092 ppm loss. Removing 20 minutes on each side of the spike gave 844 ppm, keeping all 26 in-transit points. The published 1,010 ppm estimate uses a different outlier-resistant fit. A spike affects the measured depth even when it lies outside the crossing.

The [Seli et al. catalog](https://doi.org/10.5281/zenodo.14179313) lists a flare during the later Sector 26 crossing. It leaves the earlier missing crossing unexplained. Sector 26 is outside the eight visits tested here. Flares, spots and other variability on the binary remain possible.

## Reproduce

From this directory with the [project dependencies](../../requirements.txt) installed, run the following. The first two commands download eight light curves and eight target pixel files if missing. Set TESS_DIR to an existing cache directory to reuse them. Both scripts check the included hashes.

```sh
python activity.py
python pixeltest.py
python sources.py
python sensitivity.py
python plot.py
```

For an offline check, run only the last three using the supplied tables. [Activity data](activity.csv) · [Paired ranks](pairs.csv) · [Simultaneous fits](deblend.csv) · [Joint ranks](joint.csv) · [Light curve manifest](archives.csv) · [Pixel manifest](pixels.csv)

The original [window definitions](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMWINDOW.md) and [difference images](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMPIXEL.md) supply the 2024 inputs. Sector 56 uses [the stored forward windows](../cmreviewhits.csv). Slot identifiers label windows, not established stellar identities.
