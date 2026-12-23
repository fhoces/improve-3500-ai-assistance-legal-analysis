# Code for the results of "AI Assistance in Legal Analysis: An Empirical Study"

Jonathan H. Choi and Daniel Schwarcz, 73 Journal of Legal Education 384 (2025), https://scholarship.law.umn.edu/faculty_articles/1155.
The authors published the paper, without data or code. This folder holds code written from the paper. What was added and how it was checked: [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

Main output: with GPT-4, students gained 28.9 percentile points on the multiple-choice part of an exam (Table 1).

- **From exam scores.** The code goes from scores to Table 1. The scores are not public, so this part ran only on made-up files.
- **From the figures.** The paper draws one dot per student. From these dots the last steps of the code give 28.86, and the rest of Table 1. Nine of the 32 students of the multiple-choice part are hidden behind other dots and were placed with the curves of Figure 5.

## Files

- `code/analysis.py`: grading correction, percentiles, Table 1 with bootstrap intervals, Table 2, minutes spent.
- `code/read_figures.py`: reads the dots of Figures 4 and 15 to 17 and the curves of Figures 5 to 7 off the PDF.
- `code/from_figures.py`: finds how many students stand behind each dot, computes Table 1 and compares it.
- `test/run_tests.py`: tests on made-up files, deleted at the end. Result in `test/RESULT.txt`.
- `inputs/printed_table1.csv`: the printed Table 1. `inputs/SOURCES.tsv`: the paper, its address and sha256.
- `out/checks.txt`: the comparison. `out/table1_from_figures.csv`: Table 1 from the dots. `out/choices.tsv`: every choice.
- `out/fig/` is made by the first command below. It holds what is read off the figures and is not included here.

## Run

Python 3.11, numpy 1.26.4, pandas 2.2.3, scipy 1.13.1, PyMuPDF 1.27.2. Download the paper as `paper.pdf`, then from this folder:

    python3 code/read_figures.py paper.pdf out/fig
    python3 code/from_figures.py out/fig inputs/printed_table1.csv out
    python3 test/run_tests.py
    python3 code/analysis.py data result

The last line needs the authors' scores. Switches, default first: `percentile=at_or_below|below`, `interval=bca|percentile`, `draw=pairs|apart`, `sd=sample|population`, `factor=yes|no`, `draws=50000`, `seed=20261223`.

## The files `analysis.py` reads

The authors' own layout is not known here. A first line that starts with # is a comment.

| File | Columns |
|---|---|
| `class_2023.csv` | course, part, student, score: every student of the 2023 class on the real exam |
| `exam_2022.csv` | course, part, score, regrade: every exam of 2022, with the second grade given in 2023 (empty if none) |
| `study.csv` | course, part, writer, kind, score: the exams of the study. kind is `assisted` (writer is the student) or `ai` (writer is the prompt) |
| `time.csv`, optional | course, student, real, assisted: minutes |

The scores are the authors'. The paper names no way to ask for them.
