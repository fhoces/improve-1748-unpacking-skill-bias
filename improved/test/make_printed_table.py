"""Reads Table A.2, panels D to F (PDF page 31), and Table A.4, panels A to C (PDF page 33), from the working paper
(NBER 26681) and writes the printed values. python3 test/make_printed_table.py <paper.pdf> <output folder>"""
import re
import sys
import fitz

pdf = fitz.open(sys.argv[1])


def panels(page, letters, automation, reinstatement, last, name):
    text = pdf[page].get_text().split("Notes:")[0]
    out = ["panel\tcolumn\tterm\tstatistic\ttarget"]
    for p in letters:
        part = re.split(r"Panel [A-F]\.", text)[1:]["ABCDEF".index(p)].split("moving averages")[-1]
        v = re.findall(r"\(?-?\d+\.\d+\)?|\b44\b", part)
        blocks = [("automation", "b", automation), ("automation", "se", automation),
                  ("reinstatement", "b", reinstatement), ("reinstatement", "se", reinstatement),
                  ("", "n", range(1, last + 1)), ("", "r2", range(1, last + 1))]
        assert len(v) == sum(len(b[2]) for b in blocks), (p, len(v))
        for term, stat, cols in blocks:
            for c in cols:
                x = v.pop(0)
                assert x.startswith("(") == (stat == "se")
                out.append(f"{p}\t{c}\t{term}\t{stat}\t{x.strip('()')}")
    open(f"{sys.argv[2]}/{name}", "w").write("\n".join(out) + "\n")


panels(30, "DEF", (1, 3, 4, 5, 6, 7), (2, 3, 4, 5, 6, 7), 7, "printed_table_a2.tsv")
panels(32, "ABC", (1, 3, 4, 6), (2, 3, 5, 6), 6, "printed_table_a4.tsv")
