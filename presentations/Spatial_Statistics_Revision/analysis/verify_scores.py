"""Independent numerical checks of CRPS formulas and report reproduction."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.stats import norm, lognorm
r=Path(__file__).resolve().parent.parent/'results'
s=pd.read_csv(r/'candidate_scores.csv')
expected={1:(1315.89,201.02),2:(1022.67,195.59),3:(1316.60,201.87),4:(1020.25,196.16),5:(1329.29,204.88),6:(1009.55,195.42),7:(1312.73,204.40),8:(1035.17,198.16),9:(1323.15,201.38),10:(1015.56,195.84),11:(1326.96,202.15),12:(1016.90,196.33)}
for _,row in s.iterrows():
 assert abs(row.IS95-expected[int(row.Model)][0])<.015, row
 assert abs(row.RMSE-expected[int(row.Model)][1])<.015, row
pred=pd.read_csv(r/'out_of_fold_predictions.csv')
# CRPS = integral of squared CDF difference, split at the observed value.
for model in [1,2,6,10,12]:
 sample=pred[pred.Model==model].iloc[[0,70,188]]
 scale=s.set_index('Model').loc[model,'Scale']
 for _,row in sample.iterrows():
  dist=norm(loc=row.mu,scale=np.sqrt(row.variance)) if scale=='Raw' else lognorm(s=np.sqrt(row.variance),scale=np.exp(row.mu))
  lo=-np.inf if scale=='Raw' else 0
  value=quad(lambda x:dist.cdf(x)**2,lo,row.Observed,epsabs=1e-6)[0]+quad(lambda x:dist.sf(x)**2,row.Observed,np.inf,epsabs=1e-6)[0]
  assert abs(value-row.CRPS)<1e-4,(model,value,row.CRPS)
# Every candidate has exactly one held-out prediction per station.
assert not pred[['Model','ID']].duplicated().any()
assert pred.groupby('Model').size().eq(189).all()
assert not s.IS95.duplicated().any()
# Retain the paired fold pattern for the nearest IS competitor; no independence test.
a=pred[pred.Model==6].set_index('ID');b=pred[pred.Model==10].set_index('ID')
pd.DataFrame({'Fold':a.Fold,'IS_Matern_minus_Spherical':b.IS95-a.IS95}).groupby('Fold').mean().to_csv(r/'nearest_competitor_fold_differences.csv')
print('All 12 published IS/RMSE scores reproduced; analytic CRPS checked by numerical integration; fold integrity passed; no exact IS ties.')
