"""Independent implementation of the organiser's public comparison rule."""
from statistics import median
import re

def estimate(case):
    credits, dues = {}, {}
    for row in case['transactions']:
        month = row['date'][:7]
        if row['direction'] == 'credit':
            group = credits
        elif re.search(r'\b(?:EMI|NACH|ACH D-)', row['narration'], re.I):
            group = dues
        else:
            continue
        group[month] = group.get(month, 0.) + row['amount']
    xs = list(credits.values()) or [0.]
    centre = median(xs)
    return centre, min(xs)*.8, median(dues.values()) if dues else 0., .3*centre
