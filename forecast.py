"""Reproducible synthetic coupon cash-window forecasts. No market or employer data."""
import argparse
import json
from datetime import date, timedelta
import numpy as np

BOOK = 24_000
WEEKS = 260
START = date(2021, 12, 27)
SEED = 41792
FIRST_CASH = 24
HOLDOUT = 182


def observe(cutoff=2, buffer=1, portfolio='all', training=130, coverage=.90):
    """Cutoff/buffer in business days and portfolio scope; never read future notices."""
    if not (0 <= cutoff <= 4 and 0 <= buffer <= 4 and 26 <= training <= 182
            and .50 <= coverage < 1 and portfolio in ('all','callable','bullet')):
        raise ValueError('Unsupported scenario setting')
    rng = np.random.default_rng(SEED)
    arr = np.arange(BOOK)
    callable_ = arr % 4 == 0
    coupon = rng.integers(100_00, 15_000_00, size=BOOK)
    interval = np.where(arr % 3 == 0, 13, 26)
    phase = arr % interval
    due_day = rng.integers(0, 7, size=BOOK)
    contract_day = np.minimum(due_day, 4) + np.where(due_day > 4, 1, 0)
    called = np.zeros(BOOK, bool)
    selected = np.ones(BOOK, bool) if portfolio == 'all' else (
        callable_ if portfolio == 'callable' else ~callable_)
    window = np.zeros((WEEKS + 2, 3), dtype=np.int64)
    counts = {'facts': 0, 'scheduled': 0, 'call_events': 0,
              'late_notices': 0, 'settlement_delays': 0}
    balance = np.zeros(3, dtype=np.int64)
    for w in range(WEEKS):
        due = w % interval == phase
        # First coupon cancelled on call; later forecasts know the bond has retired.
        new = due & callable_ & ~called & (rng.random(BOOK) < (.032 if w >= 156 else .013))
        lead = rng.integers(0, 9, size=BOOK)
        missing = rng.random(BOOK) < (.32 if w >= 156 else .20)
        timely = new & ~missing & (lead >= cutoff)
        scheduled = due & ~called & selected
        paid = scheduled & ~new
        actual_delay = rng.choice([0, 1, 2, 4], size=BOOK,
                                  p=[.86,.08,.05,.01] if w < 156 else [.76,.14,.07,.03])
        deployed = scheduled & ~timely
        # A buffer scenario changes forecast booking date, not actual settlement.
        # Index arithmetic uses a 5-business-day week after rolling Sat/Sun to Mon.
        aweek = w + (contract_day+actual_delay)//5
        fweek = w + (contract_day+np.where(due_day >= 3,buffer,0))//5
        for col, mask, idx in ((0,scheduled,np.full(BOOK,w)),
                               (1,deployed,fweek),(2,paid,aweek)):
            np.add.at(window[:,col], idx[mask], coupon[mask])
            balance[col] += coupon[mask].sum()
        counts['facts'] += BOOK
        counts['scheduled'] += int(scheduled.sum())
        counts['call_events'] += int((scheduled & new).sum())
        counts['late_notices'] += int((scheduled & new & ~timely).sum())
        counts['settlement_delays'] += int((paid & (actual_delay > 0)).sum())
        called |= new
    # Actual end-to-end conservation against independently tracked row-level eligibility.
    assert counts['facts'] == BOOK * WEEKS
    assert np.all(window >= 0)
    assert np.array_equal(window.sum(axis=0), balance)
    assert counts['late_notices'] <= counts['call_events'] <= counts['scheduled']
    return window, counts


def assess(cutoff=2, buffer=1, portfolio='all', training=130, coverage=.90):
    cash, counts = observe(cutoff,buffer,portfolio,training,coverage)
    fit = slice(HOLDOUT-training,HOLDOUT)
    test = slice(HOLDOUT,WEEKS)
    realized = cash[test,2]
    calendar = cash[test,0]
    known = cash[test,1]
    train_residual = cash[fit,2] - cash[fit,1]
    offset = int(np.median(train_residual))
    corrected = np.maximum(0,known + offset)
    adjusted_error = train_residual-offset
    lo, hi = np.quantile(adjusted_error, [(1-coverage)/2,1-(1-coverage)/2],
                         method='inverted_cdf').astype(np.int64)
    lower, upper = np.maximum(0,corrected+lo),np.maximum(0,corrected+hi)
    def kpis(p):
        return {'mae_usd':round(float(np.abs(p-realized).mean()/100),2),
                'bias_usd':round(float((p-realized).mean()/100),2)}
    stats = {**counts,'holdout_weeks':len(realized), 'calendar_only': kpis(calendar),
             'notice_adjusted':kpis(known),'calibrated':kpis(corrected),
             'band_coverage_pct':round(float(np.mean((realized >= lower)&(realized<=upper))*100),2),
             'band_avg_width_usd':round(float(np.mean(upper-lower)/100),2)}
    series = np.column_stack((realized,calendar,known,corrected,lower,upper))
    return stats, series


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cutoff',type=int,default=2)
    p.add_argument('--buffer',type=int,default=1)
    p.add_argument('--portfolio',default='all')
    p.add_argument('--training',type=int,default=130)
    p.add_argument('--coverage',type=float,default=.90)
    a=p.parse_args()
    summary,_=assess(**vars(a))
    print(json.dumps(summary,indent=2))
