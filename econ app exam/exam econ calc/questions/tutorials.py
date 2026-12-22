"""Guided tutorial problems with editable numerical presets."""
from questions.registry import Q


def equal_flow(first, amount, n):
    return ", ".join([str(first)] + [str(amount)] * n)


# Tutorial 6: comparison methods and gradients.
Q("Tutorial 6", "Problem 1 - Contract offers", "Tutorial: compare two payment contracts",
  "Compare Contract A: $12,000 at the end of years 1-4 and $25,000 at the end of years 5-10. Contract B starts at $12,000 in year 1 and increases by $3,500 each year for 10 payments. Use MARR 10% and choose the larger PW.",
  {"a1": "12000", "n1": "4", "a2": "25000", "n2": "6", "b0": "12000", "g": "3500", "n": "10", "i": "10"})
Q("Tutorial 6", "Problem 2 - House", "Tutorial: monthly house investment",
  "A $500,000 house earns $1,500 net income per month for 5 years and is sold for $600,000. MARR is 6% nominal compounded monthly. Find the net monthly AW and decide whether to buy.",
  {"P": "500000", "A": "1500", "S": "600000", "i": "6/12", "N": "60"})
Q("Tutorial 6", "Problem 3 - Three projects", "Tutorial: compare three projects by PW",
  "Compare three 20-year projects at 6%: (1) $290,000 first cost and $60,000 annual benefit; (2) $310,000 first cost, $50,000/year for years 1-10 then $100,000/year for years 11-20; (3) $300,000 first cost, first benefit $30,000 increasing by $5,000/year. Choose the largest PW.",
  {"P1": "290000", "A1": "60000", "P2": "310000", "A21": "50000", "A22": "100000", "P3": "300000", "A3": "30000", "G3": "5000", "N": "20", "i": "6"})
Q("Tutorial 6", "Problem 4 - Extruders", "Tutorial: compare extruders by AW",
  "At MARR 7%, compare HTC ($275,000, $60,000 annual savings, $5,000 first-year O&M growing 10% yearly, 15-year life, $20,000 salvage) with MOQ ($175,000, $50,000 savings, $5,000 first-year O&M increasing $500/year, 10-year life, $15,000 salvage). Choose the larger AW.",
  {"h_P": "275000", "h_save": "60000", "h_om": "5000", "h_g": "10", "h_n": "15", "h_S": "20000", "m_P": "175000", "m_save": "50000", "m_om": "5000", "m_g": "500", "m_n": "10", "m_S": "15000", "i": "7"})


# Tutorial 7: replacement comparison, payback, and rates of return.
Q("Tutorial 7", "Problem 1 - Snowblowers", "Compare Two Alternatives",
  "Compare Nordic (first cost $3,700, life 8 years, gas $200/year, maintenance $150/year) with TMG (first cost $4,500, life 10 years, gas $350/year, maintenance $120/year). MARR is 7%; salvage is zero. Compare by PW over the LCM and by AW.",
  {"P1": "3700", "A1": "-350", "S1": "0", "N1": "8", "P2": "4500", "A2": "-470", "S2": "0", "N2": "10", "i": "7"})
Q("Tutorial 7", "Problem 1(c) - Break-even salvage", "Tutorial: break-even salvage value",
  "For an 8-year study period, find the TMG salvage value that makes it tie with Nordic, using first costs $3,700 and $4,500, annual costs $350 and $470, and MARR 7%.",
  {"Pn": "3700", "An": "350", "Pt": "4500", "At": "470", "N": "8", "i": "7"})
Q("Tutorial 7", "Problem 2 - Payback", "Payback (simple and discounted)",
  "A packaging machine costs $30,000. Annual savings are $5,000 + $5,500 + $4,000, and annual extra expenses are $1,000 + $500. Savings are earned throughout the year. Find the simple payback period.",
  {"cf": "-30000, 13000", "i": "0"})
Q("Tutorial 7", "Problem 3 - Window IRR", "IRR, approximate ERR, and PW",
  "Windows cost $36,000 and save $3,200 per year for 20 years, with zero salvage. Find IRR and compare with MARR 8%.",
  {"cf": equal_flow(-36000, 3200, 20), "i": "8"})
