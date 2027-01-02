# SPDX-License-Identifier: GPL-3.0-only
"""Small synthetic catalogues evaluated by the released CATpyLISA package.

    CATPYLISA_PYTHON catalogue_run.py OUTPUT.json --seed SEED

CATpyLISA needs Python 3.11 and NumPy 1, so this program runs in the separate
environment of its pinned checkout. It only fits templates, calls the package
and writes raw numbers. The notebook computes the metrics from them.
"""
import argparse
import contextlib
import importlib.metadata
import io
import json
import os
from pathlib import Path
import tempfile

import numpy as np
from scipy.optimize import least_squares

NAMES = ("Frequency", "FrequencyDerivative", "Amplitude", "EclipticLatitude",
         "EclipticLongitude", "Polarization", "Inclination", "InitialPhase")
SHORT = ("Frequency", "fdot", "Amplitude", "lat", "lon", "Pol", "iota", "phi")
STEP, DURATION = 15., 365.25*86400.  # s
BAND = (3.e-3, 3.04e-3)  # Hz
SOURCES, NOISE_FITS, BLACK_HOLES, WRONG_BLACK_HOLES = 100, 30, 150, 30
DELTA = (.01, .03, 1e-3, 1e-3)  # Derivative steps: frequency and drift in bins, angles in rad.
UNIT = 1e-22  # Strain amplitude of the template basis.
MATCHED = ("Deltat", "m1", "m2")
DAY = 86400.


class Search:
    """Maximum-likelihood fit of one binary in white A and E noise, started at a given source.

    For fixed frequency, drift and sky position the signal is linear in four real amplitudes.
    They are solved exactly, and only the other four parameters are iterated.
    """

    def __init__(self, evaluator):
        self.gb = evaluator

    def channels(self, source):
        x, y, z = self.gb.GB.get_fd_tdixyz(template=source, oversample=2)
        first, x, y, z = int(x.attrs["kmin"]), x.values, y.values, z.values
        whitening = np.sqrt(4/DURATION/self.gb.noise(source["Frequency"]))
        return first, whitening*np.array([(z-x)/2**.5, (x-2*y+z)/6**.5])

    def snr(self, source):
        return float(np.linalg.norm(self.channels(source)[1]))

    def on_grid(self, source):
        """Whitened A and E on the fixed frequency grid of this fit."""
        first, values = self.channels(source)
        grid, offset = np.zeros((2, self.size), complex), first-self.origin
        if offset < 0 or offset+values.shape[1] > self.size:
            raise RuntimeError("the fit left its frequency window")
        grid[:, offset:offset+values.shape[1]] = values
        return grid.ravel()

    def moved(self, source, p):
        """Frequency and drift in bins, sky position in rad."""
        return dict(source, Frequency=source["Frequency"]+p[0]/DURATION,
                    FrequencyDerivative=source["FrequencyDerivative"]+p[1]/DURATION**2,
                    EclipticLatitude=source["EclipticLatitude"]+p[2],
                    EclipticLongitude=source["EclipticLongitude"]+p[3])

    def quadratures(self, source):
        """Edge-on binaries with polarization 0 and pi/4, each with initial phase 0 and pi/2."""
        h = [self.on_grid(dict(source, Amplitude=UNIT, Inclination=np.pi/2, InitialPhase=0.,
                               Polarization=angle)) for angle in (0., np.pi/4)]
        return split(np.stack([h[0], h[1], 1j*h[0], 1j*h[1]], 1))

    def fit(self, start, signal, rng):
        """Return the best fit and its 1-sigma errors; `signal` is False for pure noise."""
        first, values = self.channels(start)
        self.origin, self.size = first-256, values.shape[1]+512
        data = signal*split(self.on_grid(start))+rng.standard_normal(4*self.size)

        def solved(p):
            basis = self.quadratures(self.moved(start, p))
            return basis, np.linalg.lstsq(basis, data, rcond=None)[0]

        def residual(p):
            basis, amplitudes = solved(p)
            return basis @ amplitudes-data

        def jacobian(p):  # Derivative at fixed amplitudes, projected on the free directions.
            basis, amplitudes = solved(p)
            slopes = np.stack([(self.quadratures(self.moved(start, p+d))-basis) @ amplitudes/d.sum()
                               for d in np.diag(DELTA)], 1)
            return slopes-basis @ np.linalg.lstsq(basis, slopes, rcond=None)[0]

        best = least_squares(residual, np.zeros(4), jac=jacobian, x_scale="jac", method="trf",
                             xtol=1e-5, ftol=1e-5, max_nfev=50)
        found = dict(self.moved(start, best.x), **intrinsic(solved(best.x)[1]))
        slopes = np.stack([split(self.on_grid(dict(found, **{n: found[n]+d}))-self.on_grid(found))/d
                           for n, d in zip(NAMES, self.steps(found), strict=True)], 1)
        size = np.linalg.norm(slopes, axis=0)
        errors = np.sqrt(np.diag(np.linalg.pinv((slopes/size).T @ (slopes/size))))/size
        return found, dict(zip(NAMES, errors.tolist(), strict=True))

    @staticmethod
    def steps(source):
        return (DELTA[0]/DURATION, DELTA[1]/DURATION**2, 1e-3*source["Amplitude"], *[1e-3]*5)


