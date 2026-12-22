"""Numerical lecture-slide examples linked to editable deterministic solvers."""
from questions.registry import Q


def equal_flow(first, amount, n):
    return ", ".join([str(first)] + [str(amount)] * n)


def growing_flow(first, growth, n):
    return ", ".join([str(first)] + ["%.8g" % (first * (1 + growth) ** (t - 1)) for t in range(1, n + 1)])


def level_with_replacements(first, annual, n, replacements=()):
    flows = [float(first)] + [float(annual)] * n
    for t, amount in replacements:
        flows[t] += amount
    return ", ".join("%.8g" % x for x in flows)


# Module 4 - PW, AW, FW, unequal lives, and payback examples.
Q("Module 4 Examples", "Fly-by-Night - four lathes", "Rank multiple projects by AW",
  "Four lathes have 10-year lives and zero salvage. First costs are $100,000, $150,000, $200,000, and $255,000; annual savings are $25,000, $34,000, $46,000, and $55,000. MARR is 15%. Select the alternative with the largest PW/AW.",
  {"P": "100000, 150000, 200000, 255000", "A": "25000, 34000, 46000, 55000", "N": "10, 10, 10, 10", "S": "0, 0, 0, 0", "i": "15"})
Q("Module 4 Examples", "Future worth - Plan A vs B", "Compare two complete cash-flow lists",
  "Plan A pays $10,000 today plus $2,000/year for 20 years. Plan B pays $3,000/year for 20 years. Compare at 10% by FW (and PW/AW).",
  {"a": equal_flow(-10000, 2000, 20), "b": equal_flow(0, 3000, 20), "i": "10"})
Q("Module 4 Examples", "Mechanical devices - arithmetic gradient", "Compare two complete cash-flow lists",
  "Device A costs $100,000 and saves $30,000/year for 5 years. Device B costs $135,000; annual savings start at $30,000 and rise by $5,000 each year. MARR is 7%.",
  {"a": equal_flow(-100000, 30000, 5), "b": "-135000, 30000, 35000, 40000, 45000, 50000", "i": "7"})
Q("Module 4 Examples", "Feed-water heater - fuel price cases", "Compare two complete cash-flow lists",
  "A heater costs $1,650,000, life 25 years. Annual fuel savings begin at $1,813,101; compare constant savings with 4% yearly growth at MARR 12%.",
  {"a": equal_flow(-1650000, 1813101, 25), "b": ", ".join(["-1650000"] + ["%.8g" % (1813101 * 1.04 ** (t - 1)) for t in range(1, 26)]), "i": "12"})
Q("Module 4 Examples", "Cellular phone - monthly plans", "Compare two complete cash-flow lists",
  "Over 24 months, Option A buys the phone for $1,749 and pays $60/month. Option B pays $74.97/month for the phone plus $105/month for a plan. MARR is 6% nominal, compounded monthly.",
  {"a": "-1749, " + ", ".join(["-60"] * 24), "b": ", ".join(["0"] + ["-179.97"] * 24), "i": "6/12"})
Q("Module 4 Examples", "Bleachers - repeated replacements", "Compare two complete cash-flow lists",
  "At 7%, compare 90-year concrete bleachers ($350,000 plus $2,500 annual upkeep) with wooden bleachers on earth fill ($200,000 initial, $5,000 annual painting, and $100,000 replacements at years 30 and 60). Lower cost wins.",
  {"a": equal_flow(-350000, -2500, 90), "b": level_with_replacements(-200000, -5000, 90, [(30, -100000), (60, -100000)]), "i": "7"})
Q("Module 4 Examples", "Materials handling - 30-year repeated lives", "Compare two complete cash-flow lists",
  "At 9%, compare a custom system ($15,000, annual costs $6,400, life 10) with an off-the-shelf system ($25,000, annual costs $5,625, life 15) over 30 years with replacements at each completed life before year 30.",
  {"a": level_with_replacements(-15000, -6400, 30, [(10, -15000), (20, -15000)]), "b": level_with_replacements(-25000, -5625, 30, [(15, -25000)]), "i": "9"})
