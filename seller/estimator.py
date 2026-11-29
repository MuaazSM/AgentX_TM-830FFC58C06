"""Buyer limit estimator (FR-9, PRD 6.4). Code only, deterministic.

Bids are shares of list price on our basket lines, by message round m (the buyer's bid in round m answers
our offer of round m-1). We fit
    share(m) = a + (lim - a) * min(1, (m - 1) / D) ** e
over a small grid of D and e (a and lim by least squares), and project the buyer's willingness for an
offer we make in round r as W(r) = a + (lim - a) * min(1, r / D) ** e. Every valid bid is a lower bound,
so W never drops below the highest bid. With fewer than three bids, or a poor fit, we fall back to the
last bid plus a multiple of the last increase.
"""

D_GRID = (4, 5, 6, 7, 8, 10, 12, 15)
E_GRID = (0.5, 0.7, 1.0, 1.5, 2.0, 2.5, 3.0)


class Estimate:
    def __init__(self, a, lim, D, e, floor_share, quality, fitted):
        self.a, self.lim, self.D, self.e = a, lim, D, e
        self.lo = floor_share          # highest bid share seen: a lower bound
        self.quality = quality         # root mean square error of the fit, in shares of list
        self.fitted = fitted           # True when the curve fit was used

    def willingness(self, r):
        """Projected share of list the buyer would accept for an offer made in round r."""
        if not self.fitted:
            return max(self.lo, min(1.0, self.lim))
        x = min(1.0, max(0.0, r / self.D)) ** self.e
        return max(self.lo, min(1.0, self.a + (self.lim - self.a) * x))


def _fit_one(points, D, e):
    xs = [min(1.0, max(0.0, (m - 1) / D)) ** e for m, _ in points]
    ys = [s for _, s in points]
    # s = a + (lim - a) x  ->  s = a + b x with b = lim - a
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx <= 1e-12:
        return None
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    sse = sum((a + b * x - y) ** 2 for x, y in zip(xs, ys))
    return a, a + b, (sse / n) ** 0.5


def estimate(bids, fallback_mult=2.0, max_rmse=0.03, tie=0.001, at_round=9):
    """bids: [(message round, share)], oldest first. Returns an Estimate or None with no bids."""
    pts = [(m, s) for m, s in bids if isinstance(m, int) and isinstance(s, (int, float)) and 0 < s < 5]
    if not pts:
        return None
    hi = max(s for _, s in pts)
    if len(pts) >= 3 and pts[-1][1] > pts[0][1]:
        fits = []
        for D in D_GRID:
            for e in E_GRID:
                got = _fit_one(pts, D, e)
                if got is None:
                    continue
                a, lim, rmse = got
                if lim < a or lim > 1.5:
                    continue
                fits.append((a, lim, rmse, D, e))
        best = None
        if fits:
            # A power curve cannot tell a long deadline from a high limit (only (lim - a) / D**e is seen
            # before the deadline), and rounded bids cannot pin the exponent. Among near-equal fits take
            # the one projecting the highest willingness at the closing round: overshooting costs little
            # (the buyer counters and we can still take its bid), undershooting gives margin away.
            floor_rmse = min(f[2] for f in fits)
            near = [f for f in fits if f[2] <= floor_rmse + tie]

            def proj(f):
                a, lim, _, D, e = f
                return a + (min(lim, 1.0) - a) * min(1.0, at_round / D) ** e
            best = max(near, key=lambda f: (proj(f), -f[2]))
        if best is not None and best[2] <= max_rmse:
            a, lim, rmse, D, e = best
            return Estimate(a, min(lim, 1.0), D, e, hi, rmse, True)
    last = pts[-1][1]
    step = max(0.0, last - pts[-2][1]) if len(pts) >= 2 else 0.0
    return Estimate(last, min(1.0, last + fallback_mult * step), None, None, hi, None, False)
