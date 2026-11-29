#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P23 B0 figures: window overlap vs assigned sub-peaks, and band validation."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p23_deconv as D

plt.rcParams["font.family"] = ["Noto Serif CJK SC", "DejaVu Serif"]
plt.rcParams["axes.unicode_minus"] = False

OUT = D.EXP / "results"
WINDOWS = [("MeOH 980–1020", 980, 1020, "#f4a6a6"),
           ("COC 1020–1180", 1020, 1180, "#a6c8f4"),
           ("SiA 1000–1100", 1000, 1100, "#c8e6a6"),
           ("SiB 1240–1280", 1240, 1280, "#f4dca6"),
           ("ArO 1200–1260", 1200, 1260, "#d8b4f4")]


def panel_a(ax, mat="RF160", lo=958, hi=1308):
    D.POLY_ORDER = 3
    fname = D.MATERIALS[mat][0]
    x, y = D.load_spectrum(D.SPEC_DIR / fname)
    sel = (x >= lo) & (x <= hi)
    xr, yr = x[sel], y[sel]
    pk = [p for p in D.PEAKS if p[0] == "COC"] + [p for p in D.PEAKS if p[0] == "ARO"]
    coef, pred, A, scale = D.fit_nnls(xr, yr, pk)
    i0 = 2 * (D.POLY_ORDER + 1)

    for j, (lab, a, b, col) in enumerate(WINDOWS):
        ax.axvspan(a, b, color=col, alpha=0.35, lw=0)
        ax.text((a + b) / 2, 0.965, lab, rotation=90, fontsize=6.5,
                ha="center", va="top", color="#333333",
                transform=ax.get_xaxis_transform())

    base = coef[0] + coef[1] * ((xr - 0.5 * (xr[0] + xr[-1])) / (0.5 * (xr[-1] - xr[0])))
    for k, p in enumerate(pk):
        comp = coef[i0 + k] * D.pv(xr, p[2], p[3])
        if comp.max() < 0.004:
            continue
        ax.plot(xr, comp + np.nanmin(base), lw=1.1,
                label=f"{p[1]} {p[2]}" + ("（未归属）" if p[5] == "N" else ""))
    ax.plot(xr, yr, color="black", lw=1.2, label="实测吸光度")
    ax.plot(xr, pred, color="#c0392b", lw=1.0, ls="--", label="拟合总和")
    ax.set_xlim(lo, hi)
    ax.set_xlabel("波数 / cm-1")
    ax.set_ylabel("吸光度 A = −lg(T/100)")
    ax.set_title(f"(a) {mat} 在 960–1300 cm-1 的分峰结果（五个窗口重复计数）", fontsize=10, pad=8)
    ax.legend(fontsize=6.2, ncol=3, loc="lower center", frameon=False,
              handlelength=1.2, columnspacing=0.7, borderpad=0.1,
              bbox_to_anchor=(0.5, 0.02))


def panel_b(ax):
    df = pd.read_csv(OUT / "p23_peak_table.csv")
    tests = {"MeOH_1012": (D.PHEN, D.EPOX, "羟甲基 1012"),
             "SiOSi_1085": (D.SIL, set(D.MATERIALS) - D.SIL, "Si–O–Si 1085"),
             "SiCH3_1260": (D.SIL, set(D.MATERIALS) - D.SIL, "Si–CH3 1260"),
             "Epox_915": ({"RH601"}, D.PHEN, "环氧 915")}
    names, pres_mean, absent_max, pres_lab = [], [], [], []
    for peak, (sp, sa, label) in tests.items():
        sub = df[df["peak"] == peak]
        p = sub[sub["material"].isin(sp)]["frac_area"].to_numpy()
        a = sub[sub["material"].isin(sa)]["frac_area"].to_numpy()
        names.append(label)
        pres_mean.append(np.nanmax(p) * 1e3 if peak == "Epox_915" else np.nanmin(p) * 1e3)
        absent_max.append(np.nanmax(a) * 1e3)
    xx = np.arange(len(names))
    ax.bar(xx - 0.19, pres_mean, 0.36, label="应存在类的下界（min）", color="#2e86c1")
    ax.bar(xx + 0.19, absent_max, 0.36, label="不应存在类的上界（max）", color="#e59866")
    for i, (pv_, av) in enumerate(zip(pres_mean, absent_max)):
        ax.annotate(f"{pv_:.3f}", (i - 0.19, pv_), ha="center", va="bottom", fontsize=7)
        ax.annotate(f"{av:.3f}", (i + 0.19, av), ha="center", va="bottom", fontsize=7)
    ax.set_xticks(xx)
    ax.set_xticklabels(names, fontsize=8)
    ax.set_ylabel("峰面积 / 总谱深 ×1e-3")
    ax.set_title("(b) 四个目标谱带的官能团归属检验：应存在 vs 不应存在", fontsize=10)
    ax.legend(fontsize=7, frameon=False)
    ax.text(0.02, 0.96, "四组全部不满足 min(应存在) > max(不应存在)",
            transform=ax.transAxes, fontsize=7.5, color="#c0392b", va="top")


def main():
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.6),
                             gridspec_kw={"width_ratios": [1.35, 1]})
    panel_a(axes[0])
    panel_b(axes[1])
    fig.tight_layout()
    out = OUT / "p23_b0_overview.png"
    fig.savefig(out, dpi=220)
    print(out)


if __name__ == "__main__":
    main()
