CATS = ["Answer Finder", "Final Exam", "Tutorials", "Basics", "Gradients", "Capital & Rates", "Loans & Bonds", "Comparison", "Other"]


# Importing the modules registers their calculators (order inside a category = order on the menu).
from calculators import basics, gradients, capital_rates, loans_bonds, comparison, other, answer_finder, final_exam  # noqa: E402,F401
from engine.model import CALCS  # noqa: E402,F401
