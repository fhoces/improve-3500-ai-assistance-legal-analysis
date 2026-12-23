# Improvement of "AI Assistance in Legal Analysis: An Empirical Study" (Choi and Schwarcz)

73 Journal of Legal Education 384 (2025), https://scholarship.law.umn.edu/faculty_articles/1155.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper by
the census project, that goes from exam scores to the gains with GPT-4 in Table 1. **The code has never run on the exam scores, which are not
published.** Its last steps also run on the students' points drawn in the paper's figures. Everything is in `improved/`. It holds none of the
authors' files, no student scores and no points read off the figures. The numbers of Table 1 are typed in `improved/inputs/` as targets.

## Where to get the original materials

- **The paper** (free to download, in copyright): https://scholarship.law.umn.edu/faculty_articles/1155. The authors published no code and no data
  that we could find. Section 2 of the report lists the places searched.
- **The exam scores, the exams and the grading guides**: held by the authors. The paper names no way to ask for them.

## Running

Python 3.11 with numpy, pandas, scipy and PyMuPDF. From `improved/`, with the paper saved there as `paper.pdf`:

    python3 code/read_figures.py paper.pdf out/fig                              # reads the points and curves off the figures
    python3 code/from_figures.py out/fig inputs/printed_table1.csv out          # Table 1 from the points, about half a minute
    python3 test/run_tests.py                                                   # made-up files, no paper needed

The command for a holder of the scores, and the layout of the input files, are in `improved/README.md`.
