"""Shared helpers: reading the authors' files, Stata's single precision, weighted least squares."""
import os
import sys
import numpy as np
import pandas as pd

SIGMAS = ("0.8", "1.0")          # the loop of clean_industry_data.do, line 16
GROWTH = 0.0146                  # clean_industry_data.do, line 12
FILES = (["raw_data/panel_beaNAICS.dta", "xwalks/industry_xwalk_census_bea.dta",
          "clean_data/industry_sbtc_1990.dta", "clean_data/industry_sbtc_2014.dta"]
         + [f"clean_data/task_content_bea_1987_2017_{s}.dta" for s in SIGMAS]
         + [f"tables/table_main_8717_bea_s08_5yr_{v}.tex" for v in ("wbill", "hours", "heads")])


def check_inputs(folder):
    missing = [f for f in FILES if not os.path.isfile(os.path.join(folder, f))]
    if missing:
        sys.exit("STOP: these files are not in the inputs folder " + folder + ":\n  " + "\n  ".join(missing))


def read(folder, name):
    return pd.read_stata(os.path.join(folder, name), convert_categoricals=False)


def f32(x):
    """Stata's 'generate' computes in double precision and stores in single precision."""
    return x.astype("float32").astype("float64")


def ols(y, X, w=None):
    """Weighted least squares with a constant and HC1 errors, as 'regress y X [aweight=w], robust'.
    Rows with a missing value or a weight that is not above zero are left out."""
    X = np.column_stack([X, np.ones(len(y))]).astype(float)
    y = np.asarray(y, float)
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    keep = np.isfinite(y) & np.isfinite(X).all(axis=1) & np.isfinite(w) & (w > 0)
    y, X, w = y[keep], X[keep], w[keep]
    n, k = X.shape
    w = w * n / w.sum()
    inv = np.linalg.inv(X.T @ (X * w[:, None]))
    b = inv @ (X.T @ (w * y))
    e = y - X @ b
    s = X * (w * e)[:, None]
    V = inv @ (s.T @ s) @ inv * n / (n - k)
    r2 = 1 - (w * e**2).sum() / (w * (y - np.average(y, weights=w)) ** 2).sum()
    return {"b": b[:-1], "se": np.sqrt(np.diag(V))[:-1], "n": n, "r2": r2}
