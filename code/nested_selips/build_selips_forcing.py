"""Build clean OpenDrift current-forcing files from the original SELIPS output.

Source: D:\\SELIPS_DATA\\analysis.YYYYMMDD.nc (POM, 28 sigma levels, C-grid, 3-hourly).
These are read-only inputs; the script writes only new files in --out.

What it fixes compared with ConvertHighRes_orig.m (the script that built
D:\\Assaf_Igal_currents_storage\\HighRes\\currents*_42_days.nc):
  1. Records are selected by their time values, not by file name. The file named for
     day X holds X-3 15:00 .. X-2 15:00, so the old files started 2 d 21 h early.
  2. The empty first record of every file (|u| ~ 1e-21) is dropped, along with any
     duplicate time, so the time axis is strictly increasing and 3-hourly.
  3. Sigma to depth uses depth = -sigma * (h + eta) below the free surface, with
     correct linear weights (the old weights were inverted).
  4. The bottom ghost sigma level (sigma = -1.0074, u ~ 0) is excluded. Values between
     the deepest real level and the seabed take the deepest real value, and anything
     below the seabed is NaN (the old files copied 0 down to 3000 m).
  5. u and v are averaged from their C-grid faces onto the scalar (rho) points. Coastal
     faces (stored as fill) count as 0 normal flow. Outer boundary cells are NaN.
  6. Raw values are read without valid_min/valid_max masking (eta's +/-0.5 range hid
     real values), and the -1e34 fill is turned into NaN.
  7. CF metadata: time in hours since 2000-01-01, depth positive down, and standard
     names that OpenDrift's reader_netCDF_CF_generic recognises.

Usage (one release date, window = D 12:00 .. D+41 12:00, plus a margin):
  python build_selips_forcing.py --date 20170106 --out E:/selips_forcing
  python build_selips_forcing.py --all --out E:/selips_forcing --dry-run
  python build_selips_forcing.py --date 20170106 --days 1 --out <tmp> --validate

Source records that are all fill (no model data: 2019-02-08 00:00 .. 02-13 15:00 and
2020-04-03 00:00 .. 04-06 15:00), and missing files (e.g. analysis.20200807/08), leave
time gaps. The output is split at each gap into *_partNofM.nc files, because a reader
interpolates straight across a gap inside its own file.

In OpenDrift, add the SELIPS file(s) first and the low-res currents after them as the
fallback. The fallback covers the SELIPS time gaps and the area outside the SELIPS
domain (31.5-35.44 E, 31.05-33.70 N):
  o.add_reader([*readers_selips, reader_lowres, reader_wind, reader_wave])
OpenDrift moves to the next reader both outside a reader's time range and where it
returns NaN (land, below the seabed, boundary cells).
Pass the run length explicitly, e.g. o.run(end_time=start + timedelta(days=41), ...).
Without it, run() stops at the earliest end_time of all readers, which would be the end
of the first SELIPS part.
"""
import argparse
import datetime as dt
import glob
import os
import sys

import numpy as np
import netCDF4 as nc

RELEASE_DATES = ["20170106", "20170124", "20170701", "20171201", "20180615", "20190106",
                 "20190111", "20190202", "20190701", "20200106", "20200314", "20200625"]
DEFAULT_DEPTHS = [0, 1, 3, 5, 10, 15, 20, 30, 50, 75, 100, 150, 200, 300, 400, 500, 600, 700,
                  800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1800, 2000, 2200, 2400, 2700]
EPOCH = dt.datetime(2000, 1, 1)
FILL = -1e30           # values below this are the source _FillValue (-1e34)
EMPTY_RECORD = 1e-12   # a record whose max |u| is below this is treated as empty
STEP_H = 3.0


def raw(var, *idx):
    """Read without mask/scale/valid-range handling; convert fill to NaN (float64)."""
    a = np.asarray(var[idx] if idx else var[:], dtype="f8")
    a[a < FILL] = np.nan
    return a


def to_dt(days):
    return EPOCH + dt.timedelta(days=float(days))


