"""Column 1 of panel D under two other readings of open points. Not used for any check.
python3 test/other_readings.py <inputs folder>"""
import os
import sys
CODE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code")
sys.path.insert(0, CODE)
import common
from regressions import table

SRC = open(os.path.join(CODE, "task_content.py")).read()
FIRST = 'labsh.groupby(a.consolidated_bea).transform("first")'


def run(old=None, new=None):
    src = SRC
    if old:
        assert src.count(old) == 1
        src = src.replace(old, new)
    space = {}
    exec(src, space)
    t = table(sys.argv[1], space["build"](sys.argv[1], "0.8"))
    t = t[(t.panel == "D") & (t.column == 1)].set_index(["term", "statistic"]).value
    return f"{t['automation', 'b']:.7f}\t{t['automation', 'se']:.7f}"


print("reading\tcoefficient\tstandard_error")
print("as in the authors' code\t" + run())
print("labor share of the year before, in place of the first year\t" + run(FIRST, "labsh.groupby(a.consolidated_bea).shift()"))
print("labor share of the current year, in place of the first year\t" + run(FIRST, "labsh"))
print("block 1 in double precision throughout\t" + run("from common import read, f32, GROWTH",
                                                        "from common import read, GROWTH\nf32 = lambda x: x.astype('float64')"))
