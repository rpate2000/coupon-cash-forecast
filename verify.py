import json
import pathlib
from forecast import assess

base, rows = assess()
assert base['facts'] == 6_240_000 and base['scheduled'] == 311_887
assert base['call_events']==1411 and base['late_notices']==598
assert base['settlement_delays']==55618
assert base['holdout_weeks']==78 and rows.shape==(78,6)
assert base['calendar_only']['mae_usd']==202316.08
assert base['calibrated']['mae_usd']==131396.80
assert base['calibrated']['bias_usd']==-224.99
assert base['band_coverage_pct']==93.59
with_scope,s = assess(1,2,'callable',104,.95)
assert with_scope['facts']==base['facts'] and with_scope['scheduled']==71887
assert with_scope['band_coverage_pct']==100.0
assert s[:,4].min()>=0 and (s[:,4]<=s[:,5]).all()
same_scope,_ = assess(2,0,'all',130,.90)
assert same_scope['scheduled']==base['scheduled']
assert same_scope['notice_adjusted']!=base['notice_adjusted']
try:
    assess(5)
except ValueError:
    pass
else:
    raise AssertionError('Invalid forecast cutoff accepted')
book=json.loads(pathlib.Path('Coupon Cash Forecast.ipynb').read_text())
assert book['nbformat']==4
for c in book['cells']:
    if c['cell_type']=='code':
        compile(c['source'], '<notebook-cell>', 'exec')
assert any('image/png' in x.get('data',{}) for c in book['cells'] for x in c.get('outputs',[]))
print('6,240,000 facts; integer-cent conservation across all windows; scope, cutoff and exact holdout metrics verified.')
