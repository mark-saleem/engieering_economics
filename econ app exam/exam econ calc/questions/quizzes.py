from questions.registry import Q


# ---------------------------------------------------------------- Quiz 1
Q("Quiz 1", "Question 1", "Compound Interest with Nominal Rate",
  """Amanda wants to make a withdrawal of _____$ exactly _ years from today. The bank is offering a GIC (Guaranteed Investment Certificate) with annual interest rate of __%, compounded ________. How much should Amanda deposit today in order to reach her goal?""",
  {"solve": "P", "F": "30000", "r": "5", "m": "12", "yrs": "5"},
  check="Original numbers: $23,376.16  (other choices were 23,505.78 / 24,595.33 / 29,335.22).")


Q("Quiz 1", "Question 2", "Compound Interest with Nominal Rate",
  """Today, Alex deposits _____$ in a GIC which pays annual interest rate of __%, compounded ________. How much does Alex expect to accumulate by the end of _ years?""",
  {"solve": "F", "P": "30000", "r": "6", "m": "365", "yrs": "2"},
  check="Original numbers: $33,824.57  (other choices were 31,987.44 / 32,996.58 / 34,785.61).")


Q("Quiz 1", "Question 3", "Compare Nominal Rates (EAR)",
  """Anne is trying to secure a car loan for the new car she intends to buy after her graduation. The amount she wants to borrow is _____$ CDN. Based on her research about the market, the following 2 financial institutions are to be considered and compared:
  - Sun Bank's car loan program, with nominal annual rate of __%, but compounded ________.
  - Moon Bank's car loan program, with nominal annual rate of __%, but compounded ________.
First, calculate the Effective Annual Rate (EAR) for the Sun Bank.
Second, calculate the Effective Annual Rate (EAR) for the Moon Bank.
Finally, based on the EAR between the Sun Bank and the Moon Bank, which Bank should Anne select in order to minimize the cost of borrowing?""",
  {"rs": "7.25, 7.00", "ms": "2, 365", "goal": "Lowest", "P": "30000", "yrs": "1"},
  tip="Option 1 = Sun Bank, Option 2 = Moon Bank. The 'amount owed after years' line only matters if you also want a balance.",
  check="Original numbers: Sun EAR = 7.3814%, Moon EAR = 7.2501%  ->  select the Moon Bank.")


# ---------------------------------------------------------------- Quiz 2
Q("Quiz 2", "Question 1", "DBD Rate that Matches SLD",
  """Windsor Tool Inc. has purchased a new 300-ton press machine which costs _____$. The accounting department estimates that the life of this machine to be exactly _ years and the salvage value at the end of the _-th year to be _____$.
First, using the Straight-Line Depreciation (SLD) method, what is the book value of this press machine at the end of year _?
Second, if we use the Declining Balance Depreciation (DBD) method, we find that the book value at the end of year _ is the same as using the SLD method. Based on this information, what is the depreciation rate d = ?""",
  {"P": "600000", "S": "100000", "N": "10", "n": "6"},
  check="Original numbers: Book value (SLD, end of year 6) = $300,000;  d = 10.9101%.")


Q("Quiz 2", "Question 2", "Net Sum at Time T (varying rates)",
  """Based on the following Cash Flow Diagram with various period interest rates (as shown in the diagram), find the Net Sum as of Period _, i.e., F_ = ?
   Cash flows:  t=0 pay _____$ ;  t=3 receive _____$ ;  t=7 pay _____$ ;  t=8 receive _____$
   Period rates:  periods 1-3: __% ;  periods 4-6: __% ;  periods 7-8: __%""",
  {"cf": "-3000, 0, 0, 5000, 0, 0, 0, -3000, 6000", "rates": "3, 3, 3, 7, 7, 7, 8, 8", "T": "6"},
  tip="Rates read off the diagram: 3%, 3%, 3%, then 7%, 7%, 7%, then 8%, 8% (periods 1 to 8).",
  check="Original numbers: F6 = $4,475.56  (other choices were 4,203.61 / 4,302.14 / 4,574.47 / 4,633.32).")


# ---------------------------------------------------------------- Quiz 3
Q("Quiz 3", "Question 1", "Annuity Segments, Value at Time T",
  """According to the cash flows given below (also shown in the Cash Flow Diagram), find the Net Sum according to the time periods specified. Interest rate is given as __% per year (period).
   Years 0 to _       No Cash Flow
   Years _ to _       _____$ per year
   Years _ to _       No Cash Flow
   Years _ to _       _____$ per year
   Years _ to _       No Cash Flow
First, find Net Sum at the end of Year _ (i.e., P_ = ?)
Second, find the Net Sum at the end of Year _, (i.e., F_ = ?)""",
  {"i": "5", "amts": "10000, 20000", "ss": "6, 31", "es": "20, 45", "Ts": "2, 55"},
  check="Original numbers: P2 = $142,623.28;  F55 = $1,893,298.30.")


