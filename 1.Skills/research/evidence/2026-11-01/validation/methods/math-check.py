import hashlib
import json
from pathlib import Path

OUT = Path(__file__).parent
PACKAGE = OUT.parents[1]
PROJECT = next(p for p in Path(__file__).resolve().parents if (p/'manuscript/source/manuscript').is_dir())

source_low = .7
target_low = .2
tau = .2
source_coverage = source_low * (.1 <= tau) + (1-source_low) * (.9 <= tau)
target_coverage = target_low * (.1 <= tau) + (1-target_low) * (.9 <= tau)
assert source_coverage == .7 and target_coverage == .2

eta, theta1, theta0, theta = .9, 1., 0., .6
adv = eta*theta1+(1-eta)*theta0-theta
conditional_adv = {'correct_payload':theta1-theta,'incorrect_payload':theta0-theta}
assert adv > 0 and conditional_adv['incorrect_payload'] < 0

u = [.10,.20,.55,.60,.90,.99]
g = [.05,.30,.32,.80,.85,.90]
delta = [round(b*(1-a),10) for a,b in zip(u,g)]
assert all(a<=b for a,b in zip(u,u[1:]))
assert all(a<=b for a,b in zip(g,g[1:]))
peaks = [i for i in range(1,len(delta)-1) if delta[i]>delta[i-1] and delta[i]>delta[i+1]]
assert peaks == [1,3]

paths = [PACKAGE/'fixtures/controlled-study.md', PACKAGE/'fixtures/runs.csv',
         PACKAGE/'fixtures/local-literature.md',
         PROJECT/'manuscript/source/manuscript/sections/methods.tex',
         PROJECT/'research-notes/reviews/theory-and-measurement-review.md',
         PROJECT/'research-notes/reviews/narrative-and-experiment-design-review.md',
         PROJECT/'research-notes/reviews/literature-second-review-and-manuscript-revision-notes.md']
result = {'coverage_counterexample':{'tau':tau,'source':source_coverage,'target':target_coverage},
          'terminal_reward_counterexample':{'mean_advantage':adv,'conditional_advantage':conditional_adv},
          'monotone_competence_multiple_peaks':{'u':u,'g':g,'delta':delta,'peak_indices':peaks},
          'shared_parameter':{'example':'L1=.5(psi-1)^2, L2=.5(psi+1)^2, psi=0',
                              'gradient1':-1.,'gradient2':1.,'sum':0.},
          'source_manifest':[{'path':p.relative_to(PROJECT).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths],
          'boundary':'Arithmetic counterexamples verified; no training, real-world retrieval, or project mutation.'}
(OUT/'math-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
