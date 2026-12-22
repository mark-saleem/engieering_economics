"""Pure data for a cash-flow diagram (the GUI draws it)."""


class CFDiagram:
    """Cash flow diagram: up arrow = receive, down arrow = pay; optional rate of each period
    and a marked time T (dashed line)."""

    def __init__(self, cf, rates=None, mark=None, upto=0):
        self.cf = list(cf)
        self.rates = list(rates or [])
        self.mark = mark
        self.n = max(len(self.cf) - 1, int(upto or 0), int(mark or 0), len(self.rates), 1)