# ----------------------------------------------------------------------------- selection
def select_records(src, t0, t1, log=print):
    """Return a list of (path, record_index, datetime) covering [t0, t1], sorted and unique."""
    first = (t0 - dt.timedelta(days=1)).date() + dt.timedelta(days=2)   # files named ~D+2 .. D+45 hold D-1 .. D+42
    last = t1.date() + dt.timedelta(days=4)
    picked, seen, missing, nodata = [], set(), [], []
    day = first
    while day <= last:
        path = os.path.join(src, f"analysis.{day:%Y%m%d}.nc")
        if not os.path.exists(path):
            missing.append(day)
        else:
            with nc.Dataset(path) as d:
                d.set_auto_maskandscale(False)
                tv = np.asarray(d["time"][:], dtype="f8")
                for k, tdays in enumerate(tv):
                    t = to_dt(round(tdays * 24 * 60) / (24 * 60))  # float32 days -> nearest minute
                    if t < t0 or t > t1 or t in seen:
                        continue
                    u = raw(d["u"], k, 0)
                    if not np.isfinite(u).any():
                        nodata.append(t)  # whole field is fill: the model produced no data here
                        continue
                    if np.nanmax(np.abs(u)) < EMPTY_RECORD:
                        continue  # empty first record (the zero field at 15:00 in the old files)
                    seen.add(t)
                    picked.append((path, k, t))
        day += dt.timedelta(days=1)
    picked.sort(key=lambda r: r[2])
    times = [r[2] for r in picked]
    gaps = [(a, b) for a, b in zip(times[:-1], times[1:]) if (b - a) != dt.timedelta(hours=STEP_H)]
    needed_missing = [m for m in missing if t0.date() - dt.timedelta(days=1) <= m - dt.timedelta(days=3) <= t1.date()]
    if needed_missing:
        log(f"  WARNING missing source files: {[f'analysis.{m:%Y%m%d}.nc' for m in needed_missing]}")
    nodata = sorted(set(nodata) - seen)
    if nodata:
        log(f"  WARNING {len(nodata)} records are all fill in the source (no model data): {nodata[0]} .. {nodata[-1]}")
    for a, b in gaps:
        log(f"  WARNING time gap {a} -> {b} ({(b - a).total_seconds() / 3600:.0f} h); output is split here so OpenDrift uses the fallback reader in the gap")
    if times:
        if times[0] > t0 or times[-1] < t1:
            log(f"  WARNING coverage {times[0]} .. {times[-1]} does not span the requested {t0} .. {t1}")
    return picked, gaps, needed_missing


# ----------------------------------------------------------------------------- physics
def faces_to_rho(uf, wet, axis):
    """Average C-grid face values onto rho points.

    uf: (K, J, I) face values; on axis=2 uf[..., i] is the west face of cell i, and on
    axis=1 uf[:, j, :] is the south face of cell j. A face next to a dry cell is set to 0
    (no normal flow). Outer boundary cells (no opposite face in the grid) become NaN.
    """
    uf = uf.copy()
    coast = np.zeros_like(wet)
    if axis == 2:
        coast[:, 1:] = wet[:, 1:] ^ wet[:, :-1]
        coast[:, 0] = False
    else:
        coast[1:, :] = wet[1:, :] ^ wet[:-1, :]
        coast[0, :] = False
    uf[:, coast] = np.where(np.isnan(uf[:, coast]), 0.0, uf[:, coast])
    out = np.full_like(uf, np.nan)
    if axis == 2:
        out[:, :, :-1] = 0.5 * (uf[:, :, :-1] + uf[:, :, 1:])
        out[:, :, 0] = np.nan                      # west face of the first column is outside the model
    else:
        out[:, :-1, :] = 0.5 * (uf[:, :-1, :] + uf[:, 1:, :])
        out[:, 0, :] = np.nan
    out[:, ~wet] = np.nan
    return out