Q("Tutorial 7", "Problem 4 - Bond yield", "Bond Yield from Price",
  "A $10,000 bond pays a 10% annual coupon semi-annually, has 10 years (20 payments) remaining, and costs $4,000. Find the yield and compare with the 20% annual MARR.",
  {"face": "10000", "cr": "10", "crp": "Per year (annual)", "m": "2", "yrs": "10", "npay": "20", "price": "4000", "first": "End of period 1"})


# Tutorial 8: IRR, incremental returns, and ERR.
Q("Tutorial 8", "Problem 1(a) - Project A IRR", "IRR, approximate ERR, and PW",
  "Project A costs $483,642 and returns $60,000/year for 15 years. Find its IRR at MARR 10%.",
  {"cf": equal_flow(-483642, 60000, 15), "i": "10"})
Q("Tutorial 8", "Problem 1(b) - Project B IRR", "IRR, approximate ERR, and PW",
  "Project B costs $575,272 and returns $80,000/year for 15 years. Find its IRR at MARR 10%; compare it with Project A and do-nothing.",
  {"cf": equal_flow(-575272, 80000, 15), "i": "10"})
Q("Tutorial 8", "Problem 1(c) - Incremental selection", "Tutorial: incremental project selection",
  "Starting from Project B, compare C, D, E, and F to the current winner using incremental IRRs of 11%, 9%, 8%, and 13%, respectively. MARR is 10%. Update the winner after each comparison.",
  {"start": "B", "rates": "11, 9, 8, 13", "i": "10"})
Q("Tutorial 8", "Problem 2 - Missing annual receipt", "Tutorial: recover missing annual cash flow and IRR",
  "A project has PW $49,399 at 10%, first cost $350,000, equal annual revenues, and a 10-year life. Find the implied annual revenue and IRR.",
  {"PW": "49399", "P": "350000", "N": "10", "i": "10"})
Q("Tutorial 8", "Problem 3 - Approximate ERR", "IRR, approximate ERR, and PW",
  "Cash flows are -$20,000 now, +$10,000 at each of years 1, 2, and 3, and -$5,000 at year 4. MARR is 10%. Find approximate ERR and decide.",
  {"cf": "-20000, 10000, 10000, 10000, -5000", "i": "10"})
Q("Tutorial 8", "Problem 4 - Multiple IRR and ERR", "IRR, approximate ERR, and PW",
  "Cash flows are +$20,000 now, -$80,000 at year 1, and +$60,000 at year 2. MARR is 12%. Inspect the IRR ambiguity and approximate ERR.",
  {"cf": "20000, -80000, 60000", "i": "12"})


# Tutorial 9: accounting, ratios, and statement analysis.
Q("Tutorial 9", "Problem 1 - Balance sheet", "Tutorial: complete a balance sheet",
  "Complete the balance sheet using the land, current assets, building and plant, equipment, liabilities, and equity figures supplied with the tutorial. Building and plant use straight-line depreciation; equipment uses declining-balance depreciation.",
  {"land": "2000000", "ca": "2900000", "bldg_p": "4000000", "bldg_s": "1000000", "bldg_n": "20", "bldg_age": "5", "equip_p": "2500000", "d": "7", "equip_age": "5", "tl_equity": "9889221", "current_liabs": "6889221", "equity": "2000000", "other_ltl": "0", "current_debt": "250000"})
Q("Tutorial 9", "Problem 2 - Financial ratios", "Financial ratios",
  "Using the Windsor Manufacturing statements, calculate working capital, current, acid-test, equity, inventory turnover, return on assets, and return on equity ratios.",
  {"ca": "54200", "cl": "22100", "inv": "15000", "prep": "950", "ta": "88700", "tl": "35150", "eq": "53550", "sales": "96500", "income": "4050"})
Q("Tutorial 9", "Problem 3 - Ratio strategy", "Tutorial: improve financial ratios",
  "Current, quick, and equity ratios are 1.9, 0.8, and 0.37. Assess which of these actions improves each ratio: reduce inventory, pay back short-term loans, increase retained earnings.")
Q("Tutorial 9", "Problem 4 - Horizontal analysis", "Horizontal and vertical analysis",
  "Compare the Windsor income statement values from 2022 to 2023. Report dollar and percentage changes, and common-size values as a percentage of sales.",
  {"prior": "500000, 260000, 240000, 12000, 68000, 19000, 99000, 103635", "current": "680000, 310000, 370000, 14000, 72000, 18000, 104000, 195510", "base": "680000"})
