from questions.registry import Q


# ---------------------------------------------------------------- Assignment 1
Q("Assignment 1", "Problem 1", "Compound Interest with Nominal Rate",
  """For a personal investment of _____$ invested in a GIC (Guaranteed Investment Certificate) for _ years at __% interest rate per year (compounded ________), what do you expect to collect (principal plus interest) at the end of the _-th year (first day of the _th year)? Also, identify the Nominal Interest rate per year and the Effective Interest rate per year.
   Nominal Annual Interest Rate = ?
   Effective Annual Interest Rate = ?""",
  {"solve": "F", "P": "100000", "r": "6", "m": "4", "yrs": "5"})


Q("Assignment 1", "Problem 2", "Compare Nominal Rates (EAR)",
  """You are a financial analyst for a mid-sized engineering firm. The company has a surplus of _____$ in its contingency fund and wants to invest it for _ years in a low-risk portfolio. The CFO has narrowed the options down to three different mutual funds, each offering a different nominal return and compounding frequency:
  - Alpha Growth Fund: nominal return of __% per year, compounded ________.
  - Beta Income Fund: nominal return of __% per year, compounded ________ (use a 365-day year).
  - Gamma Bond Fund: nominal return of __% per year, compounded ________.
Part A: For each of the three funds, calculate the Effective Annual Rate (EAR). Show your calculations and round your final EAR values to 3 decimal places (e.g., 8.743%).
Part B: Based on the EARs you calculated, which fund provides the highest effective return?
Part C: Calculate the total value of the _____$ investment after exactly _ years if the company invests in the fund you selected in Part B. Assume that the nominal rate and compounding frequency remain constant over the _ years, and that no additional deposits or withdrawals are made.""",
  {"rs": "8.5, 8.2, 8.7", "ms": "2, 365, 4", "goal": "Highest", "P": "500000", "yrs": "3"},
  tip="Option 1 = Alpha, Option 2 = Beta, Option 3 = Gamma (same order as the lists).")


Q("Assignment 1", "Problem 3", "Compound Interest with Nominal Rate",
  """How much should you invest today at __% interest (compounded ________) to accumulate _____$ in _ years? Perform calculations using the discounting formula.
   Discounting Formula:  P = F / (1+i)^N""",
  {"solve": "P", "F": "1000000", "r": "5.2", "m": "52", "yrs": "30"})


Q("Assignment 1", "Problem 4", "Cash Flow Diagram",
  """Prepare a cash flow diagram based on the following cash flows:
   Time Period (year)    Cash Flow
   t=0                   Receive _____$
   t=1                   Payment of _____$
   t=2                   Payment of _____$
   t=3                   Receive _____$
   t=4                   Receive _____$
   t=5                   Receive _____$
   t=6                   Payment of _____$""",
  {"cf": "1000, -4000, -4000, 5000, 5000, 5000, -6000", "upto": "7"})


# ---------------------------------------------------------------- Assignment 2
Q("Assignment 2", "Problem 1", "Depreciation (SLD and DBD)",
  """(a) Using declining-balance depreciation with d=__%, what is the book value after _ years for an asset costing _____$? What is the depreciation charge in the _th year?
(b) What is the depreciation rate using declining-balance for an asset costing _____$ and having a salvage value of _____$ after _ years?""",
  {"P": "500000", "S": "0", "N": "10", "dsrc": "Given d", "d": "10", "n": "5"},
  tip="Part (a) is set up (d given, year n = 5; 'Charge in the NEXT year' is the 6th-year charge). For part (b) change "
      "'Declining-balance rate d' to 'From salvage value' and type the cost, salvage, life and year n = life.")


Q("Assignment 2", "Problem 2", "DBD Rate that Matches SLD",
  """A machine costs _____$ and has a planned life of _ years, with a salvage value of _____$ (at the end of _ years) using straight-line depreciation. What depreciation rate will result in the same book values, for both the declining-balance and straight-line methods at the end of year _?""",
  {"P": "800000", "S": "200000", "N": "10", "n": "8"})


