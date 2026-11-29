#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P23 B0 — assigned peak deconvolution of the 10 pure-material FTIR spectra.

Problem this solves
-------------------
The frozen FTIR block integrates four to five *overlapping* rectangular windows
inside 960-1300 cm-1 (methylol 980-1020, C-O-C 1020-1180, Si-O-A 1000-1100,
Si-O-B 1240-1280, Ar-O-C 1200-1260).  Overlapping windows count the same spectral
area more than once, so the exported sample features are collinear mixtures
rather than chemistry.

Approach
--------
Free-form peak fitting on OMNIC-normalised %T spectra is not identifiable: the
baseline is not physical, peaks trade amplitude against width, and the optimum is
one of many.  The assignment is therefore imposed *before* the fit.

Every band carries a literature centre, a literature FWHM, an explicit
functional-group assignment and a confidence tier.  Fixing centre and width makes
the model linear in the amplitudes, so the fit is non-negative least squares:
convex, unique, no local minima.  Identifiability then becomes a property of the
template matrix, reported as pairwise template correlation; split stability is
reported by wild bootstrap.

tier A : class-diagnostic, assignment not contested
tier B : overlapping band, disambiguated by material-class contrast
tier N : nuisance, absorbs misfit, never exported as a feature

Modes
-----
`spectra`   fit the 10 material spectra, bootstrap, judge each band
`features`  aggregate judged bands to sample level with solids mass weights
`audit`     redundancy of the P23 features against the frozen 191-dim base