Q("Quiz 3", "Question 2", "Capital Recovery Cost",
  """A new injection molding machine cost ABC-Plastic _____$ today. It can be used for _ years. At the end of the _th year, it can be sold to the open market for _____$. If the annual interest rate is __%, what Net Annual Savings are needed to justify this purchase?""",
  {"P": "600000", "S": "150000", "N": "8", "i": "6", "B": "0"},
  check="Original numbers: Annual savings should be more than $81,468.")


# ---------------------------------------------------------------- Quiz 4
Q("Quiz 4", "Question 1", "Loan Payment & Payoff Time",
  """Your company has received a _____$ loan for the purchase of a new 6-axis CNC machining center. The interest rate for this loan is __% per year. Your company initial plan is to pay off this loan in exactly _ years with _ equal annual payments made at the end of the _ years.
Check the Screen for the complete question and answer the following.
[The on-screen part was not in the files. The answer choices show it asks for:]
   - Annual Payment (_ equal payments) = ?
   - Payback in how many years  (paying _____$ per year)?
   - Last Payment (when paying _____$ in the earlier years) = ?""",
  {"P": "700000", "r": "9", "m": "1", "Np": "15", "A": "100000"},
  tip="The $100,000 per year is taken from the wording of the answer choices ('Last Payment when pay $100,000 earlier years'). "
      "If the on-screen question uses another payment, type it into 'Payment you actually make'.",
  check="Original numbers: Annual payment = $86,842;  payback in 12 years;  last payment = $54,791.44.")


Q("Quiz 4", "Question 2", "Bond Price",
  """A bond with a face value of _____$ pays a coupon rate of __% per quarter. This bond will mature in _ years (_ quarters) and the first interest payment is exactly one quarter from now. The annual interest rate is __%, compounded ________. With those information, find the Present Worth (PW) of this bond.""",
  {"face": "10000", "cr": "1", "crp": "Per coupon period", "m": "4", "yrs": "25", "npay": "100", "mr": "8", "mrp": "Per year", "first": "End"},
  tip="Coupon 1% per quarter -> '...the coupon rate above is: Per coupon period'. 25 years = 100 quarters ('Number of coupon payments' = 100, "
      "or leave it 0 and type 25 years). Market rate 8% compounded quarterly -> 8, Per year (nominal). First coupon = 'End of period 1'.",
  check="Original numbers: PW = $5,690.10  (other choices were 7,845.00 / 12,581.30 / 13,151.45 / 16,302.90).")


# ---------------------------------------------------------------- Quiz 5
Q("Quiz 5", "Question 1", "Capital Recovery Cost",
  """A new injection molding machine cost ABC-Plastic _____$ today. It can be used for _ years. At the end of the _th year, it can be sold to the open market for _____$. If the annual interest rate is __%, what Net Annual Savings are needed to justify this purchase?""",
  {"P": "800000", "S": "150000", "N": "8", "i": "9", "B": "0"},
  check="Original numbers: Annual savings should be more than $130,935.5.")


Q("Quiz 5", "Question 2", "Quarterly Gradient",
  """Amanda has opened an investment account for her family that guarantees annual interest rate __%, compounded ________.
She plans to deposit _____$ a quarter from today (end of the 1st quarter). Subsequent quarterly deposits will increase by _____$ per quarter for a total of _ years (_ quarterly deposits as an arithmetic gradient series with G=_____$). The last deposit at the end of year _ (end of quarter _) will be _____$ + (_____ x _).
Amanda will stop adding fund to this account after _ years and she will start the 1st annual withdrawal at the end of Year _ in the amount of X dollars.
She will empty the account by making _ annual withdrawals at the end of year _, _, etc. Last annual withdrawal will be made at the end of year _. These _ annual withdrawals will increase by __% annually, i.e., X for year _, X(1+__%) for year _, X(1+__%)^2 for year _, ... and X(1+__%)^_ for year _.
First, find out how much has been accumulated at the end of Year _ (right after the _th quarterly deposit).
Second, find the value for X, the amount of the first annual withdrawal at the end of year _.""",
  {"r": "6", "m": "4", "A1": "12000", "G": "600", "Nq": "60", "g": "2", "Nw": "15"},
  tip="Quarterly deposits are an arithmetic gradient (A' = first deposit, G = increase); the withdrawals are a geometric gradient "
      "that starts at X one year after the last deposit.",
  check="Original numbers (answer key): accumulated 2,603,173.8;  X = 239,739.2.  Press 'Solve with: TABLES' to reproduce the key "
        "(2,603,173.80 and 239,738.49); exact equations give 2,603,161.89 and 239,737.40.")
