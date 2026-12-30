# Improvement report: automation and the demand for college workers, in Python

| | |
|---|---|
| Study | Unpacking Skill Bias: Automation and New Tasks |
| Authors | Daron Acemoglu and Pascual Restrepo, 2020 |
| Version used | NBER Working Paper 26681, January 2020, with its appendix, https://www.nber.org/papers/w26681. Published in AEA Papers and Proceedings 110, 356-361, https://doi.org/10.1257/pandp.20201063 |
| Census score before | 3 of 6: code and data are public, and the code needs Stata, a licensed program |
| Census score after | 5 of 6: the main result runs again with free software from the files the authors published; marks "our translation; industry accounts from the authors' raw file; Census shares as shipped" |
| Date | 24 December 2026 |
| Done by | Claude Opus 5.6 (claude-opus-5-6), under the census project's improvement protocol |
| Cost | 3.26 dollars at API list prices: 1.79 for the searches, the code and its checks and 1.47 for the second check and this repository |

## 1. Summary

The authors published their data and their Stata code, but the code runs only with a Stata licence. This improvement translates to Python the step that measures automation from the industry accounts and the regressions of Table A.2 for 1987 to 2016. The main result, 0.800 with a standard error of 0.152 (Table A.2, panel D, column 1), comes out as 0.7999956 with 0.1518391, both with the authors' automation file and with the one computed here.

## 2. What the authors published

