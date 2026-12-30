# Improvement report: AI Assistance in Legal Analysis

| | |
|---|---|
| Study | AI Assistance in Legal Analysis: An Empirical Study |
| Authors | Jonathan H. Choi and Daniel Schwarcz, 2025 |
| Version used | 73 Journal of Legal Education 384 (2025), https://scholarship.law.umn.edu/faculty_articles/1155 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code now exists, and the exam scores it starts from are not public; mark "our code" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 3.98 dollars at API list prices: 2.60 for the searches, the code and its checks and 1.38 for the second check and this repository |

## 1. Summary
The authors published the paper, without code or the students' scores. This repository adds code, written from the paper, from exam scores to the gains with GPT-4. Its last steps also run on the students' points drawn in the paper's figures and give a gain of 28.86 percentile points against the printed 28.9. A score of 3 means that code exists, not that the study has been re-run from the exam scores.

## 2. What the authors published
The paper only. Searched for more on 23 December 2026:
- The first author's page of papers links replication code for six other papers and none for this one. The first author's GitHub account holds code for other papers only.
- The second author's page, the journal's page, DataCite (which covers Harvard Dataverse, openICPSR, Zenodo and Dryad), Zenodo, Crossref, GitHub and one web search: nothing.
- Refused the script: the first author's law school page. Not asked: OSF, which refuses scripts. Not opened: SSRN, which holds an earlier edition.

## 3. What was improved
- `code/analysis.py`: the correction for harsher or softer grading, the percentiles, Table 1 with its bootstrap intervals, Table 2 and the minutes spent.
- `code/read_figures.py` and `code/from_figures.py`: the students' points, read off the paper's own figures, and Table 1 computed from them.

## 4. How it was checked
- 30 tests on made-up files, all passed. The values equal a second calculation, and the intervals equal those of scipy.
- The points. Figures 15 to 17 draw one dot per student: percentile without AI against the gain. All 32 students of the essay and all 16 of Insurance Law can be seen. In the multiple-choice part, 23 dots stand for 32 students. The curves of Figure 5 say how many share a value. All ways to place the other nine were tried, and the best is 10 times closer to the curve without AI than the next, and 18 times closer to the curve with GPT-4. The printed table was not used.
- The gain depends on this placement. With the two next best placements for each curve it would be 28.6, 28.7, 29.0 or 29.1, and none of these rounds to 28.9 (`out/checks.txt`).
- Table 1 from these points (`out/checks.txt`):

| | Computed | Printed |
|---|---|---|
| Multiple choice, without AI | 59.11 | 59.1 |
| Multiple choice, with GPT-4 | 87.96 | 88.0 |
| **Multiple choice, gain** | **28.86** (20.1 to 38.6) | **28.9** (20.3 to 38.4) |
| Essay, gain | 3.50 (-6.8 to 15.2) | 3.5 (-6.7 to 15.3) |
| Insurance Law, gain | -1.27 (-9.4 to 7.3) | -1.3 (-9.7 to 7.7) |

- Of the 18 values of Table 1, 17 round to the printed one. The other, a change in standard deviation, is -4.33 against -4.4. The printed one equals the difference of the two rounded values.
- The rule, set before the calculation, was: within 4 percent, and rounding to 28.9. The second part matters, because counting each visible dot as one student gives 27.83, which is within 4 percent and wrong.
- Fell short: the intervals as first planned. Plain percentiles of the draws put 14 of the 36 ends within half a point. The bias-corrected and accelerated interval puts all 36 there. It was chosen after the comparison, so the agreement of the intervals is not a blind test. The gains do not depend on it.
- A second check by another agent (Claude Opus 5.6) repeated every run with the same results. It fitted the curves of Figure 5 again without fixing the bandwidth, the total or whole numbers of students. The fit came within 0.4 of a student of the same number at every value, and rounds to it. The check corrected the range of the gain under other placements, which had left out the higher values, and one interval end in the table above.

## 5. What it does not do
- It does not go from exam scores to percentiles on real data. That step ran only on made-up files.
- The points are the authors' own results, as drawn: percentiles, not exam scores. Under the census rule, a last step run on values read off a published figure gives level 3.
- The points are not all visible. Of the 80 pairs of percentiles behind Table 1, 71 have a dot of their own. The other nine, all in the multiple-choice part, are inferred from Figure 5.
- It does not run GPT-4 on the exams, which are not public, and does not compute letter grades or the fitted curve of Figure 4.
- It does not judge the design: a comparison of the same students on two exams, with no control group.

## 6. Choices the paper does not state
- The percentile counts the students at or below a score. The figure for Insurance Law supports this: two students share a percentile so high that a strict "below" could not give it to both.
- Figure 17 is read as Insurance Law. Its caption says multiple choice, Introduction to American Law, but it draws 16 students, the number in Insurance Law, and its points match the curves of Figure 7.
- The bootstrap draws students, with both their scores.
- The kind of interval (section 4).
- How many students stand behind a dot. With the next best placements the gain would be between 28.6 and 29.1 (section 4).
- All 13 choices are in `out/choices.tsv`.

## 7. How to get the data
- The exam scores, the exams and the grading guides are held by the authors. The paper names no way to ask for them. They were not requested in this work.
- The figures are in the paper, free to download. The paper is in copyright and is not copied here.

## 8. How to run it
Python 3.11, numpy 1.26.4, pandas 2.2.3, scipy 1.13.1, PyMuPDF 1.27.2. Download the paper and save it as `paper.pdf` in the folder `improved/`. From the folder `improved/`:

    python3 code/read_figures.py paper.pdf out/fig
    python3 code/from_figures.py out/fig inputs/printed_table1.csv out
    python3 test/run_tests.py

The first command makes `out/fig/`, which the second one needs. The third needs no paper.

## 9. Files
Everything is in `improved/`.
- `code/`: the three scripts.
- `test/`: the tests on made-up files and their result.
- `inputs/`: the printed Table 1, typed as the target, and the source of the paper.
- `out/`: the comparison, Table 1 from the points, and the choices. The points themselves are not included.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