Q("Module 4 Examples", "Refrigerator - study period and salvage", "Compare two complete cash-flow lists",
  "Sam can buy a used refrigerator for $475 (life 3 years) or a new one for $1,250 (life 8 years). At 8%, compare repeated lives through year 24, then compare a 3-year study where the new refrigerator can be sold for $1,000.",
  {"a": level_with_replacements(-475, 0, 24, [(3, -475), (6, -475), (9, -475), (12, -475), (15, -475), (18, -475), (21, -475)]),
   "b": level_with_replacements(-1250, 0, 24, [(8, -1250), (16, -1250)]), "i": "8"},
  tip="The preset compares repeated lives. For the three-year study, replace the new refrigerator's year-3 flow with its $1,000 salvage value.")
Q("Module 4 Examples", "Giant Auto - two-year study period", "Compare two complete cash-flow lists",
  "At 15%, compare Model A ($300,000 first cost, $80,000/year, $90,000 salvage at year 2) with Model B ($480,000, $45,000/year, $250,000 salvage at year 2). Study period is two years.",
  {"a": "-300000, -80000, 10000", "b": "-480000, -45000, 205000", "i": "15"})
Q("Module 4 Examples", "Duo vs Solo scooters", "Rank multiple projects by AW",
  "At 6%, compare Duo ($350, 3 years, $60 hydro, $100 maintenance) with Solo ($500, 5 years, $70 hydro, $120 maintenance). Zero salvage; choose lower equivalent annual cost.",
  {"P": "350, 500", "A": "-160, -190", "N": "3, 5", "S": "0, 0", "i": "6"})
Q("Module 4 Examples", "Speedy vs Allied mailroom equipment", "Rank multiple projects by AW",
  "At 7%, Speedy costs $1,500, life 5, salvage $200; Allied costs $1,600, life 10, salvage $325. There are no annual benefits. Choose the lower annual cost.",
  {"P": "1500, 1600", "A": "0, 0", "N": "5, 10", "S": "200, 325", "i": "7"})
Q("Module 4 Examples", "2021/22 final - five projects", "Rank multiple projects by AW",
  "Five projects have first cost $200,000 each, lives 6, 7, 8, 9, and 10 years, and annual benefits $75,000, $72,000, $74,000, $66,000, and $65,000. MARR is 6%.",
  {"P": "200000, 200000, 200000, 200000, 200000", "A": "75000, 72000, 74000, 66000, 65000", "N": "6, 7, 8, 9, 10", "S": "0, 0, 0, 0, 0", "i": "6"})
Q("Module 4 Examples", "Payback 4.8 - computer upgrade", "Payback (simple and discounted)",
  "A computer upgrade costs $5,000 and saves $2,000/year. Find payback with savings earned throughout the year.",
  {"cf": equal_flow(-5000, 2000, 5), "i": "0"})
Q("Module 4 Examples", "Payback 4.9 - smaller delivery car", "Payback (simple and discounted)",
  "An $8,000 smaller car saves $3,000, $2,000, and $1,500 in years 1-3, then $1,000/year in years 4-5. Find payback.",
  {"cf": "-8000, 3000, 2000, 1500, 1000, 1000", "i": "0"})
Q("Module 4 Examples", "Payback 4.11 - wall vs curtains", "Payback (simple and discounted)",
  "A permanent wall costs $60,000 and saves $10,000/year. Curtains cost $5,000 and save $3,000/year, but are replaced every two years. Compare simple payback.",
  {"cf": "-5000, 3000, 3000", "i": "0"})
Q("Module 4 Examples", "Payback 4.10 - paper shredders", "Rank multiple projects by AW",
  "Model 007 costs R500,000, life 7, saves R100,000/year. Model MX costs R100,000, life 20, saves R15,000/year. MARR 8%. Compare by annual worth.",
  {"P": "500000, 100000", "A": "100000, 15000", "N": "7, 20", "S": "0, 0", "i": "8"})
Q("Module 4 Examples", "Payback practice - Machine A and B", "Payback (simple and discounted)",
  "Machine A costs $15,000 and nets $3,000/year. Machine B costs $20,000 and nets $3,000/year. Find each payback and apply a 3-year maximum.",
  {"cf": "-15000, 3000, 3000, 3000, 3000, 3000", "i": "0"})


# Module 5 - IRR, incremental returns, non-simple cash flow, and ERR.
Q("Module 5 Examples", "IRR - energy-saving windows", "IRR, approximate ERR, and PW",
  "Windows cost $8,000 and save $400/year for 30 years, with zero salvage. Find IRR.",
  {"cf": equal_flow(-8000, 400, 30), "i": "0"})