Q("Assignment 2", "Problem 3", "Compound Interest with Nominal Rate",
  """How much should you invest today (one time deposit) at __% interest (compounded ________) to accumulate _____$ in _ years? Instead of using the discounting formula, first find the factor value (P/F, i, N) = ?
   F = ?        i = ?        N = ?        (P/F, i, N) = ?""",
  {"solve": "P", "F": "250000", "r": "4", "m": "4", "yrs": "15"},
  tip="Press the 'Solve with' button in the top corner to flip between the exact formula and the printed-table factor (P/F, 1%, 60).")


Q("Assignment 2", "Problem 4", "Uneven Cash Flows (any time)",
  """Based on the following cash flow diagram, compute the equivalent net value of these cash flows at n=_ (yr), using i=__% (EAR annually).
   t=0: receive _____$     t=2: receive _____$     t=3: pay _____$     t=5: pay _____$     t=6: receive _____$
   F_ = ?""",
  {"i": "5", "T": "4", "cf": "8000, 0, 20000, -20000, 0, -20000, 25000"})


Q("Assignment 2", "Problem 5", "Net Sum at Time T (varying rates)",
  """Based on the following cash flows with various period interest rates (as shown in the Cash Flow Diagram), find the Net Sum as of period _, i.e., F_ = ?
   Cash flows:  t=0 pay _____$ ;  t=1 receive _____$ ;  t=3 receive _____$ ;  t=7 pay _____$ ;  t=8 receive _____$
   Period rates:  periods 1-3: __% ;  periods 4-5: __% ;  periods 6-8: __%""",
  {"cf": "-20000, 40000, 0, 40000, 0, 0, 0, -20000, 50000", "rates": "3, 3, 3, 5, 5, 7, 7, 7", "T": "5"},
  tip="Rates read off the diagram: 3%, 3%, 3%, then 5%, 5%, then 7%, 7%, 7% (one rate for each of periods 1 to 8).")


# ---------------------------------------------------------------- Assignment 3
Q("Assignment 3", "Problem 1", "Equal Deposits to Reach a Goal",
  """You want _____$ _ years from now for a European trip, and your grandparents give you _____$ today. You plan to make _ additional equal deposits from your part-time job, one deposit at the end of each year. If the bank pays __% interest compounded annually (EAR), how much must your annual deposits be?""",
  {"F": "25000", "P0": "10000", "i": "3", "N": "5"})


Q("Assignment 3", "Problem 2", "Annuity Segments, Value at Time T",
  """A Windsor engineer has developed an app for old photos editing and touchup. PHONTO-Tek, a Canadian software company, has offered her _____$ per year for the first _ years (years 1-_) and then _____$ per year for the following _ years (years _-_) for the rights to use her app. With annual interest rate (EAR) of __%, how much is this offer worth today (t=0)?""",
  {"i": "5", "amts": "50000, 70000", "ss": "1, 6", "es": "5, 10", "Ts": "0"})


Q("Assignment 3", "Problem 3", "Annuity Segments, Value at Time T",
  """Based on Problem 2, if the company PHONTO-Tek has offered an alternative payment plan that will defer its first payment till the end of year _, and pays this engineer _____$ per year for _ years (years _ to _), what is the Present Worth of this alternative payment plan (t=0)? The annual interest rate (EAR) is still __%.""",
  {"i": "5", "amts": "60000", "ss": "6", "es": "20", "Ts": "0"})


Q("Assignment 3", "Problem 4", "Maximum Price to Pay",
  """A new gantry profile laser cutting machine is expected to save ABC-Tool Inc. _____$ per year through reduced labor costs and increased quality. The device will have a life of _ years, and have a salvage value of _____$ at the end of the _th year (salvage value means the used machine can be sold in the open market). If the company can generally expect to get __% return on its capital, how much could it afford to pay for this laser cutting machine (i.e., what is the maximum price for this gantry laser cutting machine that ABC can afford)?""",
  {"A": "50000", "S": "80000", "N": "10", "i": "6"})


