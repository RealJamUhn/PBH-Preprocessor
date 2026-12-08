# Fermi-LAT Photon Preprocessing for a Primordial Black Hole (PBH) Search

This repository contains the data-preprocessing stage of a project I started on Fermi-LAT gamma-ray data in the context of primordial black holes. It selects clean photons, builds good-time intervals from the spacecraft files, and converts photon arrival times to the solar-system barycenter.

**Status: paused.** Only the preprocessing stage is implemented (see "Not implemented" below).

## What the code does

| Script | Purpose |
|---|---|
| `download_data.py` | Downloads a stratified random sample of Fermi-LAT weekly photon files (one randomly chosen week from each block of five, seeded with `random.seed(0)`), then downloads the matching weekly spacecraft (FT2) files from HEASARC. |
| `filter_photons.py` | For weeks 118 and 119, applies the photon and time cuts below, computes barycentric arrival times, and writes `filtered_week_<N>.fits`. |
| `plot_before_after.py` | Plots photon arrival-time histograms before and after filtering. |

### Cuts applied in `filter_photons.py`

Photon cuts:
- Zenith angle < 90 degrees
- `EVENT_CLASS` bit 7 (Pass 8 SOURCE class)
- |galactic latitude| > 10 degrees

Spacecraft good-time intervals (30 s intervals from the FT2 file):
- `DATA_QUAL > 0`
- `LAT_CONFIG == 1`
- |`ROCK_ANGLE`| < 52 degrees
- Spacecraft not inside an approximate South Atlantic Anomaly (SAA) polygon (vertices are listed in the script; the FT2 `IN_SAA` column is an alternative)

Photons outside the resulting good-time intervals are removed.

### Barycentric correction

For each surviving photon, the spacecraft's inertial position is interpolated from the FT2 file at the photon's arrival time and added to Earth's barycentric position (astropy built-in ephemeris). The geometric (Roemer) delay is `(r . n) / c`, where `n` is the unit vector toward the photon's direction, and it is added to the mission elapsed time (MET). Shapiro delay and the TDB-TT difference are not applied.

### Output

`filtered_week_<N>.fits` contains:
- `EVENTS`: the filtered photons, with all original columns plus `BARYCENTRIC_TIME` (seconds, same MET basis as `TIME`)
- `GTI`: the good-time intervals (`START`, `STOP`)

## Data

The Fermi-LAT data are not included. They are public from HEASARC:
- Photon files: https://heasarc.gsfc.nasa.gov/FTP/fermi/data/lat/weekly/photon/
- Spacecraft files: https://heasarc.gsfc.nasa.gov/FTP/fermi/data/lat/weekly/spacecraft/

The filter and plotting scripts are written for weeks 118 and 119. Because `download_data.py` takes a random sample, it may not include those weeks. If it doesn't, download them directly from the links above, using these names and folders:

```
fermi_data_training/lat_photon_weekly_w118_p305_v001.fits
fermi_data_training/lat_photon_weekly_w119_p305_v001.fits
fermi_spacecraft_training/lat_spacecraft_weekly_w118_p310_v001.fits
fermi_spacecraft_training/lat_spacecraft_weekly_w119_p310_v001.fits
```

## Usage

```
pip install -r requirements.txt

# optional: where data and outputs live (defaults to the current directory)
export PBH_DIR=/path/to/data

python download_data.py      # skip if you downloaded the weeks above yourself
python filter_photons.py
python plot_before_after.py
```

## Limitations

- Week numbers (118, 119 for filtering and plotting; 31 in `rawAbundanceEnergy`) and file-version suffixes (`p305`, `p310`) are hardcoded.
- The SAA polygon is approximate.
- Only the Roemer delay is applied in the barycentric correction.

## Not implemented

- Selecting photons around unassociated 4FGL sources
- Modeling exposure variation over time

## Acknowledgments

Dr. Cyr from the MIT PBH group advised me while I was working on this preprocessor.

Claude wrote this README. I verified its accuracy.

Written by Talay Uhing.
