# Reconstruct the two tests

From the repository root, use Python 3.11 or newer in a clean environment.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cd analysis
python cmrevieworbit.py
python cmreview.py
python figures.py
```

After installation these steps work offline. The first two need only NumPy and SciPy. The figure script writes both PNGs to the parent figures directory. To check the original review files on macOS, run `shasum -a 256 -c SHA256SUMS.txt` here before running optional analyses.

## 1. Predict the two crossings

[cmrevieworbit.py](cmrevieworbit.py) takes the forward orbit fitted to aperture light in [cmshape.csv](cmshape.csv). It calculates the motion of a small body under the gravity of both stars, finds the two closest projected approaches and integrates the blocked light over each exposure. It reads the stored predictions for comparison only after locating the crossings.

Expect centers near 2849.25508 and 2849.61473 in TESS time (Barycentric Julian Date minus 2,457,000). The reconstructed light loss should agree with the stored forecast to within one part per million. This checks the calculation starting from a saved state. To see how that state was fitted, follow the [original orbit analysis](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMORBIT.md).

## 2. Compare the forecast with the recorded light

[cmreviewdata.csv](cmreviewdata.csv) holds 829 samples from both sectors. The ppm column measures brightness relative to the sector median in parts per million. The six named prediction columns for Sector 26 and the forward column for Sector 56 give **positive** light losses. Part numbers in this table start at 1. In [cmreviewmask.csv](cmreviewmask.csv) they start at 0.

[cmreview.py](cmreview.py) removes a straight-line trend using points outside each Sector 56 crossing. Look for mean losses of 1,275 and 1,010 parts per million. The figures show the central 170 minutes of each window. The calculation uses the full windows.

For Sector 26 the score is the reduction in weighted squared residuals when adding a fixed transit prediction, allowing a linear brightness trend in both cases. Positive values favor a transit. All six scores should be negative in both windows with no masking. Vertical offsets within each row of the figure separate nearby points. The scores use the same [noise model](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMNOISE.md) and are not planet probabilities.

## 3. Check the telescope files

Run `python cmreview.py --archive` with internet access. This retrieves the two TESS light curves, checks the file hashes, applies quality cuts and compares every included time and brightness measurement with the archive. The original file names, URLs and hashes are in [the archive function](cmreview.py#L16).

The [complete methods and optional tests](https://github.com/Krishiv-Thakuria/wonder/blob/fc3cbc1314def02d5c7a8abcc2a1d51682d6afb7/discover-a-previously-unknown-exoplanet-by-searching-nasa-s/CMREVIEW.md) cover the flare catalog, pixel checks, alternate periods and shifted schedules. Run optional scripts in a disposable copy because some download data or replace tables. The accompanying PDF is already built. Rebuilding it with cmreviewpdf.py also requires ReportLab.