No label is read anywhere in this file.
"""
from __future__ import annotations

import argparse
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import nnls

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))

SPEC_DIR = ROOT / "experiments" / "P10_ftir_v3" / "data" / "spectra"
MAT_CSV = ROOT / "experiments" / "P10_ftir_v3" / "data" / "ftir_material_features_v3.csv"
DATA_PATH = ROOT / "合并版数据集.xlsx"
BASE_CSV = ROOT / "experiments" / "P13_feature_opt" / "data" / "feature_matrix_p13_t_ftir8.csv"

MATERIALS = {
    "RF160": ("RF160.CSV", "RF160", "phenolic"),
    "RF401": ("RF401.CSV", "RF401", "phenolic"),
    "RF516": ("RF516.CSV", "RF516", "phenolic"),
    "RF950": ("RF950.CSV", "RF950", "phenolic"),
    "RF956": ("RF956.CSV", "RF956", "phenolic"),
    "RH601": ("RH601.CSV", "RH601", "epoxy"),
    "IR190": ("IR190.CSV", "IR190", "epoxy"),
    "IR809": ("IR809.CSV", "IR809", "epoxy"),
    "55754": ("55754.CSV", "住友55754G", "phenolic"),
    "AZ088": ("AZ088.CSV", "AZ088", "siloxane"),
}

# region, peak, centre, fwhm, assignment, tier, expected_class, contrast_test
PEAKS = [
    ("OH", "OH_HB", 3400, 260, "氢键缔合 O–H（酚羟基/环氧羟基）", "A", "all", "none"),
    ("OH", "OH_free", 3560, 45, "游离 O–H", "B", "all", "none"),
    ("CH", "CH2_as", 2925, 28, "脂肪族 CH2 反对称伸缩", "A", "all", "none"),
    ("CH", "CH2_s", 2852, 26, "脂肪族 CH2 对称伸缩", "A", "all", "none"),
    ("CH", "CH3_as", 2962, 22, "CH3 反对称伸缩", "B", "all", "none"),
    ("CO", "CO_ester", 1735, 28, "酯羰基 C=O", "A", "all", "none"),
    ("CO", "CO_acid", 1710, 34, "羧酸/酮羰基 C=O", "B", "all", "none"),
    ("AR", "Ar_1600", 1600, 30, "芳环 C=C 骨架 1600（1595/1610 合并）", "A", "aromatic", "aromatic_vs_siloxane"),
    ("AR2", "Ar_1510", 1510, 22, "芳环 C=C 骨架 1510（酚醛特征）", "A", "aromatic", "aromatic_vs_siloxane"),
    ("BEND", "CH2_bend", 1452, 22, "CH2 剪式弯曲", "A", "all", "none"),
    ("ARO", "ArOC_1225", 1225, 30, "芳醚 Ar–O–C 伸缩", "B", "aromatic", "aromatic_vs_siloxane"),
    ("ARO", "SiCH3_1260", 1260, 20, "Si–CH3 对称变形（硅氧烷特征）", "A", "siloxane", "siloxane_vs_rest"),
    ("COC", "MeOH_1012", 1012, 22, "羟甲基 CH2OH 的 C–O（甲阶酚醛）", "B", "phenolic", "phenolic_vs_epoxy"),
    ("COC", "COC_1045", 1045, 30, "醚键 C–O–C 伸缩", "B", "all", "none"),
    ("COC", "SiOSi_1085", 1085, 60, "Si–O–Si 反对称伸缩（硅氧烷）", "A", "siloxane", "siloxane_vs_rest"),
    ("COC", "CO_1140", 1140, 40, "C–O 骨架（1120/1160 合并）", "B", "all", "none"),
    ("COC", "NUIS_970", 970, 26, "未归属（拟合吸收，不作特征）", "N", "none", "none"),
    ("EPOX", "Epox_915", 915, 16, "环氧基对称环伸缩 915", "A", "epoxy", "rh601_vs_phenolic"),
    ("ARSUB", "Ar_830", 830, 20, "对位取代苯 C–H 面外弯曲", "A", "aromatic", "aromatic_vs_siloxane"),
    ("ARSUB", "Ar_760", 760, 22, "单取代苯 C–H 面外弯曲", "B", "aromatic", "aromatic_vs_siloxane"),
    ("ARSUB", "NUIS_700", 700, 22, "未归属（拟合吸收，不作特征）", "N", "none", "none"),
]

REGIONS = {
    "OH": (3020, 3700),
    "CH": (2800, 3010),
    "CO": (1650, 1800),
    "AR": (1560, 1650),
    "AR2": (1480, 1545),
    "BEND": (1400, 1480),
    "ARO": (1180, 1300),
    "COC": (955, 1180),
    "EPOX": (888, 942),
    "ARSUB": (650, 880),
}

GRID = np.arange(500.0, 3951.0, 2.0)
POLY_ORDER = 2
AREA_FACTOR = 0.5 * np.pi / 2 + 0.5 * np.sqrt(np.pi / (4 * np.log(2)))  # 1.3177


def pv(x, c, w):
    g = np.exp(-4.0 * np.log(2.0) * ((x - c) / w) ** 2)
    l = 1.0 / (1.0 + 4.0 * ((x - c) / w) ** 2)
    return 0.5 * (g + l)


def load_spectrum(path: Path):
    raw = np.loadtxt(path, delimiter=",")
    x_raw, t_raw = raw[:, 0], raw[:, 1]
    o = np.argsort(x_raw)
    x_raw, t_raw = x_raw[o], t_raw[o]
    a = -np.log10(np.clip(t_raw, 1.0, 100.0) / 100.0)
    a = np.interp(GRID, x_raw, a, left=np.nan, right=np.nan)
    ok = np.isfinite(a)
    return GRID[ok], a[ok]


def design(x, peaks):
    """[poly+ , poly- , templates]; every column >= 0 so NNLS is well posed."""
    xc = 0.5 * (x[0] + x[-1])
    xs = (x - xc) / (0.5 * (x[-1] - x[0]))
    cols = []
    for k in range(POLY_ORDER + 1):
        b = xs ** k
        cols += [b, -b]
    for p in peaks:
        cols.append(pv(x, p[2], p[3]))
    return np.column_stack(cols)


def fit_nnls(x, y, peaks):
    A = design(x, peaks)
    scale = np.linalg.norm(A, axis=0)
    scale[scale == 0] = 1.0
    coef, _ = nnls(A / scale, y)
    coef = coef / scale
    return coef, A @ coef, A, scale


def template_corr(A, scale, n_peaks):
    i0 = 2 * (POLY_ORDER + 1)
    T = A[:, i0:] * scale[i0:]
    T = T - T.mean(axis=0)
    T = T / np.maximum(np.linalg.norm(T, axis=0), 1e-12)
    C = np.abs(T.T @ T)
    np.fill_diagonal(C, 0.0)
    return C


PHEN = {"RF160", "RF401", "RF516", "RF950", "RF956", "55754"}
EPOX = {"RH601", "IR190", "IR809"}
SIL = {"AZ088"}
AROM = PHEN | EPOX

CONTRAST = {
    "siloxane_vs_rest": (SIL, set(MATERIALS) - SIL),
    "aromatic_vs_siloxane": (AROM, SIL),
    "phenolic_vs_epoxy": (PHEN, EPOX),
    "rh601_vs_phenolic": ({"RH601"}, PHEN),
}


def judge(df, thr_corr=0.90, thr_ci=0.60):
    rows = []
    for peak, sub in df.groupby("peak", sort=False):
        p0 = sub.iloc[0]
        corr = float(p0["max_abs_corr"])
        ci = float(np.nanmedian(sub["frac_rel_ci"]))
        test = p0["contrast_test"]
        margin = np.nan
        passed = True
        if test != "none":
            set_p, set_a = CONTRAST[test]
            pres = sub[sub["material"].isin(set_p)]["frac_area"].to_numpy()
            absent = sub[sub["material"].isin(set_a)]["frac_area"].to_numpy()
            pres, absent = pres[np.isfinite(pres)], absent[np.isfinite(absent)]
            if len(pres) and len(absent):
                margin = float(pres.min() - absent.max())
                passed = margin > 0

        if corr >= 0.95 or ci >= 1.0:
            verdict = "DROP"
        elif corr < thr_corr and ci < thr_ci and passed:
            verdict = "RESOLVED"
        elif passed:
            verdict = "WEAK"
        else:
            verdict = "DROP"
        if p0["tier"] == "N":
            verdict = "NUISANCE"
        rows.append({"peak": peak, "region": p0["region"], "tier": p0["tier"],
                     "assignment": p0["assignment"],
                     "max_abs_corr": round(corr, 3),
                     "median_frac_rel_ci": round(ci, 3),
                     "contrast_margin": round(margin, 6) if np.isfinite(margin) else np.nan,
                     "contrast_pass": int(bool(passed)),
                     "verdict": verdict})
    order = {"RESOLVED": 0, "WEAK": 1, "DROP": 2, "NUISANCE": 3}
    return pd.DataFrame(rows).assign(_o=lambda d: d["verdict"].map(order)) \
        .sort_values(["_o", "region", "peak"]).drop(columns="_o")


def run_spectra(out_dir: Path, n_boot: int = 300):
    lib = pd.DataFrame(PEAKS, columns=["region", "peak", "center", "fwhm",
                                      "assignment", "tier", "expected_class",
                                      "contrast_test"])
    lib.to_csv(out_dir / "p23_peak_library.csv", index=False)

    depth = pd.read_csv(MAT_CSV)
    depth = dict(zip(depth["material"], depth["total_depth_area"]))

    rows, qc = [], []
    for mat, (fname, _code, cls) in MATERIALS.items():
        x, y = load_spectrum(SPEC_DIR / fname)
        D = float(depth[mat])
        for region, (lo, hi) in REGIONS.items():
            pk = [p for p in PEAKS if p[0] == region]
            sel = (x >= lo) & (x <= hi)
            xr, yr = x[sel], y[sel]
            coef, pred, A, scale = fit_nnls(xr, yr, pk)
            res = yr - pred
            ss_res, ss_tot = float(res @ res), float(((yr - yr.mean()) ** 2).sum())
            rmse = float(np.sqrt(ss_res / len(yr)))
            C = template_corr(A, scale, len(pk))
            i0 = 2 * (POLY_ORDER + 1)
            amp = coef[i0:i0 + len(pk)]
            area = np.array([amp[k] * pk[k][3] * AREA_FACTOR for k in range(len(pk))])

            rng = np.random.default_rng(20261129 + zlib.crc32(f"{mat}|{region}".encode()) % 10_000)
            boots = np.empty((n_boot, len(pk)))
            for b in range(n_boot):
                yb = pred + res * rng.choice([-1.0, 1.0], size=len(yr))
                cb, _, _, _ = fit_nnls(xr, yb, pk)
                boots[b] = np.array([cb[i0 + k] * pk[k][3] * AREA_FACTOR for k in range(len(pk))])

            for k, p in enumerate(pk):
                fa = float(area[k] / D)
                blo, bhi = np.nanpercentile(boots[:, k] / D, [5, 95])
                rel = float((bhi - blo) / fa) if fa > 0 else np.nan
                rows.append({
                    "material": mat, "material_class": cls, "region": region,
                    "peak": p[1], "assignment": p[4], "tier": p[5],
                    "expected_class": p[6], "contrast_test": p[7],
                    "center_lib": p[2], "fwhm_lib": p[3],
                    "amplitude": round(float(amp[k]), 6),
                    "area": round(float(area[k]), 6),
                    "depth_area": round(D, 3),
                    "frac_area": round(fa, 8),
                    "frac_ci90_lo": round(float(blo), 8),
                    "frac_ci90_hi": round(float(bhi), 8),
                    "frac_rel_ci": round(rel, 4) if np.isfinite(rel) else np.nan,
                    "max_abs_corr": round(float(C[k].max()) if len(pk) > 1 else 0.0, 3),
                    "censored": int(blo <= 1e-9),
                })
            qc.append({"material": mat, "region": region, "n_peaks": len(pk),
                       "rmse": round(rmse, 6),
                       "r2": round(1 - ss_res / max(ss_tot, 1e-12), 5),
                       "resid_max": round(float(np.abs(res).max()), 6)})

    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "p23_peak_table.csv", index=False)
    qc = pd.DataFrame(qc)
    qc.to_csv(out_dir / "p23_fit_qc.csv", index=False)

    print("[fit QC by region]")
    print(qc.groupby("region")[["rmse", "r2"]].agg(["min", "median", "max"]).round(4).to_string())
    print(f"\n[fit QC] regions with rmse>0.05: {int((qc['rmse'] > 0.05).sum())}/{len(qc)}")

    verd = judge(df)
    verd.to_csv(out_dir / "p23_band_verdict.csv", index=False)
    print("\n[band verdict]")
    print(verd.to_string(index=False))
    print("\n[verdict counts]")
    print(verd["verdict"].value_counts().to_string())

    fa = df.pivot_table(index="material", columns="peak", values="frac_area").reindex(list(MATERIALS))
    fa.to_csv(out_dir / "p23_frac_area_by_material.csv")
    print("\n[frac_area x1e3 by material]")
    with pd.option_context("display.width", 260, "display.max_columns", 40):
        print((fa * 1e3).round(2).to_string())
    return df, verd


# -------------------------------------------------------------------- features
RATIO_PAIRS = [
    ("pkr_ohfree_ohhb", "OH_free", "OH_HB", "游离 OH / 氢键 OH：氢键状态"),
    ("pkr_coc_oh", "COC_1045", "OH_HB", "醚键 / 羟基：缩聚程度代理"),
    ("pkr_ch2_ch3", "CH2_as", "CH3_as", "CH2 / CH3：脂肪链支化"),
    ("pkr_bend_ch2", "CH2_bend", "CH2_as", "剪式 / 伸缩：链堆积"),
    ("pkr_co1140_coc", "CO_1140", "COC_1045", "C–O 骨架 / 醚键"),
]


def _solids_weights(samples, mat_lib):
    from modeling import canon
    code_of = {v[1]: k for k, v in MATERIALS.items()}
    out = {}
    for sid, rec in samples.items():
        comp = {}
        for code, amt in rec["组分"].items():
            c = canon(str(code).strip())
            try:
                amt = float(amt)
            except Exception:
                continue
            if amt <= 0:
                continue
            nv = float(mat_lib.get(c, {}).get("NV", 0.0) or 0.0) / 100.0
            if c in code_of and nv > 0:
                comp[code_of[c]] = comp.get(code_of[c], 0.0) + amt * nv
        tot = sum(comp.values())
        if tot > 0:
            out[sid] = {k: v / tot for k, v in comp.items()}
    return out


def run_features(out_dir: Path):
    import modeling

    table = pd.read_csv(out_dir / "p23_peak_table.csv")
    verd = pd.read_csv(out_dir / "p23_band_verdict.csv")
    keep = set(verd.loc[verd["verdict"].isin(["RESOLVED", "WEAK"]), "peak"])
    if not keep:
        raise SystemExit("no usable band — B0 failed, do not build features")
    print(f"[features] usable bands: {sorted(keep)}")

    fa = {(r.material, r.peak): r.frac_area for r in table.itertuples()}

    mat_lib, samples, _, _ = modeling.load_dataset(DATA_PATH)
    w_by_sample = _solids_weights(samples, mat_lib)

    rows = []
    for sid, w in w_by_sample.items():
        rec = {"sample_id": sid}
        for p in sorted(keep):
            num = den = 0.0
            for m, wi in w.items():
                v = fa.get((m, p))
                if v is None or not np.isfinite(v):
                    continue
                num += wi * v
                den += wi
            rec[f"pk_{p}"] = num / den if den > 0 else np.nan
        for name, a_pk, b_pk, _ in RATIO_PAIRS:
            ia, ib = rec.get(f"pk_{a_pk}"), rec.get(f"pk_{b_pk}")
            if ia is None or ib is None or not np.isfinite(ia) or not np.isfinite(ib) or ib <= 0:
                rec[name] = np.nan
            else:
                rec[name] = ia / ib
        rows.append(rec)

    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "p23_sample_features.csv", index=False)
    print(f"[features] {df.shape[0]} samples x {df.shape[1] - 1} features")
    print(df.drop(columns="sample_id").describe().T.round(6).to_string())
    return df


# ----------------------------------------------------------------------- audit
def run_audit(out_dir: Path):
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import Ridge
    from sklearn.model_selection import KFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    base = pd.read_csv(BASE_CSV)
    feats = pd.read_csv(out_dir / "p23_sample_features.csv")
    old_ftir = [c for c in base.columns if c.startswith("ftir_")]

    merged = base.merge(feats, on="sample_id", how="inner")
    print(f"[audit] merged rows: {len(merged)} / base {len(base)} / feats {len(feats)}")
    X = merged[[c for c in base.columns if c != "sample_id"]].to_numpy(float)

    new_cols = [c for c in feats.columns if c != "sample_id"]
    rows = []
    kf = KFold(5, shuffle=True, random_state=42)
    for c in new_cols:
        y = merged[c].to_numpy(float)
        ok = np.isfinite(y)
        if ok.sum() < 50 or np.nanstd(y[ok]) < 1e-12:
            rows.append({"feature": c, "r2_from_base": np.nan, "n_usable": int(ok.sum()),
                         "n_unique": int(len(np.unique(y[ok]))),
                         "closest_old_ftir": "", "spearman": np.nan})
            continue
        pred = np.full(len(y), np.nan)
        for tr, te in kf.split(X[ok]):
            mdl = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                Ridge(alpha=1.0))
            mdl.fit(X[ok][tr], y[ok][tr])
            pred[np.where(ok)[0][te]] = mdl.predict(X[ok][te])
        m = np.isfinite(pred)
        ss_res = float(((y[m] - pred[m]) ** 2).sum())
        ss_tot = float(((y[m] - y[m].mean()) ** 2).sum())
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else np.nan

        best_rho, best_name = np.nan, ""
        for oc in old_ftir:
            v = merged[oc].to_numpy(float)
            mm = np.isfinite(v) & ok
            if mm.sum() < 30 or np.nanstd(v[mm]) < 1e-12:
                continue
            rho = float(pd.Series(v[mm]).corr(pd.Series(y[mm]), method="spearman"))
            if np.isfinite(rho) and (not np.isfinite(best_rho) or abs(rho) > abs(best_rho)):
                best_rho, best_name = rho, oc
        rows.append({"feature": c, "r2_from_base": round(float(r2), 5),
                     "n_usable": int(ok.sum()), "n_unique": int(len(np.unique(y[ok]))),
                     "closest_old_ftir": best_name,
                     "spearman": round(best_rho, 4) if np.isfinite(best_rho) else np.nan})

    out = pd.DataFrame(rows).sort_values("r2_from_base")
    out.to_csv(out_dir / "p23_feature_redundancy.csv", index=False)
    with pd.option_context("display.width", 220, "display.max_rows", 100):
        print(out.to_string(index=False))
    print(f"\n[audit] R2<0.90: {int((out['r2_from_base'] < 0.90).sum())} / {len(out)}")
    print(f"[audit] R2<0.95: {int((out['r2_from_base'] < 0.95).sum())} / {len(out)}")
    print(f"[audit] R2>=0.99: {int((out['r2_from_base'] >= 0.99).sum())} / {len(out)}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="spectra",
                    choices=["spectra", "features", "audit", "all"])
    ap.add_argument("--out", default=str(EXP / "results"))
    ap.add_argument("--boot", type=int, default=300)
    a = ap.parse_args()
    od = Path(a.out)
    od.mkdir(parents=True, exist_ok=True)
    if a.mode in ("spectra", "all"):
        run_spectra(od, a.boot)
    if a.mode in ("features", "all"):
        run_features(od)
    if a.mode in ("audit", "all"):
        run_audit(od)