def sigma_to_z(vals, sigma, h, eta, depths):
    """Linear interpolation from sigma levels to fixed depths below the free surface.

    vals: (K, J, I) on real sigma levels (ghost level already removed), sigma: (K,) 0 > s > -1,
    h, eta: (J, I). Returns (len(depths), J, I).
    """
    H = h + eta                                     # water column thickness
    dk = -sigma[:, None, None] * H[None]           # depth of each level below surface, increasing with k
    K = len(sigma)
    out = np.full((len(depths),) + h.shape, np.nan)
    for n, zt in enumerate(depths):
        k = (dk <= zt).sum(axis=0)                  # number of levels at or above zt
        up = np.clip(k - 1, 0, K - 1)
        lo = np.clip(k, 0, K - 1)
        d_up = np.take_along_axis(dk, up[None], 0)[0]
        d_lo = np.take_along_axis(dk, lo[None], 0)[0]
        v_up = np.take_along_axis(vals, up[None], 0)[0]
        v_lo = np.take_along_axis(vals, lo[None], 0)[0]
        with np.errstate(invalid="ignore", divide="ignore"):
            w = np.where(d_lo > d_up, (zt - d_up) / (d_lo - d_up), 0.0)
        res = (1 - w) * v_up + w * v_lo
        res = np.where(k == 0, vals[0], res)        # above the top level: top value
        res = np.where(k == K, vals[K - 1], res)    # between deepest level and seabed: deepest value
        res = np.where(zt > H, np.nan, res)         # below the seabed
        out[n] = res
    return out


# ----------------------------------------------------------------------------- output
def create_output(path, lon, lat, depths, with_ts, source_note):
    ds = nc.Dataset(path, "w", format="NETCDF4")
    ds.createDimension("time", None)
    ds.createDimension("depth", len(depths))
    ds.createDimension("lat", len(lat))
    ds.createDimension("lon", len(lon))
    v = ds.createVariable("time", "f8", ("time",))
    v.units = "hours since 2000-01-01 00:00:00"; v.calendar = "standard"; v.standard_name = "time"; v.axis = "T"
    v = ds.createVariable("depth", "f4", ("depth",))
    v[:] = depths; v.units = "m"; v.positive = "down"; v.standard_name = "depth"; v.axis = "Z"
    v.long_name = "depth below the free surface"
    v = ds.createVariable("lat", "f8", ("lat",)); v[:] = lat
    v.units = "degrees_north"; v.standard_name = "latitude"; v.axis = "Y"
    v = ds.createVariable("lon", "f8", ("lon",)); v[:] = lon
    v.units = "degrees_east"; v.standard_name = "longitude"; v.axis = "X"
    chunks = (1, len(depths), len(lat), len(lon))
    specs = [("u", "x_sea_water_velocity", "m s-1", "eastward velocity at rho points"),
             ("v", "y_sea_water_velocity", "m s-1", "northward velocity at rho points")]
    if with_ts:
        specs += [("temperature", "sea_water_potential_temperature", "degC", "potential temperature"),
                  ("salinity", "sea_water_salinity", "1e-3", "practical salinity")]
    for name, std, units, ln in specs:
        v = ds.createVariable(name, "f4", ("time", "depth", "lat", "lon"), zlib=True, complevel=1,
                              chunksizes=chunks, fill_value=np.float32(np.nan))
        v.standard_name = std; v.units = units; v.long_name = ln
    ds.Conventions = "CF-1.8"
    ds.title = "SELIPS currents on fixed depth levels for OpenDrift"
    ds.institution = "SELIPS model output (Israel Oceanographic and Limnological Research)"
    ds.source = source_note
    ds.history = f"{dt.datetime.now():%Y-%m-%d %H:%M} build_selips_forcing.py"
    return ds


