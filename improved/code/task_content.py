"""Block 1: automation and new tasks by industry group, 1987 to 2016, from the industry accounts.
Translation of clean_industry_data.do, lines 110 to 216. Line numbers in the comments are those of that file."""
import numpy as np
import pandas as pd
from common import read, f32, GROWTH

KEY = ["consolidated_bea", "year"]


def wmean(d, value, weight):
    """collapse (mean) value [w=weight]: rows with weight zero are left out; the mean of a single
    precision variable is stored in single precision."""
    d = d[d[weight] > 0]
    s = (d[value].astype(float) * d[weight]).groupby([d[k] for k in KEY]).sum()
    return f32(s / d.groupby(KEY)[weight].sum()).rename(value)


def build(folder, sigma, substitution=True, half_window=2):
    """The last two arguments exist only for the tests that must fail."""
    x = read(folder, "xwalks/industry_xwalk_census_bea.dta")                            # 111-117
    x = x.loc[x.industry_bea != "", ["consolidated_bea", "industry_bea"]].copy()
    x["industry_bea"] = x.industry_bea.str.strip(" ")
    d = read(folder, "raw_data/panel_beaNAICS.dta")                                     # 120-122
    d["industry_bea"] = d.industry_bea.str.strip(" ")
    d = d.merge(x, on="industry_bea", how="outer", validate="m:1", indicator=True)
    assert (d._merge == "both").all(), "an industry without a partner in the crosswalk"

    money = ["bea_vadded", "bea_comp", "bls_L_inc", "bls_K_inc"]
    assert not d[money + ["bls_R_full", "bls_W_adj"]].isna().any().any(), "missing values in the industry accounts"
    a = d.groupby(KEY)[money].sum()                                                     # 125-129
    d["wR"] = d.bls_K_inc.clip(lower=0)                                                 # 131-135
    a = a.join(wmean(d, "bls_R_full", "wR"), how="outer").join(wmean(d, "bls_W_adj", "bls_L_inc"), how="outer")
    assert not a.isna().any().any()
    a = a.reset_index().sort_values(KEY).reset_index(drop=True)                         # 146-150
    g = a.groupby("consolidated_bea")
    assert (g.year.min() == 1987).all() and (g.year.diff().dropna() == 1).all(), "a gap in the years"

    vadded, wages = f32(a.bea_vadded), f32(a.bea_comp)                                  # 151-154
    wbill_us = f32(wages.groupby(a.year).transform("sum"))                              # 160
    labsh = f32(wages / vadded)                                                         # 167
    base = labsh.groupby(a.consolidated_bea).transform("first")                         # 169
    logW, logR, lnls = f32(np.log(a.bls_W_adj)), f32(np.log(a.bls_R_full)), f32(np.log(labsh))   # 172-176
    lag = lambda s: s.groupby(a.consolidated_bea).diff()
    sub = f32((1 - float(sigma)) * (1 - base) * (lag(logW) - lag(logR) - GROWTH))        # 178
    if not substitution:
        sub = sub * 0
    a["task"] = f32(lag(lnls) - sub)                                                    # 180

    def window(h):                                                                      # 187, 204 (rangestat)
        return (a.groupby("consolidated_bea").task.rolling(2 * h + 1, center=True, min_periods=1).mean()
                .reset_index(level=0, drop=True))
    for name, s in (("1yr", a.task), ("5yr", window(half_window)), ("10yr", window(5))):  # 190-210
        a["task_negative_" + name] = f32(s.clip(upper=0).fillna(0))     # min(missing, 0) is 0 in Stata
        a["task_positive_" + name] = f32(s.clip(lower=0).fillna(0))
    a["indwts"] = f32(wages / wbill_us)                                                 # 212
    cols = [f"task_{p}_{n}" for p in ("negative", "positive") for n in ("1yr", "5yr", "10yr")]
    g = a.groupby("consolidated_bea")                                                   # 213
    out = g[cols].sum().join(g.task.sum().rename("task_content_i")).join(f32(g.indwts.mean()))
    return out.reset_index()
