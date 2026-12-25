"""Block 2: Table A.2, panels D, E and F, and Table A.4, panels A to C. Translation of analysis_87_17.do, lines 185 to 390.
Line numbers in the comments are those of that file."""
import numpy as np
import pandas as pd
from common import read, f32, ols

PANELS = {"D": "wbill", "E": "hours", "F": "heads"}
GROUPS = {"all": "", "men": "male_", "women": "female_", "a25_34": "a25_34_", "a35_64": "a35_64_"}
COLUMNS = {1: ("all", ["automation"]), 2: ("all", ["reinstatement"])}
COLUMNS.update({i: (g, ["automation", "reinstatement"])
                for i, g in ((3, "all"), (4, "men"), (5, "women"), (6, "a25_34"), (7, "a35_64"))})
EXTRACTIVE = ["Mining", "Oil and gas extraction", "Petroleum and coal products", "Agriculture and farming"]


def outcomes(folder):
    d = read(folder, "clean_data/industry_sbtc_1990.dta").merge(                        # 186-187
        read(folder, "clean_data/industry_sbtc_2014.dta"), on="consolidated_bea", how="outer", validate="1:1")
    out = d[["consolidated_bea"]].copy()
    for v in PANELS.values():
        for g, tag in GROUPS.items():
            r = {}
            for y in (1990, 2014):                                                      # 194-203: some college, half each
                c, s, h = (d[f"{v}_{e}_{tag}{y}"].astype(float) for e in ("college", "somecollege", "highschool"))
                r[y] = f32(np.log((c + 0.5 * s) / (h + 0.5 * s)))
            out[f"{v}_{g}"] = f32(r[2014] - r[1990])                                    # 214-224
    return out


def table(folder, tasks, drop_extractive=True, weighted=True):
    """The last two arguments exist only for the tests that must fail."""
    d = outcomes(folder).merge(tasks, on="consolidated_bea", how="outer", validate="1:1")   # 234
    d["automation"], d["reinstatement"] = f32(-d.task_negative_5yr), f32(d.task_positive_5yr)   # 240-241
    if drop_extractive:
        d = d[~d.consolidated_bea.isin(EXTRACTIVE)]                                     # 289-292
    rows = []
    for p, v in PANELS.items():                                                         # 326-346
        for c, (g, xs) in COLUMNS.items():
            m = ols(d[f"{v}_{g}"], d[xs].to_numpy(), d.indwts if weighted else None)
            for x, b, se in zip(xs, m["b"], m["se"]):
                rows += [(p, c, x, "b", b), (p, c, x, "se", se)]
            rows += [(p, c, "", "n", m["n"]), (p, c, "", "r2", m["r2"])]
    return pd.DataFrame(rows, columns=["panel", "column", "term", "statistic", "value"])


def robustness(folder, by_sigma):
    """Table A.4, panels A to C (industry accounts). Lines 240-246, 270-276 and 361-379. The weights are those of the 0.8 file."""
    y, rows = outcomes(folder), []
    weights = by_sigma["0.8"][["consolidated_bea", "indwts"]]
    for p, sigma, window in (("A", "1.0", "5yr"), ("B", "0.8", "10yr"), ("C", "1.0", "10yr")):
        d = y.merge(by_sigma[sigma].drop(columns="indwts"), on="consolidated_bea", how="outer", validate="1:1").merge(
            weights, on="consolidated_bea", how="outer", validate="1:1")
        d["automation"], d["reinstatement"] = f32(-d["task_negative_" + window]), f32(d["task_positive_" + window])
        d = d[~d.consolidated_bea.isin(EXTRACTIVE)]
        for c in range(1, 7):
            v, xs = ("wbill_all", "hours_all")[c > 3], COLUMNS[(c - 1) % 3 + 1][1]
            m = ols(d[v], d[xs].to_numpy(), d.indwts)
            for x, b, se in zip(xs, m["b"], m["se"]):
                rows += [(p, c, x, "b", b), (p, c, x, "se", se)]
            rows += [(p, c, "", "n", m["n"]), (p, c, "", "r2", m["r2"])]
    return pd.DataFrame(rows, columns=["panel", "column", "term", "statistic", "value"])


def used(folder, tasks):
    """Which industry groups enter column 1 of panel D, and the averages the paper reports on page A-18."""
    d = outcomes(folder).merge(tasks, on="consolidated_bea", how="outer", validate="1:1")
    k = d[~d.consolidated_bea.isin(EXTRACTIVE)]
    return (len(d), sorted(k[k.wbill_all.isna()].consolidated_bea),
            np.average(-k.task_negative_5yr, weights=k.indwts), np.average(k.task_positive_5yr, weights=k.indwts))