Q("Module 5 Examples", "IRR - four equal receipts", "IRR, approximate ERR, and PW",
  "Invest $10,000 now and receive $3,000 at the end of each of years 1-4. Find IRR.",
  {"cf": equal_flow(-10000, 3000, 4), "i": "0"})
Q("Module 5 Examples", "IRR - uneven receipts", "IRR, approximate ERR, and PW",
  "Invest $10,000 now; receive $3,000, $4,000, $4,000, and $3,000 at the ends of years 1-4. Find IRR.",
  {"cf": "-10000, 3000, 4000, 4000, 3000", "i": "0"})
Q("Module 5 Examples", "IRR 5.2 - tuxedo", "IRR, approximate ERR, and PW",
  "A tuxedo costs $500 and saves $160/year in rentals for five years. Find IRR.",
  {"cf": equal_flow(-500, 160, 5), "i": "0"})
Q("Module 5 Examples", "IRR 5 - baked bean canner", "IRR, approximate ERR, and PW",
  "A canner costs $120,000, salvage $5,000 after 10 years. Savings start at $15,000/year and rise by $5,000/year; extra costs are $10,000/year. MARR is 12%.",
  {"cf": ", ".join(["-120000"] + [str(5000 + 5000 * (t - 1) + (5000 if t == 10 else 0)) for t in range(1, 11)]), "i": "12"})
Q("Module 5 Examples", "IRR 5.5 - slicer and loader", "Compare two complete cash-flow lists",
  "At 12%, compare the $50,000 slicer saving $11,000/year with the $68,000 slicer-plus-loader saving $14,000/year, both for 8 years. The incremental return on the loader is also worth checking.",
  {"a": equal_flow(-50000, 11000, 8), "b": equal_flow(-68000, 14000, 8), "i": "12"})
Q("Module 5 Examples", "IRR 5.5 - loader incremental investment", "IRR, approximate ERR, and PW",
  "The loader adds $18,000 first cost and $3,000/year extra savings for eight years. Find incremental IRR and compare with MARR 12%.",
  {"cf": equal_flow(-18000, 3000, 8), "i": "12"})
Q("Module 5 Examples", "IRR 5.6 - incremental lathes", "IRR, approximate ERR, and PW",
  "The lathe 1-to-2 increment costs $50,000 and adds $9,000/year; lathe 1-to-3 costs $100,000 and adds $21,000/year; lathe 3-to-4 costs $55,000 and adds $9,000/year. Each life is 10 years; MARR 15%.",
  {"cf": "-100000, 21000, 21000, 21000, 21000, 21000, 21000, 21000, 21000, 21000, 21000", "i": "15"},
  tip="This preset is the 1-to-3 challenge. Change the first cost and annual increment to check another pair.")
Q("Module 5 Examples", "IRR - quarterly coupon bond", "IRR, approximate ERR, and PW",
  "A $10,000 bond pays 8% per year quarterly, matures in 6 years, and costs $6,000. Find quarterly and effective annual IRR.",
  {"cf": ", ".join(["-6000"] + ["200"] * 23 + ["10200"]), "i": "0"},
  tip="The solver reports a per-period IRR on the quarter cash-flow timeline; convert it to an effective annual rate as (1+i)^4-1.")
Q("Module 5 Examples", "IRR - multiple roots example", "IRR, approximate ERR, and PW",
  "A project receives $2,500 today, pays $12,500 at year 1, then receives $15,000 at year 2. Inspect possible multiple IRRs.",
  {"cf": "2500, -12500, 15000", "i": "0"})
Q("Module 5 Examples", "ERR 5.8 - mixed cash flows", "IRR, approximate ERR, and PW",
  "A project receives $1,000 now, pays $5,000 after one year, and receives $6,000 after two years. MARR is 25%. Find approximate ERR.",
  {"cf": "1000, -5000, 6000", "i": "25"})
Q("Module 5 Examples", "ERR - software advance", "IRR, approximate ERR, and PW",
  "A developer receives $75,000 now, spends $300,000 at year 1, and receives $225,000 at year 2. MARR is 12%. Inspect IRR ambiguity and approximate ERR.",
  {"cf": "75000, -300000, 225000", "i": "12"})
Q("Module 5 Examples", "IRR - quarterly Alex bond", "IRR, approximate ERR, and PW",
  "A $10,000 bond pays an 8% annual coupon quarterly, matures in 6 years, and can be bought for $6,000. Find the quarterly IRR and effective annual IRR.",
  {"cf": ", ".join(["-6000"] + ["200"] * 23 + ["10200"]), "i": "0"},
  tip="The calculator returns the period rate; use the effective annual conversion (1+i)^4 - 1.")