Q("Assignment 3", "Problem 5", "Deposits to Fund Later Withdrawals",
  """John and Ella are planning for an education fund for their new born daughter's university expense. They plan to deposit a fixed amount of money ($A dollars) starting at the end of year _ for _ years (t=_ to _ years). After year _, no additional fund will be deposited. The fund will earn __% interest rate annually based on the balance in this education account till it has been emptied. John and Ella figure that they need to make _ equal annual withdrawals in the amount of _____$ at the end of years _, _, _, and _. Find the value for A so the balance will be zero at the end of year _.""",
  {"i": "5", "ds": "1", "de": "10", "W": "30000", "ws": "18", "we": "21"})


# ---------------------------------------------------------------- Assignment 4
Q("Assignment 4", "Problem 1", "Loan Payment & Payoff Time",
  """Beth just bought sets of solar panels to power the ventilation and heating in her _ ft2 greenhouses in Leamington. The panels cost _____$ today and will reduce her electricity bills by average of _____$ per month (average of four seasons). How long will it take her to recoup her investment in the panels if she can earn __% interest, compounded ________, on her money? (Hint: You can use either the Capital Recovery Factor formula or the Series Present Worth Factor formula, or you can use linear interpolation!)""",
  {"P": "24000", "r": "6", "m": "12", "Np": "0", "A": "600"},
  tip="EQUATIONS = exact formula N. TABLES = linear interpolation between the two (P/A, 0.5%, N) table rows, as the hint suggests. "
      "'Planned number of payments' stays 0 here.")


Q("Assignment 4", "Problem 2", "Loan Payment & Payoff Time",
  """Your company has a _____$ loan for a new plasma soldering machine. The interest rate for this loan is __% per year and your company's initial plan is to pay for the loan in exactly _ years. Annual payment is made at the end of each year.
   (a) What is the Annual Payment your company has to pay at the end of each year?
   (b) Based on the initial annual payment calculated above, your company has now decided that it can afford to pay _____$ per year, which is more than the initial annual payment. By paying _____$ annually, how many payments (years) will the loan of _____$ be paid off? Assuming the same interest rate is used, i.e. __% annually.
   (c) By paying _____$ annually, how much is the last payment?""",
  {"P": "800000", "r": "5", "m": "1", "Np": "15", "A": "100000"})


Q("Assignment 4", "Problem 3", "Bond Price",
  """A bond with face value of _____$ pays quarterly interest of __% each quarter. _ interest payments (quarterly) remain before the bond matures. How much would you be willing to pay for this bond today if the next interest payment is due now and you want to earn annually __% but compounded ________ on your money?   Note: Coupon Rate is __% per quarter. Interest rate is __% per quarter. (interest payments starts with period 0 and finish at t=_)""",
  {"face": "5000", "cr": "1.5", "crp": "Per coupon period", "m": "4", "npay": "26", "mr": "8", "mrp": "Per year", "first": "Now"},
  tip="Type the numbers the way the question gives them: coupon 1.5% per quarter -> '...the coupon rate above is: Per coupon period'; "
      "26 interest payments -> 'Number of coupon payments' = 26; earn 8% compounded quarterly -> market rate 8, Per year (nominal).  "
      "First coupon = 'Now (t=0)'.")


Q("Assignment 4", "Problem 4", "Arithmetic Gradient",
  """For the following cash flows, calculate the Present Worth at an interest rate of __%.
   End of year 1: _____$    year 2: _____$    year 3: _____$    year 4: _____$    year 5: _____$    (a straight-line decrease)""",
  {"i": "10", "N": "5", "A1": "12000", "G": "2000", "dir": "Decreasing", "k": "0", "T": "0", "C0": "0", "div": "1"})


Q("Assignment 4", "Problem 5", "Arithmetic Gradient",
  """A UK lottery prize pays _____$ at the end of the first year, _____$ at the end of the second year, _____$ at the end of the third year, and so on for _ years. If this is the only prize in a lottery, _ tickets are sold, and you could invest your money elsewhere at __% interest rate (compounded annually), how much is each ticket worth, on average?""",
  {"i": "10", "N": "25", "A1": "5000", "G": "1000", "dir": "Increasing", "k": "0", "T": "0", "C0": "0", "div": "100000"},
  tip="'Present worth per share / ticket' is the answer: the prize's present worth divided by the number of tickets.")


