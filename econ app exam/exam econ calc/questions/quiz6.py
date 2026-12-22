"""Post-midterm Quiz 6 questions shown in the user's screenshots."""
from questions.registry import Q


Q("Quiz 6", "Question 1 - AGV common life and AW period", "Quiz 6: common life and AW basis",
  "Stenco Inc. is comparing AGV models with service lives of 4, 6, and 7 years. Find the common replacement period and identify the service-life basis for Model B's annual worth.",
  {"lives": "4, 6, 7", "b_life": "6"},
  tip="The checked choices are 84 years for the common period and 6 years for Model B's AW basis.")

Q("Quiz 6", "Question 2 - choose among four projects", "Rank multiple projects by AW",
  "Four mutually exclusive projects each cost $300,000 with no salvage. Annual benefits and lives: A $73,000 for 6 years; B $76,000 for 7 years; C $75,000 for 8 years; D $70,000 for 9 years. MARR is 5%. Select the largest annual worth.",
  {"P": "300000, 300000, 300000, 300000", "A": "73000, 76000, 75000, 70000",
   "N": "6, 7, 8, 9", "S": "0, 0, 0, 0", "i": "5"},
  tip="The checked answer is Project C.")

Q("Quiz 6", "Question 3 - LaTEC break-even salvage", "Break-even salvage from two cash-flow lists",
  "Datum PCB compares two plasma etching systems using a 5-year study period at 6% MARR. Find the LaTEC salvage value that makes the systems equivalent.",
  {"a": "", "b": "", "i": "6", "t": "5"},
  tip="The screenshots do not include the PowerPoint data table with first costs and annual maintenance costs. Enter each system's cash flows at t=0 through t=5 in the two lists, excluding the unknown LaTEC salvage from Alternative B. The checked answer shown in the screenshot is $324,016.")
