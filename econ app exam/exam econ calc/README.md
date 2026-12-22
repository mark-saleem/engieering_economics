# GENG-3130 Engineering Economics Calculator (PySide6)

    pip install -r requirements.txt
    python main.py

## Layout
| Folder | What is in it |
|---|---|
| `engine/` | Pure Python, no GUI: `finance.py` (factors, table rounding), `parsing.py` (safe `6/12` style input), `formatting.py`, `model.py` (Field / Calc / Out), `diagram.py` (cash-flow data), `session.py` (one open screen: text in, results out) |
| `calculators/` | One file per menu category: `basics`, `gradients`, `capital_rates`, `loans_bonds`, `comparison`, `other`, `answer_finder` |
| `questions/` | `assignments.py` (A1-A5), `quizzes.py` (Q1-Q5), `registry.py`, `search.py` |
| `gui/` | `theme.py` (light/dark), `widgets.py` (cards, diagram painter), `menu_page.py` (Calculators / Assignments / Quizzes tabs), `calc_page.py`, `main_window.py` |
| `tests/` | `test_answers.py` (every question vs brute force, printed quiz keys to the cent, lecture-slide table values), `test_calculators.py` (every calculator vs explicit cash flows with random inputs), `test_gui.py` (headless smoke test), `shots.py` (screenshots) |

To add a calculator: write a `c_xxx(v)` function in the right `calculators/` file and call `reg(...)`.
To add a question: add a `Q(...)` call in `questions/`.

## Final exam additions
The `Exam` menu contains deterministic calculators and a prefilled bank of numerical examples from the post-midterm slides.
The `Tutorials` menu contains guided problems from Tutorials 6-9 with the original numbers pre-filled; you can edit the values
and recalculate. The exam calculators also cover payback, IRR / ERR, replacement life, preventive maintenance, financial
ratios, statement analysis, purchase-intent forecasting, Bass diffusion, and ATAR. These features use fixed formulas and
keyword search; they are not AI or LLM features. The searchable theory glossary PDF is beside `main.py`.

## Keys
Esc menu - Ctrl+R reset - Ctrl+D dark mode - Ctrl+T equations/tables - Ctrl+K continuous (Nominal -> Effective only).
Dark mode and equations/tables choice are remembered between runs.

## Tests
    python tests/test_answers.py
    python tests/test_calculators.py
    QT_QPA_PLATFORM=offscreen python tests/test_gui.py

## Tables mode
"Tables" rounds every factor like the printed Appendix A: 5 significant digits (10.380, 1.3469) and 5 decimals for factors
below 1 (0.01933). With that, the program reproduces the printed quiz keys and lecture-slide values. (A few slide numbers are
hand-rounded in the middle of the calculation, e.g. i0 rounded to 1.25%, and cannot be reproduced by any rule.)
