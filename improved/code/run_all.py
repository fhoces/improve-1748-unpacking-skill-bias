"""Runs everything. python3 code/run_all.py <inputs folder> [<output folder>]
The inputs folder is laid out as the authors' package: raw_data, xwalks, clean_data, tables."""
import os
import re
import shutil
import sys
import numpy as np
import pandas as pd
from common import check_inputs, read, SIGMAS
from task_content import build
from regressions import table, robustness, used, PANELS

HERE = os.path.dirname(os.path.abspath(__file__))
TOL = 1e-6                                   # fixed before the first run
if len(sys.argv) < 2:
    sys.exit("Usage: python3 code/run_all.py <inputs folder> [<output folder>]")
IN = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(HERE, "..", "out")
check_inputs(IN)
os.makedirs(OUT, exist_ok=True)
lines, failed, differs = [], 0, 0


def check(text, ok):
    global failed
    failed += not ok
    lines.append(("PASSED  " if ok else "FAILED  ") + text)


def stored(var):
    """The table file that the authors' estout wrote."""
    rows, term = [], ""
    for ln in open(os.path.join(IN, f"tables/table_main_8717_bea_s08_5yr_{var}.tex")):
        cells = [re.sub(r"[\\\s()]", "", c) for c in ln.split("&")]
        head = cells[0]
        if head in ("Automation", "Reinstatement"):
            term = head.lower()
        t, s = {"Observations": ("", "n"), "R-squared": ("", "r2"), "": (term, "se")}.get(head, (term, "b"))
        rows += [(t, s, c, v) for c, v in enumerate(cells[1:], 1) if v]
    return pd.DataFrame(rows, columns=["term", "statistic", "column", "target"])


def show(v, stat):
    return f"{v:.0f}" if stat == "n" else f"{v:.2f}" if stat == "r2" else f"{v:.3f}"


def compare(res, targets, label):
    m = targets.merge(res, on=["panel", "column", "term", "statistic"], how="outer", validate="1:1")
    assert not m.isna().any().any(), "a cell without a partner in " + label
    m["ours"] = [show(v, s) for v, s in zip(m.value, m.statistic)]
    m["same"] = m.ours == m.target
    return m


def main_cell(res):
    g = lambda t, s: res[(res.panel == "D") & (res.column == 1) & (res.term == t) & (res.statistic == s)].value.iloc[0]
    return g("automation", "b"), g("automation", "se"), g("", "r2"), int(g("", "n"))


def gap(ours, theirs):
    """Largest absolute difference over all industry groups, column by column."""
    a, b = ours.set_index("consolidated_bea").sort_index(), theirs.set_index("consolidated_bea").sort_index()
    assert list(a.index) == list(b.index) and set(a.columns) == set(b.columns)
    return (a - b[a.columns].astype(float)).abs()


# Block 1: our automation measures against the authors' files
lines.append("BLOCK 1. Automation and new tasks from the industry accounts, against the authors' files")
mine, theirs, gaps = {}, {}, []
for s in SIGMAS:
    mine[s], theirs[s] = build(IN, s), read(IN, f"clean_data/task_content_bea_1987_2017_{s}.dta")
    g = gap(mine[s], theirs[s])
    gaps += [(s, c, g[c].max(), g[c].idxmax()) for c in g]
    text = (f"elasticity {s}: {g.shape[0]} industry groups x {g.shape[1]} columns, largest difference {g.max().max():.2e} "
            f"({g.max().idxmax()}, {g[g.max().idxmax()].idxmax()}); allowed {TOL:.0e}")
    if s == "0.8":                           # the file behind the main number
        check(text, g.max().max() <= TOL)
    elif g.max().max() <= TOL:
        lines.append("PASSED  " + text)
    else:                                    # an extra comparison, outside the match rule: reported, not adjusted
        differs += 1
        lines.append("NOT MET " + text + " (extra comparison, outside the match rule)")
same = gap(theirs["0.8"], theirs["1.0"]).max().max()
lines.append(f"        the authors' two files, elasticity 0.8 and 1.0, against each other: largest difference {same:.2e}")
pd.DataFrame(gaps, columns=["elasticity", "column", "largest_difference", "industry_group"]).to_csv(
    f"{OUT}/block1_differences.tsv", sep="\t", index=False, float_format="%.3e")