def split(values):
    return np.concatenate([values.real, values.imag])


def intrinsic(amplitudes):
    """Amplitude, inclination, polarization and phase from the four linear amplitudes."""
    a, b = amplitudes[0]+1j*amplitudes[2], amplitudes[1]+1j*amplitudes[3]
    u, v = a+1j*b, a-1j*b
    r, s = np.sqrt(abs(u)), np.sqrt(abs(v))
    return {"Amplitude": float(UNIT*(r+s)**2/4), "Inclination": float(np.arccos((r-s)/(r+s))),
            "Polarization": float((np.angle(u)-np.angle(v))/4),
            "InitialPhase": float(-(np.angle(u)+np.angle(v))/2)}


def random_source(rng, snr, search):
    source = dict(zip(NAMES, map(float, (
        rng.uniform(*BAND), 10**rng.uniform(-17, -15), 1e-22, np.arcsin(rng.uniform(-1, 1)),
        rng.uniform(0, 2*np.pi), rng.uniform(0, np.pi), np.arccos(rng.uniform(-1, 1)),
        rng.uniform(0, 2*np.pi))), strict=True))
    source["Amplitude"] *= snr/search.snr(source)
    return source


def records(sources, **columns):
    names = (*NAMES, *columns)
    rows = [tuple(s[n] for n in NAMES)+tuple(c[i] for c in columns.values())
            for i, s in enumerate(sources)]
    return np.rec.fromrecords(rows, names=names)


def table(fits, snr):
    """Catalogue rows with the column names used by the fusion module."""
    return [{**{short: s[n] for n, short in zip(NAMES, SHORT, strict=True)},
             **{"Error_"+short: e[n] for n, short in zip(NAMES, SHORT, strict=True)},
             "SNR": r}
            for (s, e), r in zip(fits, snr, strict=True)]