# ---------------------------------------------------------------- Assignment 5
Q("Assignment 5", "Problem 1", "Capital Recovery Cost",
  """Amanda is looking at an investment in upgrading an inspection line at her plant. The initial cost would be _____$ with a salvage value of _____$ after _ years. Use the capital recovery formula to determine how much money must be saved every year to justify the investment at __% annual interest rate.""",
  {"P": "500000", "S": "100000", "N": "5", "i": "8", "B": "0"})


Q("Assignment 5", "Problem 2", "Capitalized Cost & Toll Recovery",
  """City of Toronto has built a bypass around the GTA downtown CBD area. The cost of construction of this bypass system costs the city totally _____$ million (present value). In addition, once the bypass starts its operation this year, the annual maintenance cost is estimated to be _____$ per year for many years ahead. If properly maintained, this bypass can be operational indefinitely.
First, calculate the Present Cost (both construction and maintenance cost for many years ahead) using the annual interest rate of __%.
Second, the city wants to recover the cost (construction and maintenance altogether) by collecting tolls. If the tolls collected annually remain to be a constant and the city wishes to recover the cost in exactly _ years (from now till the end of the _ year), how much tolls should be collected each year? Interest rate is still __% annually.""",
  {"C": "100000000", "M": "800000", "i": "5", "N": "15"},
  tip="Type the construction cost in full dollars: $100 million = 100000000.")


Q("Assignment 5", "Problem 3", "Geometric Gradient",
  """Engineers at La Ronde, the largest amusement park in Montreal, are considering an innovation on the existing Monster roller coaster to make it more exciting. The modification has been completed. However, the manager wishes to know the Present Value of the maintenance cost. The maintenance cost for the 1st quarter is _____$ and is expected to grow __% per quarter for the next _ years (totally _ quarters). The manager is using the annual interest rate of __%, compounded ________.
First, find the growth adjusted interest rate i0 = ?
Second, find the Present Value of the next _ years maintenance cost.""",
  {"i": "4/4", "g": "3", "N": "20", "A": "5000", "k": "0", "T": "0"},
  tip="Everything is per QUARTER here: annual 4% compounded quarterly -> i = 4/4 = 1% per quarter; growth g = 3% per quarter; N = 20 quarters "
      "(5 years x 4). i0 is the first line of the answer.")


Q("Assignment 5", "Problem 4", "Geometric Gradient",
  """Alex is expecting steady growth of __% per year in profits from his new company. All profits are going to be invested and earn at __% interest annually. If profits for this year (at the end of the year) total _____$, how much will be saved at the end of _ years?""",
  {"i": "15", "g": "10", "N": "10", "A": "10000", "k": "0", "T": "10"},
  tip="'Equivalent value at time T' with T = the number of years is the amount saved.")


Q("Assignment 5", "Problem 5", "Account: Deposits, Extras and Fees",
  """Today, Jan. 1, 2026, Kobe starts an investment account and this account guarantees an interest rate of __%, compounded ________. To start, he first transfers his _____$ saving into this account so the account balance is _____$ on Jan. 1, 2026 (t= month 0). In addition, he will continue to add money to this account through two ways for totally _ years.
First, at the end of each month, he will deposit _____$ from his earnings to this account. First _____$ will be deposited on Jan. 31, 2026 (t=1) and last deposit of _____$ will be made on Dec. 31, 2030 (t=_), totally _ monthly deposits (_____$ each).
Second, his grandparents will transfer _____$ to this account once every _ months. First transfer will be made on June 30, 2026 (t=_) and last transfer will be made on Dec. 31, 2030 (t=_), totally _ transfer payments (_____$ each).
In addition, the financial institute which manages this account will charge monthly management fee and this fee will be deducted from the account at the end of each month. The fee for the first month (deducted on Jan. 31, 2026) will be _____$ and this fee is going to increase by _____$ per month thereafter. Therefore, the management fee for the last month of the _-year period (Dec. 31 2030) will be _____$. Find how much will be accumulated at the end of Dec. 31, 2030?""",
  {"r": "6", "m": "12", "N": "60", "P0": "3000", "A": "200", "B": "3000", "k": "6", "F1": "10", "G": "1"})