Q("Module 5 Examples", "IRR - two-project incremental investment", "IRR, approximate ERR, and PW",
  "Project A costs $250,000 and returns $50k, $55k, $70k, $80k, and $90k in years 1-5. Project B costs $300,000 and adds $5k, $10k, $10k, $15k, and $15k in years 1-5. Compute A and the increment from A to B.",
  {"cf": "-50000, 5000, 10000, 10000, 15000, 15000", "i": "8"},
  tip="This screen is prefilled with the A-to-B incremental cash flows. To solve Project A directly, replace them with A's cash flows.")
Q("Module 5 Examples", "IRR - ABC six-project selection", "Tutorial: incremental project selection",
  "Six mutually exclusive projects are ordered A-F by first cost. At MARR 10%, A has IRR 8.5%; B 12%; B-to-C 9.5%; B-to-D 9%; B-to-E 7%; B-to-F 11%. Apply incremental IRR to select the project.",
  {"start": "B", "rates": "9.5, 9, 7, 11", "i": "10"})
Q("Module 5 Examples", "Multiple IRRs - Going Aircraft", "IRR, approximate ERR, and PW",
  "Going Aircraft receives $19 million at contract signing and $10 million at year 1, pays $50 million at each of years 2 and 3, then receives $20 million at year 4 and $60 million at year 5. Find IRR roots.",
  {"cf": "19000000, 10000000, -50000000, -50000000, 20000000, 60000000", "i": "0"},
  tip="A single-root IRR screen can show one root only. The slide example has two positive IRRs (about 10.24% and 47.30%); use PW or ERR for the decision.")
Q("Module 5 Examples", "ERR - $10,000 receipt and $8,000 costs", "IRR, approximate ERR, and PW",
  "A non-simple project has $10,000 positive cash flow at t=0, costs $8,000 at t=1 and $8,000 at t=2, and receives $5,500 at t=3. MARR is 6%. Find ERR / approximate ERR.",
  {"cf": "10000, -8000, -8000, 5500", "i": "6"})
Q("Module 5 Examples", "Approximate ERR - 10-year simple project", "IRR, approximate ERR, and PW",
  "A project costs $500,000, returns $92,500 per year for 10 years, and has $50,000 salvage. Approximate ERR reinvests receipts at 10%; compare with its IRR.",
  {"cf": ", ".join(["-500000"] + ["92500"] * 9 + ["142500"]), "i": "10"})
Q("Module 5 Examples", "ERR 5.22 - large non-simple project", "IRR, approximate ERR, and PW",
  "At MARR 25%, compare receipts of $500,000 now and $1,200,000 in year 4 with costs of $400,000 in year 1 and $900,000 in year 2. Find approximate ERR.",
  {"cf": "500000, -400000, -900000, 0, 1200000", "i": "25"})


# Module 6 - statement analysis and market forecast examples.
Q("Module 6 Examples", "Purchase intentions - hand cleanser", "Purchase-intent sales forecast",
  "Intent shares are 5% definitely, 36% probably, 33% might, and 26% in the last two categories. Actual conversion rates are 90%, 40%, 10%, 0%, and 0%. Apply 60% awareness and 80% availability.",
  {"shares": "5, 36, 33, 26, 0", "conversion": "90, 40, 10, 0, 0", "aware": "60", "available": "80", "market": "10000"})
Q("Module 6 Examples", "Balance-sheet ratios - Windsor Manufacturing", "Financial ratios",
  "Use the Windsor statement amounts: current assets $54,200; current liabilities $22,100; inventory $15,000; prepaid $950; assets $88,700; liabilities $35,150; equity $53,550; sales $96,500; net income $4,050.",
  {"ca": "54200", "cl": "22100", "inv": "15000", "prep": "950", "ta": "88700", "tl": "35150", "eq": "53550", "sales": "96500", "income": "4050"})
Q("Module 6 Examples", "Horizontal analysis - Paradise Pond", "Horizontal and vertical analysis",
  "Compare Paradise Pond income statement sales, cost of goods sold, gross profit, total expenses, and after-tax income for 2022 and 2023. Sales are $3,000/$3,625; COGS $1,750/$2,125; gross profit $1,250/$1,500; expenses $750/$750; net income $300/$450 (thousands).",
  {"prior": "3000, 1750, 1250, 750, 300", "current": "3625, 2125, 1500, 750, 450", "base": "3625"})