def build(date, out_dir, src, days, margin_h, depths, with_ts, time_shift_h, dry_run, log=print):
    d0 = dt.datetime.strptime(date, "%Y%m%d") + dt.timedelta(hours=12)
    t0 = d0 - dt.timedelta(hours=margin_h)
    t1 = d0 + dt.timedelta(days=days) + dt.timedelta(hours=margin_h)
    log(f"{date}: window {d0} .. {d0 + dt.timedelta(days=days)} (with margin {t0} .. {t1})")
    recs, gaps, missing = select_records(src, t0 - dt.timedelta(hours=time_shift_h), t1 - dt.timedelta(hours=time_shift_h), log)
    if not recs:
        log("  no records found"); return None
    log(f"  {len(recs)} records from {len(set(r[0] for r in recs))} files, {recs[0][2]} .. {recs[-1][2]}")
    if dry_run:
        return dict(date=date, n=len(recs), first=recs[0][2], last=recs[-1][2], gaps=gaps, missing=missing)

    with nc.Dataset(recs[0][0]) as g:
        g.set_auto_maskandscale(False)
        lon = np.asarray(g["lon"][:], "f8"); lat = np.asarray(g["lat"][:], "f8")
        sigma_all = np.asarray(g["sigma"][:], "f8")
        h = raw(g["h"])
    real = sigma_all >= -1.0                         # drop the ghost level below the seabed
    sigma = sigma_all[real]
    wet = np.isfinite(h)
    os.makedirs(out_dir, exist_ok=True)
    # Split at time gaps: inside one file OpenDrift would interpolate straight across a gap,
    # whereas outside a file's time coverage it moves on to the next (fallback) reader.
    segments, cur = [], [recs[0]]
    for r in recs[1:]:
        if r[2] - cur[-1][2] != dt.timedelta(hours=STEP_H):
            segments.append(cur); cur = []
        cur.append(r)
    segments.append(cur)
    paths = []
    for s, seg in enumerate(segments, 1):
        suffix = f"_part{s}of{len(segments)}" if len(segments) > 1 else ""
        path = os.path.join(out_dir, f"selips_currents{date}_{days}_days{suffix}.nc")
        if os.path.exists(path):
            raise FileExistsError(path)
        if len(seg) < 2:
            log(f"  skipping segment {s} with a single record at {seg[0][2]}")
            continue
        _write(path, seg, lon, lat, depths, with_ts, sigma, real, h, wet, time_shift_h, log)
        paths.append(path)
    return paths[0] if len(paths) == 1 else paths


def _write(path, recs, lon, lat, depths, with_ts, sigma, real, h, wet, time_shift_h, log):
    note = (f"D:/SELIPS_DATA analysis.*.nc; records selected by time; empty/duplicate records dropped; "
            f"ghost sigma level dropped; depth = -sigma*(h+eta); u,v averaged to rho points; "
            f"time shift {time_shift_h:+g} h; coverage {recs[0][2]} .. {recs[-1][2]}")
    ds = create_output(path + ".part", lon, lat, depths, with_ts, note)
    try:
        for n, (p, k, t) in enumerate(recs):
            with nc.Dataset(p) as g:
                g.set_auto_maskandscale(False)
                eta = raw(g["eta"], k)
                eta = np.where(np.isfinite(eta), eta, 0.0)
                hh = np.where(wet, h, np.nan)
                fields = {"u": faces_to_rho(raw(g["u"], k)[real], wet, axis=2),
                          "v": faces_to_rho(raw(g["v"], k)[real], wet, axis=1)}
                if with_ts:
                    fields["temperature"] = raw(g["temp"], k)[real]
                    fields["salinity"] = raw(g["sal"], k)[real]
            ds["time"][n] = ((t - EPOCH).total_seconds() / 3600.0) + time_shift_h
            for name, vals in fields.items():
                ds[name][n] = sigma_to_z(vals, sigma, hh, eta, depths).astype("f4")
            if n % 8 == 0:
                log(f"  wrote {n + 1}/{len(recs)}  {t}")
        ds.close()
        os.replace(path + ".part", path)
    except BaseException:
        ds.close()
        raise
    log(f"  -> {path}")


