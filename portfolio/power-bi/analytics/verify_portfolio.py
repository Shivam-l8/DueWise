"""Verify published portfolio data and native report references without Power BI Desktop."""
from pathlib import Path
import csv, json, unittest, sys, collections
from datetime import date,timedelta
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'analytics'))
from quality_lab import run
def readcsv(n):
 with (ROOT/'data'/n).open(encoding='utf-8') as f:
  return list(csv.DictReader(f))
def j(p):return json.loads(p.read_text())
class PortfolioChecks(unittest.TestCase):
 def test_demo_spend(self):
  tx=readcsv('normalized_transactions.csv')
  purchases=[r for r in tx if r['Kind']=='Purchase']
  self.assertEqual(len(tx),51);self.assertEqual(len(purchases),50)
  self.assertEqual(sum(-int(r['Amount cents']) for r in purchases),179138)
  self.assertEqual(sum(-int(r['Amount cents']) for r in purchases if r['Detected recurring']=='Yes'),93588)
  self.assertEqual(len(readcsv('recurring_candidates.csv')),4)
 def test_forecast(self):
  events=readcsv('forecast_events.csv');ref=readcsv('forecast_reference_default_7_days.csv')
  for delay in range(15):
   balances=[]; bal=64000
   for i in range(30):
    d=date(2026,12,5)+timedelta(days=i)
    bal+=sum(int(r['Amount cents']) for r in events if date.fromisoformat(r['Scheduled date'])+timedelta(days=delay if r['Delay eligible']=='Yes' else 0)==d)
    balances.append(bal)
   self.assertEqual(balances[-1],282602)
   if delay==7:
    self.assertEqual(min(balances+[64000]),-17699)
    self.assertEqual(sum(x<0 for x in balances),5)
    self.assertEqual(balances,[round(float(r['Delayed CAD'])*100) for r in ref])
   if delay==0:
    self.assertEqual(min(balances+[64000]),64000)
    self.assertEqual(balances,[round(float(r['Baseline CAD'])*100) for r in ref])
 def test_detector_counts(self):
  rows=readcsv('evaluation.csv')
  enhanced=[r for r in rows if r['Method']=='DueWise']
  self.assertEqual(sum(int(r['True positives']) for r in enhanced),7)
  self.assertEqual(sum(int(r['False positives']) for r in enhanced),2)
  self.assertEqual(sum(int(r['False negatives']) for r in enhanced),2)
 def test_quality_reproducible(self):
  b,e,t,q=run()
  self.assertEqual(q,j(ROOT/'data'/'quality_lab_summary.json'))
  self.assertEqual(q['raw_rows'],1435)
  self.assertEqual(q['raw_rows'],q['accepted_rows']+q['duplicate_rows']+q['rejected_rows'])
  self.assertEqual(len(b),36)
  snapshot=readcsv('quality_batches.csv')
  for row,expected in zip(snapshot,b):
   self.assertEqual(tuple(row.values()),tuple(map(str,expected)))
  self.assertEqual(sum(int(r['Exception Rows']) for r in readcsv('quality_exceptions.csv')),q['duplicate_rows']+q['rejected_rows'])
 def test_model_and_report(self):
  m=j(ROOT/'DueWise.SemanticModel/model.bim')['model']; tables={t['name']:t for t in m['tables']}
  self.assertEqual(len(tables),15); self.assertEqual(len(m['relationships']),10)
  self.assertEqual(sum(len(t.get('measures',[])) for t in tables.values()),70)
  for r in m['relationships']:
   for side in ('from','to'):
    self.assertIn(r[side+'Column'],[c['name'] for c in tables[r[side+'Table']]['columns']])
  p=ROOT/'DueWise.Report/definition/pages'; pages=j(p/'pages.json')['pageOrder']
  self.assertEqual(len(pages),5)
  self.assertEqual(len(list(p.rglob('visual.json'))),65)
  for name in pages:
   vs=[j(f) for f in (p/name/'visuals').glob('*/visual.json')]
   for i,z in enumerate(vs):
    a=z['position']; self.assertGreaterEqual(a['x'],0);self.assertGreaterEqual(a['y'],0)
    self.assertLessEqual(a['x']+a['width'],1440);self.assertLessEqual(a['y']+a['height'],900)
    for role in z['visual'].get('query',{}).get('queryState',{}).values():
     for pr in role['projections']:
      typ,field=next(iter(pr['field'].items()));t=tables[field['Expression']['SourceRef']['Entity']]
      self.assertIn(field['Property'],[f['name'] for f in t['measures' if typ=='Measure' else 'columns']])
    for zz in vs[i+1:]:
     b=zz['position'];self.assertFalse(a['x']<b['x']+b['width'] and b['x']<a['x']+a['width'] and a['y']<b['y']+b['height'] and b['y']<a['y']+a['height'])
if __name__=='__main__':unittest.main(verbosity=2)