# Block 2: Table A.2, panels D to F, with the authors' automation file and with ours
tex = pd.concat([stored(v).assign(panel=p) for p, v in PANELS.items()])
paper = pd.read_csv(os.path.join(HERE, "printed_table_a2.tsv"), sep="\t", dtype=str, keep_default_na=False)
paper["column"] = paper.column.astype(int)
a, b = table(IN, theirs["0.8"]), table(IN, mine["0.8"])
lines += ["", "MAIN NUMBER. Table A.2, panel D, column 1, automation"]
for label, r in (("the authors' automation file", a), ("our automation file", b)):
    v = main_cell(r)
    if r is a:
        check(f"with {label}: coefficient {v[0]:.7f} against 0.800 (three decimals)", f"{v[0]:.3f}" == "0.800")
    else:
        check(f"with {label}: coefficient {v[0]:.7f} against 0.800 (within 4 percent, and 0.80 at two decimals)",
              abs(v[0] / 0.8 - 1) <= 0.04 and f"{v[0]:.2f}" == "0.80")
    check(f"with {label}: standard error {v[1]:.7f} against 0.152", f"{v[1]:.3f}" == "0.152")
    check(f"with {label}: R-squared {v[2]:.4f} against 0.31, industries {v[3]} against 44", f"{v[2]:.2f}" == "0.31" and v[3] == 44)

lines += ["", "THE WHOLE TABLE. Coefficients, errors, R-squared and industries at the printed decimals"]
both = []
for source, r in (("authors", a), ("ours", b)):
    for name, t in (("stored table files", tex), ("printed table", paper)):
        m = compare(r, t, name)
        for p in PANELS:
            q = m[m.panel == p]
            check(f"panel {p}, automation file: {source}, against the {name}: {q.same.sum()} of {len(q)} the same", q.same.all())
        if name == "printed table":
            both.append(m.assign(automation_file=source))
pd.concat(both)[["automation_file", "panel", "column", "term", "statistic", "target", "ours", "value", "same"]].to_csv(
    f"{OUT}/table_a2_1987_2016.tsv", sep="\t", index=False, float_format="%.7f")

lines += ["", "TABLE A.4, PANELS A TO C, with our automation files (comparison added after the first run)"]
a4 = pd.read_csv(os.path.join(HERE, "printed_table_a4.tsv"), sep="\t", dtype=str, keep_default_na=False)
a4["column"] = a4.column.astype(int)
m = compare(robustness(IN, mine), a4, "Table A.4")
for p, what in (("A", "elasticity 1, five years"), ("B", "elasticity 0.8, longer window"), ("C", "elasticity 1, longer window")):
    q = m[m.panel == p]
    c = q[(q.column == 1) & (q.term == "automation") & (q.statistic == "b")].iloc[0]
    check(f"panel {p} ({what}), against the printed table: {q.same.sum()} of {len(q)} the same; column 1 {c.value:.7f} against {c.target}",
          q.same.all())
m[["panel", "column", "term", "statistic", "target", "ours", "value", "same"]].to_csv(
    f"{OUT}/table_a4_panels_a_to_c.tsv", sep="\t", index=False, float_format="%.7f")

n, lost, auto, new = used(IN, mine["0.8"])
lines += ["", "THE TEXT OF THE PAPER (pages 8 and A-18), with our automation file"]
v = main_cell(b)
check(f"10 percent more displacement: {10 * v[0]:.2f} percent (error {v[1] / 10:.4f}) against 8 percent (0.015)",
      round(10 * v[0]) == 8 and f"{v[1] / 10:.3f}" == "0.015")
check(f"average displacement {100 * auto:.2f} percent against 16; average reinstatement {100 * new:.2f} percent against 10",
      round(100 * auto) == 16 and round(100 * new) == 10)
lines.append(f"        industry groups: {n}; 4 left out by the authors' rule; without 2014 Census shares: {', '.join(lost)}")

lines += ["", "TESTS THAT MUST FAIL (PASSED here means that the wrong version was caught)"]
w1 = main_cell(table(IN, theirs["0.8"], weighted=False))
check(f"no weights: {w1[0]:.3f}, which is not 0.800", f"{w1[0]:.3f}" != "0.800")
w2 = main_cell(table(IN, theirs["0.8"], drop_extractive=False))
check(f"no industry group left out ({w2[3]} with data): {w2[0]:.3f}, which is not 0.800", f"{w2[0]:.3f}" != "0.800")
g3 = gap(build(IN, "0.8", substitution=False), theirs["0.8"]).max().max()
check(f"block 1 without the substitution term: largest difference {g3:.3f}, over {TOL:.0e}", g3 > TOL)
g4 = gap(build(IN, "0.8", half_window=1), theirs["0.8"])[["task_negative_5yr", "task_positive_5yr"]].max().max()
check(f"block 1 with three years in place of five: largest difference {g4:.3f}, over {TOL:.0e}", g4 > TOL)

lines += ["", "RESULT: " + ("all checks passed" if not failed else f"{failed} check(s) FAILED")
          + (f"; {differs} extra comparison NOT MET (the file for elasticity 1.0, see block 1)" if differs else "")]
open(f"{OUT}/checks.txt", "w").write("\n".join(lines) + "\n")
if os.path.isfile(os.path.join(HERE, "choices.tsv")):
    shutil.copy(os.path.join(HERE, "choices.tsv"), f"{OUT}/choices.tsv")
print("\n".join(lines))
sys.exit(1 if failed else 0)
