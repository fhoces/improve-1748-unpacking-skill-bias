# Improvement of "Unpacking Skill Bias: Automation and New Tasks" (Acemoglu and Restrepo)

NBER Working Paper 26681, 2020. Published in AEA Papers and Proceedings 110, 2020.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors posted their data
and their code, but the code needs Stata. This work translates to Python the measure of automation, from the industry accounts, and the
regressions of Table A.2 for 1987 to 2016. The main coefficient is 0.800 (standard error 0.152), as printed. The Census shares are used as the
authors published them. Everything is in `improved/`. It holds none of the authors' files.

## Where to get the original materials

- **The paper**: https://www.nber.org/papers/w26681. Published version: https://doi.org/10.1257/pandp.20201063.
- **The authors' data and code** (public, no sign-in): https://economics.mit.edu/sites/default/files/inline-files/Acemoglu_Restrepo_SBTC_PP.zip,
  listed on https://economics.mit.edu/people/faculty/daron-acemoglu/data-archive. Files and checksums: `improved/inputs/SOURCES.tsv`.
- **The journal's replication record**: https://doi.org/10.3886/E120425V2. Its files were not compared with the package above.

## Running

Download the archive and unpack it. The inputs folder is the one that holds `raw_data`, `xwalks`, `clean_data` and `tables`. Then, from the
folder `improved/`:

```
python3 code/run_all.py <inputs folder>
```

Python 3.11 with numpy and pandas. It takes a few seconds. One line says NOT MET, as the report explains. It does not change the exit code.
The result of every check is in `improved/out/checks.txt`.
