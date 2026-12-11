"""Analyze the explicitly synthetic fixed-test-set fixture; never trains a model."""
from pathlib import Path
import csv
import hashlib
import itertools
import json
import math
import platform
import statistics

PACKAGE=Path(__file__).resolve().parents[2]
FIXTURE=PACKAGE/'fixtures'
OUT=Path(__file__).resolve().parent
rows=list(csv.DictReader((FIXTURE/'runs.csv').open(encoding='utf-8')))
assert len(rows)==30
records={}
for row in rows:
    for k in ['seed','n_total','accepted','errors']:row[k]=int(row[k])
    key=(row['domain'],row['method'],row['seed'])
    assert key not in records, key
    assert 0<=row['errors']<=row['accepted']<=row['n_total']
    row['risk_pct']=100*row['errors']/row['accepted'] if row['accepted'] else None
    row['coverage_pct']=100*row['accepted']/row['n_total']
    records[key]=row

summary=[]
for domain in sorted({r['domain'] for r in rows}):
    for method in sorted({r['method'] for r in rows}):
        subset=[records[(domain,method,i)] for i in range(1,6)]
        vals=[r['risk_pct'] for r in subset]
        sd=statistics.stdev(vals)
        half=2.7764451051977987*sd/math.sqrt(5)
        summary.append(dict(domain=domain,method=method,seeds=5,n_total_per_seed=1000,
          accepted_per_seed=700,errors_per_seed=[r['errors'] for r in subset],
          mean_error_count=statistics.mean(r['errors'] for r in subset),
          risk_pct=statistics.mean(vals),risk_seed_sd_pp=sd,
          risk_seed_t95_lower_pct=statistics.mean(vals)-half,
          risk_seed_t95_upper_pct=statistics.mean(vals)+half,
          coverage_pct=statistics.mean(r['coverage_pct'] for r in subset)))

comparisons=[]
for domain in sorted({r['domain'] for r in rows}):
    for a,b in [('linear_matched','max_softmax'),('mlp_extra_labels','max_softmax'),('mlp_extra_labels','linear_matched')]:
        diffs=[records[(domain,a,i)]['risk_pct']-records[(domain,b,i)]['risk_pct'] for i in range(1,6)]
        mean=statistics.mean(diffs)
        sd=statistics.stdev(diffs)
        half=2.7764451051977987*sd/math.sqrt(5)
        null=[abs(statistics.mean(s*d for s,d in zip(signs,diffs))) for signs in itertools.product([-1,1],repeat=5)]
        p=sum(v>=abs(mean)-1e-12 for v in null)/len(null)
        comparisons.append(dict(domain=domain,a=a,b=b,difference_pp=mean,seed_paired_differences_pp=diffs,
          seed_t95_lower_pp=mean-half if sd>1e-12 else None,seed_t95_upper_pp=mean+half if sd>1e-12 else None,
          seed_t95_status='exploratory normality assumption' if sd>1e-12 else 'not reported: identical rounded seed effects do not establish zero uncertainty',
          exact_signflip_p=p,p_holm=None))
ordered=sorted(range(len(comparisons)),key=lambda i:comparisons[i]['exact_signflip_p'])
last=0
for rank,i in enumerate(ordered):
    last=max(last,min(1,(len(ordered)-rank)*comparisons[i]['exact_signflip_p']))
    comparisons[i]['p_holm']=last

heat_rows=list(csv.DictReader((FIXTURE/'heatmap_counts.csv').open(encoding='utf-8')))
heat=[]
for r in heat_rows:
    counts=[int(r['predicted_negative']),int(r['predicted_positive'])]
    n=sum(counts)
    heat.append(dict(true_label=r['true_label'],denominator=n,counts=counts,
                     row_percentages=[100*x/n for x in counts]))

hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [FIXTURE/'runs.csv',FIXTURE/'heatmap_counts.csv',FIXTURE/'controlled-study.md']}
result=dict(status='synthetic log reaggregation; no model training or case-level predictions',
 python_version=platform.python_version(),inputs_sha256=hashes,summary=summary,comparisons=comparisons,heatmap=heat,
 inference_scope='seed variability conditional on the fixed test sets; no instance-sampling or acceptance-overlap uncertainty',
 interval_assumption='t intervals use 5 independent paired seed effects and approximate normality; exploratory only',
 signflip_assumption='exact enumeration requires independent exchangeable sign-symmetric paired seed effects under the null; minimum two-sided p at n=5 is 0.0625')
(OUT/'computed-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (OUT/'aggregates.csv').open('w',encoding='utf-8',newline='') as f:
    fields=['domain','method','seeds','n_total_per_seed','accepted_per_seed','mean_error_count','risk_pct','risk_seed_sd_pp','risk_seed_t95_lower_pct','risk_seed_t95_upper_pct','coverage_pct']
    w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(summary)
with (OUT/'paired-comparisons.csv').open('w',encoding='utf-8',newline='') as f:
    fields=['domain','a','b','difference_pp','seed_t95_lower_pp','seed_t95_upper_pp','exact_signflip_p','p_holm']
    w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(comparisons)
print(json.dumps(result,ensure_ascii=False,indent=2))