- A replication package on the first author's data page (https://economics.mit.edu/people/faculty/daron-acemoglu/data-archive), fetched on 22 December 2026. It holds six Stata programs, the industry accounts, the processed files, and the tables and figures.
- The Census and American Community Survey records are not in the package. Its readme says so. The industry totals made from them are there.
- A deposit on openICPSR, project 120425, version 2 (https://doi.org/10.3886/E120425V2). The site refused an automatic request on 22 December 2026, so its files were not compared with the package.
- The article's page at the publisher refused an automatic request on 22 December 2026. The working paper was used.
- Searches on GitHub, Zenodo, OSF and Hugging Face on 22 December 2026 returned nothing. Harvard Dataverse refused the request.

## 3. What was improved

**The measure of automation** (`code/task_content.py`). It reads yearly accounts of 61 industries for 1987 to 2016 and adds them up to 49 groups. For each group and year it splits the change of the labor share into a part explained by the prices of labor and capital and a rest, the change in tasks. Five-year averages of that rest are added up over the period. The losses are automation and the gains are new tasks ("reinstatement"). This translates the second half of the authors' `clean_industry_data.do`.

**The regressions** (`code/regressions.py`). They relate the change in the demand for college workers against high school workers to these two measures, across 44 industry groups. This translates the parts of `analysis_87_17.do` behind Table A.2, panels D to F (wages, hours, workers), and Table A.4, panels A to C (other ways to measure automation).

**The checks** (`code/run_all.py`). One command runs everything, twice: with the authors' automation file and with ours. It compares each number with the authors' stored files and with the printed tables.

## 4. How it was checked

All results are in `out/checks.txt`, each with its pair of numbers.

- **Rule set before the first run.** The main coefficient must be 0.800 at three decimals with the authors' automation file. With ours it must be within 4 percent and round to 0.80. Result: 0.7999956 with both. Passed.
- **Main regression.** Standard error 0.1518391 against 0.152. R squared 0.3100 against 0.31. Industries 44 against 44.
- **The measure of automation.** Our file against the authors' file, 49 groups and 8 columns: no difference in any cell. The same result comes out when the authors' processed files are removed from the folder first.
- **Table A.2, 1987 to 2016.** All 114 numbers of panels D, E and F agree with the authors' stored tables and with the printed table, with either automation file.
- **Table A.4, panels A to C.** All 84 printed numbers agree. This check was added after the first run.
- **The text.** A 10 percent increase in displacement goes with 8.00 percent more relative demand (the paper says 8). Average displacement is 15.99 percent (16) and average reinstatement 10.33 percent (10).
- **One comparison not met.** The package also has a file of the measures for an elasticity of 1 between capital and labor. Ours differs from it. In the package this file holds the same numbers as the one for 0.8, and the printed Table A.4 agrees with ours. The main result does not use this file, and the comparison was not part of the rule.
- **Tests that must fail.** No weights gives 0.706. No industry left out gives 0.500. The measure without the part explained by prices, and with three years in place of five, are both far from the authors' file. None passes.
- **Second check.** A new agent wrote its own version in R before it opened this code: 0.799995 with 0.151839. With Stata's single precision it also gives no difference from the authors' file in any cell; in double precision the largest difference is 0.0000004. Six errors planted in the code and two changed data cells were all caught (`log/planted_errors.txt`).
- **Clean copy.** A run from a new folder gave identical output files. With one input removed, the program stops and names the file.

Stata itself was not run.

## 5. What it does not do

- It does not rebuild the outcome from the Census records. The wages, hours and workers by education and industry are used as the authors published them. This is why the score is not 6.
- It does not rebuild the industry accounts from the statistical agencies' own files. No program in the package makes that file.
- It does not cover 1947 to 1987 (Table A.2, panels A to C, and Table A.3), Table A.4, panels D to F, the figures, or the model and its productivity calculation (Table A.1).
- It does not show that automation causes the change in demand. The result is an association across 44 industries.
- It says little about artificial intelligence. The measure covers all automation from 1987 to 2016.

## 6. Choices the paper does not state

The full list is in `out/choices.tsv`. The ones that matter:

- **Which number is the main one.** The abstract prints no number. The census project took the first regression for the recent period, which the text of the paper cites as "8%".
- **The elasticity.** The program uses a setting that the package does not define. We took the value of its loop, 0.8, which is also the value in the paper.
- **The labor share in the price term.** The formula in the paper has the share with a year index. The program uses the share of the first year, and so do we. With the share of the year before the result would be 0.789, and with the current year 0.867 (`out/other_readings.tsv`).
- **Precision.** Stata stores new variables with about seven digits, and we do the same. With full precision the result is 0.7999954.
- **Industries.** The authors leave out four groups that depend on commodity prices. A fifth, pipelines, drops out because the 2014 Census file has no row for it. That leaves the 44 of the paper.

## 7. How to get the data

Download https://economics.mit.edu/sites/default/files/inline-files/Acemoglu_Restrepo_SBTC_PP.zip (7.2 MB, no sign-in) and unpack it. The folder that holds `raw_data`, `xwalks`, `clean_data` and `tables` is the inputs folder. The nine files that the program reads, with their checksums, are in `inputs/SOURCES.tsv`. This repository holds no data and no file of the authors.

## 8. How to run it

Python 3.11 with numpy 1.26 and pandas 2.2. The run takes a few seconds. From the folder `improved/`:

    python3 code/run_all.py <inputs folder>

The command prints the checks and writes the results to `out`. It stops with a message if a file is missing. One line says NOT MET: it is the file for an elasticity of 1 described in section 4. It does not change the exit code. This exception was added after the first run. Any failed check gives exit code 1.

`python3 test/other_readings.py <inputs folder>` prints the results of section 6.

## 9. Files

- `code/run_all.py`: runs everything. `code/task_content.py`: the measure of automation. `code/regressions.py`: the regressions. `code/common.py`: reading, precision and the estimator.
- `code/printed_table_a2.tsv`, `code/printed_table_a4.tsv`: the printed numbers. `test/make_printed_table.py` reads them from the PDF of the paper (needs PyMuPDF).
- `test/other_readings.py`: the main number under other readings.
- `inputs/SOURCES.tsv`: files, addresses and checksums.
- `log/frozen.txt`: what was fixed before the first run, and what was added after it. `log/first_run.txt`: the first run. `log/clean_copy.txt`: the run from a new folder. `log/planted_errors.txt`: the planted errors of the second check.
- `out/checks.txt`: every check with its pair of numbers. `out/table_a2_1987_2016.tsv` and `out/table_a4_panels_a_to_c.tsv`: our numbers beside the printed ones. `out/block1_differences.tsv`: the largest difference in each column of the measures. `out/other_readings.tsv`, `out/choices.tsv`: the choices.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change.