# ----------------------------------------------------------------------------- validation
def validate(path, src, sites, log=print):
    """Independent column check: rebuild u at each site with np.interp and compare."""
    out = nc.Dataset(path)
    lon = out["lon"][:]; lat = out["lat"][:]; depths = np.asarray(out["depth"][:], "f8")
    tt = nc.num2date(out["time"][:], out["time"].units, only_use_cftime_datetimes=False)
    tv = np.asarray(out["time"][:])
    log(f"validate {os.path.basename(path)}: {len(tv)} records, {tt[0]} .. {tt[-1]}")
    log(f"  steps (h): {sorted(set(np.round(np.diff(tv), 3)))}  strictly increasing: {bool((np.diff(tv) > 0).all())}")
    n = min(3, len(tv) - 1)
    t = tt[n]
    fname = None
    for day in range(-1, 6):
        cand = os.path.join(src, f"analysis.{(t + dt.timedelta(days=3 + day - 2)):%Y%m%d}.nc")
        if os.path.exists(cand):
            with nc.Dataset(cand) as g:
                g.set_auto_maskandscale(False)
                ts = [to_dt(round(x * 1440) / 1440) for x in np.asarray(g["time"][:], "f8")]
                if t in ts[1:]:
                    fname, k = cand, ts.index(t); break
    with nc.Dataset(fname) as g:
        g.set_auto_maskandscale(False)
        sig = np.asarray(g["sigma"][:], "f8"); real = sig >= -1
        h = raw(g["h"]); eta = raw(g["eta"], k); u = raw(g["u"], k)
    for name, (x, y) in sites.items():
        i = int(np.argmin(abs(lon - x))); j = int(np.argmin(abs(lat - y)))
        H = h[j, i] + eta[j, i]
        dk = -sig[real] * H
        col = 0.5 * (u[real][:, j, i] + u[real][:, j, i + 1])   # independent rho average (interior, wet faces)
        ref = np.interp(depths, dk, col, left=col[0], right=col[-1])
        ref[depths > H] = np.nan
        got = np.asarray(out["u"][n, :, j, i], "f8")
        diff = np.nanmax(np.abs(got - ref))
        nan_ok = bool((np.isnan(got) == np.isnan(ref)).all())
        sel = [d for d in (100, 700, 1000, 1300, 1600) if d in depths]
        vals = ", ".join(f"{d}m={got[list(depths).index(d)]:+.4f}" for d in sel)
        log(f"  {name:6s} h={h[j, i]:7.1f}  max|diff| vs np.interp = {diff:.2e}  NaN pattern match={nan_ok}  {vals}")
    out.close()


SITES = {"E54": (33.8529, 32.2637), "E65": (34.0630, 31.9235), "H": (33.4196, 33.0669),
         "I": (33.8602, 33.3536), "G": (33.3462, 32.7172), "Tamar": (34.0106, 33.0005)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--date", help="release date YYYYMMDD (window starts that day at 12:00)")
    g.add_argument("--all", action="store_true", help="all 12 release dates of the asset paper")
    ap.add_argument("--out", required=True, help="output folder (new files only)")
    ap.add_argument("--src", default="D:/SELIPS_DATA")
    ap.add_argument("--days", type=int, default=41, help="run length in days (default 41)")
    ap.add_argument("--margin-hours", type=float, default=6.0)
    ap.add_argument("--depths", type=lambda s: [float(x) for x in s.split(",")], default=DEFAULT_DEPTHS)
    ap.add_argument("--with-ts", action="store_true", help="also write temperature and salinity")
    ap.add_argument("--time-shift-hours", type=float, default=0.0,
                    help="add to all times, e.g. -1.5 if records are 3-h averages stamped at period end")
    ap.add_argument("--dry-run", action="store_true", help="only report the selected records and gaps")
    ap.add_argument("--validate", action="store_true", help="check the written file against an independent interpolation")
    a = ap.parse_args()
    dates = RELEASE_DATES if a.all else [a.date]
    for d in dates:
        r = build(d, a.out, a.src, a.days, a.margin_hours, a.depths, a.with_ts, a.time_shift_hours, a.dry_run)
        if a.validate and r and not isinstance(r, dict):
            for p in ([r] if isinstance(r, str) else r):
                validate(p, a.src, SITES)


if __name__ == "__main__":
    sys.exit(main())