Q("Module 6 Examples", "Vertical analysis - Clover Corporation", "Horizontal and vertical analysis",
  "Use a common-size income statement with sales as the base. Compare cost of goods sold, operating expenses, and net income as percentages of sales.",
  {"prior": "100, 65.6, 20, 8", "current": "100, 69.2, 20.5, 6.2", "base": "100"},
  tip="This preset uses normalized percentages from the slide summary. Replace the lists with the specific statement rows if a question supplies different amounts.")


# Replacement and PM lecture examples.
Q("Replacement Examples", "Economic life - $60,000 equipment", "Economic life of equipment",
  "An asset costs $60,000, has 5% MARR, DBD rate 40%, salvage by year 1-6 of $36,000, $21,600, $12,960, $7,776, $4,666, $2,799, and annual repair costs 0, $5,000, $10,000, $15,000, $18,000, $20,000. Find the economic life.",
  {"P": "60000", "I": "0", "S": "36000, 21600, 12960, 7776, 4666, 2799", "om": "0, 5000, 10000, 15000, 18000, 20000", "i": "5"})
Q("Replacement Examples", "Economic life - three items", "Economic life of equipment",
  "At 8% MARR with DBD rate 20%, compare three asset purchase/installation/O&M cases. Edit the fields for each item: (1) $10,000 + $2,000 installation, $300 first-year O&M rising $300/year; (2) $20,000 + $2,000, $200 rising $200/year; (3) $30,000 + $3,000, $2,000 rising $2,000/year.",
  {"P": "10000", "I": "2000", "S": "8000, 6400, 5120, 4096, 3277, 2621, 2097, 1678, 1342, 1074", "om": "300, 600, 900, 1200, 1500, 1800, 2100, 2400, 2700, 3000", "i": "8"},
  tip="The DBD salvage list is for item 1 at d=20%; replace the purchase, installation, O&M, and salvage list for items 2 and 3.")
Q("Maintenance Examples", "Constant-interval replacement - bearing", "Preventive replacement policy optimizer",
  "A bearing lifetime is normal with mean 1,000,000 cycles and standard deviation 100,000. Preventive replacement costs $50; failure replacement costs $100. Compare 500,000 to 1,000,000 in 100,000 increments.",
  {"policy": "Constant interval (block replacement)", "mean": "1000000", "sd": "100000", "cp": "50", "cf": "100", "times": "500000, 600000, 700000, 800000, 900000, 1000000"})
Q("Maintenance Examples", "Constant-interval replacement - component 1", "Preventive replacement policy optimizer",
  "A component has normal lifetime mean 500,000 hours and standard deviation 50,000. PM costs $3,000; failure replacement costs $10,000. Compare 400,000 to 550,000 in 50,000 increments.",
  {"policy": "Constant interval (block replacement)", "mean": "500000", "sd": "50000", "cp": "3000", "cf": "10000", "times": "400000, 450000, 500000, 550000"})
Q("Maintenance Examples", "Constant-interval replacement - hydraulic part", "Preventive replacement policy optimizer",
  "A hydraulic press part has normal lifetime mean 55,000 hours and standard deviation 5,000. PM costs $10,000; failure replacement costs $40,000. Compare 30,000 to 55,000 in 5,000 increments.",
  {"policy": "Constant interval (block replacement)", "mean": "55000", "sd": "5000", "cp": "10000", "cf": "40000", "times": "30000, 35000, 40000, 45000, 50000, 55000"})


# Slide calculator examples for diffusion and ATAR.
Q("Sales Forecast Examples", "Bass diffusion model", "Bass diffusion forecast",
  "Estimate new adopters from market potential M, prior cumulative adopters K, external innovation coefficient p, and internal imitation coefficient q.",
  {"M": "100000", "K": "10000", "p": "2", "q": "30"})
Q("Sales Forecast Examples", "ATAR model", "ATAR sales and profit forecast",
  "Estimate annual repeat sales and profit from market size, awareness, trial, availability, repeat purchase, repeat units, revenue, and unit cost.",
  {"market": "100000", "aware": "60", "trial": "20", "available": "80", "repeat": "30", "units": "2", "price": "50", "cost": "30"})
