"""Benchmark: cdflib vs pycdfpp reading the same CDF file end to end.

Reads every variable in the file with each library and times the full
load, several runs each, reporting the median. Also profiles one cdflib
read with cProfile so the remaining hotspots are visible.

Test file used for the published CDFpp comparison (110 ms for CDFpp vs
620 ms for cdflib 1.3.14) is a ~178 MB MMS FPI burst distribution file.
Any large CDF works; the reference file is public at SPDF:

    https://spdf.gsfc.nasa.gov/pub/data/mms/mms1/fpi/brst/l2/des-dist/2015/10/mms1_fpi_brst_l2_des-dist_20151016135534_v3.3.0.cdf

Usage:
    python benchmarks/bench_vs_pycdfpp.py FILE.cdf [--runs 7] [--profile]

This is a development tool only. It is not part of the cdflib package
and adds no runtime dependency: pycdfpp is imported lazily, inside the
function that needs it.
"""

import argparse
import cProfile
import io
import os
import platform
import pstats
import statistics
import sys
import time

import cdflib


def _touch(values):
    """Force lazy buffers to materialise and keep the read honest.

    Sums a strided sample of the array: cheap, but the data has to
    actually be in memory for it to work.
    """
    try:
        # .flat sampling copies only the sampled elements; ravel() would
        # copy the whole array when it is not contiguous, which would
        # charge the harness's cost to the library being timed.
        return float(values.flat[::4096].sum())
    except Exception:
        return 0.0


def cdflib_read(path):
    cdf = cdflib.CDF(path)
    info = cdf.cdf_info()
    checksum = 0.0
    for var in info.zVariables + info.rVariables:
        checksum += _touch(cdf.varget(var))
    return checksum


def pycdfpp_read(path):
    import pycdfpp

    cdf = pycdfpp.load(path)
    checksum = 0.0
    for var in cdf.keys():
        checksum += _touch(cdf[var].values)
    return checksum


def timeit(fn, path, runs):
    fn(path)  # warm-up: page cache + lazy one-off setup
    samples = []
    for _ in range(runs):
        start = time.perf_counter()
        fn(path)
        samples.append(time.perf_counter() - start)
    return samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="CDF file to read")
    parser.add_argument("--runs", type=int, default=7,
                        help="timed runs per library (default 7)")
    parser.add_argument("--profile", action="store_true",
                        help="also cProfile one cdflib read")
    args = parser.parse_args()

    import numpy
    import pycdfpp

    size_mb = os.path.getsize(args.file) / 1e6
    print(f"file        : {args.file} ({size_mb:.1f} MB)")
    print(f"python      : {sys.version.split()[0]}  numpy {numpy.__version__}")
    print(f"cdflib      : {cdflib.__version__} ({cdflib.__file__})")
    print(f"pycdfpp     : {getattr(pycdfpp, '__version__', 'unknown')}")
    print(f"platform    : {platform.platform()}")
    print(f"runs        : {args.runs} per library after 1 warm-up, median reported")
    print()

    results = {}
    for name, fn in (("cdflib", cdflib_read), ("pycdfpp", pycdfpp_read)):
        samples = timeit(fn, args.file, args.runs)
        results[name] = statistics.median(samples)
        print(f"{name:8s}: median {results[name] * 1e3:8.1f} ms   "
              f"min {min(samples) * 1e3:8.1f} ms   "
              f"runs {[round(s * 1e3) for s in samples]}")

    ratio = results["cdflib"] / results["pycdfpp"]
    print(f"\ngap         : cdflib is {ratio:.2f}x slower than pycdfpp "
          f"on this file/machine")

    if args.profile:
        print("\n== cProfile: one cdflib read, top 18 by self time ==")
        profiler = cProfile.Profile()
        profiler.enable()
        cdflib_read(args.file)
        profiler.disable()
        stream = io.StringIO()
        pstats.Stats(profiler, stream=stream).sort_stats("tottime").print_stats(18)
        lines = stream.getvalue().splitlines()
        print("\n".join(lines[4:30]))


if __name__ == "__main__":
    main()