def galactic_binaries(rng, folder):
    from catpylisa.gb.Fusion import FusionProcessor
    from catpylisa.gb.gbeval import GBEval
    from ldc.waveform.fastGB import FastGB
    import pandas as pd

    gb = object.__new__(GBEval)  # The constructor would read the LDC challenge files.
    gb.team = "synthetic"
    gb.noise, gb.noise_name = gb.load_noise(submitted_noise=False)
    gb.GB = FastGB(delta_t=STEP, T=DURATION)
    search = Search(gb)
    injected = [random_source(rng, 10**rng.uniform(np.log10(5), np.log10(50)), search)
                for _ in range(SOURCES)]
    snr = [search.snr(s) for s in injected]
    first, second = ([search.fit(s, True, rng) for s in injected] for _ in range(2))
    noise = [search.fit(random_source(rng, 4, search), False, rng) for _ in range(NOISE_FITS)]

    submitted = first+noise
    found_snr = [search.snr(s) for s, _ in submitted]
    gb.inj_cat = records(injected)
    gb.sub_cat = records([s for s, _ in submitted], index=np.arange(len(submitted)))
    package_snr = [float(gb.compute_snr(s)) for s in gb.inj_cat]
    matches = gb.make_match(thresh=0.)

    one, two = table(submitted, found_snr), table(second, [search.snr(s) for s, _ in second])
    fusion = object.__new__(FusionProcessor)
    fusion.fusion_folder = str(folder)
    fused = {}
    for width in (1, 2, 3, 5):
        data = Path(folder)/f"{width}STD/case/Data"
        data.mkdir(parents=True)
        fusion.compare_catalogs_overlap(one, "A", gb, two, "B", gb, ["Frequency"], width, "case")
        (file,) = data.glob("*.csv")
        rows = pd.read_csv(file, float_precision="round_trip")
        fused[width] = {name: rows[name].tolist() for name in (
            "Index_cat_1", "Index_cat_2", "Overlap_1_2", "Frequency", "Error_Frequency")}

    loud = injected[int(np.argmax(snr))]
    flipped = dict(loud, InitialPhase=loud["InitialPhase"]+np.pi)
    doubled = dict(loud, Amplitude=2*loud["Amplitude"])
    turned = dict(loud, EclipticLongitude=loud["EclipticLongitude"]+2*np.pi)
    cases = {name: {"overlap": float(gb.compute_overlap(loud, other)),
                    "scaled_error": float(gb.compute_scaled_error(loud, other))}
             for name, other in (("phase + pi", flipped), ("amplitude x 2", doubled),
                                 ("longitude + 2 pi", turned))}
    cases["longitude + 2 pi"]["intervals_meet"] = bool(fusion.check_overlap(
        [loud["EclipticLongitude"], 5*.1], [turned["EclipticLongitude"], 5*.1]))
    return {"injected": injected, "snr": snr, "package_snr": package_snr,
            "first": one, "second": two, "fused": fused, "cases": cases,
            "pairs": [[int(i), int(j), float(o)] for i in matches for j, o in matches[i]]}


def black_holes(rng):
    from catpylisa.mbhb.mbhbCatalogFusion import MBHBCatalogProcessor as Processor
    from catpylisa.synthetic import mbhb_catalogue

    injected = mbhb_catalogue(rng, BLACK_HOLES).to_dict("records")
    submitted = [{**s, **{p: s[p]+s["Error_"+p]*rng.standard_normal() for p in MATCHED}}
                 for s in injected]+mbhb_catalogue(rng, WRONG_BLACK_HOLES).to_dict("records")
    meets = Processor.check_overlap
    pairs = {str(width): [[i, j] for i, a in enumerate(injected) for j, b in enumerate(submitted)
                          if all(meets((a[p], 0.), (b[p], width*b["Error_"+p])) for p in MATCHED)]
             for width in (1, 2, 3, 5)}
    pairs["day"] = [[i, j] for i, a in enumerate(injected) for j, b in enumerate(submitted)
                    if meets((a["Deltat"], DAY), (b["Deltat"], DAY))]
    return {"injected": injected, "submitted": submitted, "pairs": pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    arguments = parser.parse_args()
    streams = [np.random.default_rng(s) for s in np.random.SeedSequence(arguments.seed).spawn(2)]
    with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
        configuration = Path(folder)/"config.yaml"  # Read by the package when it is imported.
        configuration.write_text(f"project_root: {folder}\nworkdir: {folder}\n")
        os.environ.update(CATPYLISA_CONFIG=str(configuration), MPLBACKEND="Agg",
                          MPLCONFIGDIR=folder)
        result = {"galactic_binaries": galactic_binaries(streams[0], folder),
                  "black_holes": black_holes(streams[1])}
    result["versions"] = {name: importlib.metadata.version(name)
                          for name in ("CATpyLISA", "numpy", "scipy", "pandas")}
    with open(arguments.output, "x", encoding="ascii") as stream:
        json.dump(result, stream, allow_nan=False)


if __name__ == "__main__":
    main()
