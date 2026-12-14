"""Build the 15-slide presentation from report figures and audited calculations."""
from drawing import *
from PIL import Image
import pandas as pd
from scipy.stats import norm
ROOT=Path(__file__).resolve().parent
scores=pd.read_csv(ROOT/'results/candidate_scores.csv').set_index('Model')
normality=pd.read_csv(ROOT/'results/normality.csv').set_index('Scale')
qq=pd.read_csv(ROOT/'results/qq_residuals.csv')
params=pd.read_csv(ROOT/'results/final_ml_parameters.csv').iloc[0]
(RootRender:=ROOT/'render').mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':14,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#'+INK,'xtick.color':'#'+INK,'ytick.color':'#'+INK})

# Q-Q diagnostics: same exploratory OLS trends as the original HW4 analysis.
for scale in ['Raw','Log']:
 d=qq[qq.Scale==scale];fig,ax=plt.subplots(figsize=(6,3.8),dpi=200)
 ax.scatter(d.Theoretical,d.Residual,s=17,color='#'+B)
 q=np.quantile(d.Residual,[.25,.75]);t=norm.ppf([.25,.75]);slope=(q[1]-q[0])/(t[1]-t[0]);intercept=q[0]-slope*t[0]
 xx=np.array([-2.9,2.9]);ax.plot(xx,intercept+slope*xx,color='#'+TEAL,lw=1.6)
 ax.set(xlabel='Theoretical normal quantile',ylabel='Residual (mm)' if scale=='Raw' else 'Residual (log rainfall)')
 ax.grid(alpha=.12);fig.tight_layout();fig.savefig(ROOT/f'assets/qq_{scale.lower()}.png',facecolor='white');plt.close(fig)
# All 12 IS scores, on a common zero-based axis.
srt=scores.sort_values('IS95')
labels=[f"{r.Scale} · {'Elev.' if r.Trend=='Elevation' else 'Elev. + xy'} · "+{'spherical':'Spherical','matern':'Matérn','exponential':'Exponential'}[r.Covariance] for _,r in srt.iterrows()]
fig,ax=plt.subplots(figsize=(9.4,5.25),dpi=200)
y=np.arange(12);colors=['#'+B if r.Scale=='Log' else '#B8B0B2' for _,r in srt.iterrows()]
ax.barh(y,srt.IS95,color=colors,height=.67)
ax.set_yticks(y,labels,fontsize=12);ax.invert_yaxis();ax.set_xlim(0,1470);ax.set_xlabel('Mean 95% Interval Score (mm) ↓',fontsize=13)
for i,v in enumerate(srt.IS95):ax.text(v+10,i,f'{v:,.1f}',va='center',fontsize=11)
ax.xaxis.grid(alpha=.12);ax.set_axisbelow(True)
fig.tight_layout();fig.savefig(ROOT/'assets/model_scores.png',facecolor='white');plt.close(fig)
# Reported HW5 fold results. Positive values favour Bayesian kriging.
ml=np.array([1038.04,832.46,690.11,1749.34,730.46]);bay=np.array([1002.88,746.68,712.92,1687.00,747.65]);delta=ml-bay
fig,ax=plt.subplots(figsize=(5.4,3.7),dpi=200)
ax.axhline(0,color='#'+MUTED,lw=1);ax.bar(np.arange(1,6),delta,color=['#'+TEAL if d>0 else '#'+B for d in delta],width=.6)
ax.set(xlabel='Held-out fold',ylabel='IS improvement (ML − Bayesian)',xticks=np.arange(1,6),ylim=(-35,105))
for i,d in enumerate(delta):ax.text(i+1,d+(4 if d>0 else -4),f'{d:+.1f}',ha='center',va='bottom' if d>0 else 'top',fontsize=12)
ax.yaxis.grid(alpha=.12);ax.set_axisbelow(True);fig.tight_layout();fig.savefig(ROOT/'assets/fold_improvement.png',facecolor='white');plt.close(fig)

# Helpers for consistent uncluttered layouts.
def picture(s,name,x,y,w,h,crop_top=0):
 path=ROOT/'assets'/name;im=Image.open(path);iw,ih=im.size
 ratio=iw/(ih*(1-crop_top));dw=min(w,h*ratio);dh=dw/ratio
 sh=s.shapes.add_picture(str(path),u(x+(w-dw)/2),u(y+(h-dh)/2),width=u(dw),height=u(dh))
 if crop_top:sh.crop_top=crop_top
 return sh

def table(s,headers,rows,x,y,widths,rowh=55,head_h=58,size=23,highlight=None):
 for j,(head,w) in enumerate(zip(headers,widths)):
  xx=x+sum(widths[:j]);rect(s,xx,y,w,head_h,B,False,False);tx(s,head,xx+13,y+15,w-26,size-1,True,WHITE,max_h=head_h-16)
 for i,row in enumerate(rows):
  yy=y+head_h+i*rowh
  for j,(value,w) in enumerate(zip(row,widths)):
   xx=x+sum(widths[:j]);em=(highlight is not None and i in highlight)
   rect(s,xx,yy,w,rowh,PALE if em else (LIGHT if i%2==0 else WHITE),False,False)
   tx(s,str(value),xx+13,yy+15,w-26,size,em,B if em else INK,max_h=rowh-16)

def take(s,text,y=592,size=24):
 rect(s,52,y,1176,61,PALE);tx(s,text,70,y+14,1140,size,True,B,max_h=47)

# 1
s=p.slides.add_slide(p.slide_layouts[6])
for sh in list(s.shapes):sh._element.getparent().remove(sh._element)
rect(s,0,0,1280,720,WHITE,False,False);rect(s,0,0,10,720,B,False,False)
logo=s.shapes.add_picture(str(ROOT/'assets/sapienza_logo.png'),u(52),u(36),width=u(140),height=u(104.5));logo.crop_top=.23304;logo.crop_bottom=.14007
tx(s,'SAPIENZA',210,62,900,34,True,B);tx(s,'UNIVERSITÀ DI ROMA',212,110,900,19,color=B)
tx(s,'How much does accounting for parameter\nuncertainty affect spatial prediction and\nthe assessment of predictive uncertainty?',62,205,1150,42,True,B,max_h=165)
tx(s,'Rainfall in Basilicata and Calabria · 1970',65,398,1145,29)
tx(s,'Maximum Likelihood kriging → Bayesian kriging',65,446,1145,26,color=MUTED)
tx(s,'Mojtaba Alinejad',65,527,1145,27,True)
tx(s,'Professor: Giovanna Jona Lasinio',65,571,1145,25)
tx(s,'Spatial Statistics · Homework 4 & revised Homework 5',65,622,1145,20,color=MUTED)
note(s,'The question is how much accounting for parameter uncertainty changes both spatial predictions and the assessment of predictive uncertainty. I use the connected HW4 and revised HW5 rainfall analyses to answer it. The focus is the observed results and their limitations, rather than a tutorial on kriging or Bayesian inference.',30)

# 2
s=new('QUESTION & DATA','Predict rainfall where no gauge is available','HW4 pp. 1–4; revised HW5 pp. 1–3. Same 1970 observations and 1,005-point land grid.')
picture(s,'observed_map.png',52,142,395,499)
tx(s,'189 stations → 1,005 grid locations',482,147,735,31,True,B,max_h=81)
tx(s,'Annual rainfall, elevation and projected coordinates. Uneven sampling across an elongated region.',482,235,735,25,max_h=103)
rect(s,468,357,760,106,LIGHT);tx(s,'HW4: choose the model structure',488,371,720,26,True,B);tx(s,'Specify candidates, estimate by ML, select by predictive validation.',488,414,720,23,max_h=63)
rect(s,468,486,760,139,PALE);tx(s,'HW5: change the inferential approach',488,500,720,26,True,B)
tx(s,'Retain log rainfall + elevation + spherical covariance. Use Bayesian estimation and prediction.',488,545,720,24,max_h=76)
note(s,'The response is 1970 annual rainfall at 189 stations, with predictions required at 1005 land-grid locations. Elevation is available at both stations and targets. HW4 specifies candidate scales, trends and covariance families, estimates by maximum likelihood and selects through predictive validation. HW5 retains the selected structure and changes the inferential approach to Bayesian estimation and prediction. Coordinates and rainfall units follow the homework assumptions; no unverified coordinate reference system is imposed.',50)

# 3
s=new('HW4 | MAIN EXPLORATORY FINDING','Elevation explains part of the spatial variability in rainfall','HW4 p. 4. Descriptive association; the scatterplot does not establish a causal effect.')
picture(s,'elevation_scatter.png',52,179,741,385)
rect(s,827,165,401,369,LIGHT)
tx(s,'Correlation = 0.43',847,188,361,30,True,B)
tx(s,'Higher stations tend to be wetter.',847,252,361,26,max_h=98)
tx(s,'Substantial variation remains at similar elevations.',847,354,361,26,max_h=134)
take(s,'Elevation is a covariate; remaining spatial dependence belongs in the residual model.',size=23)
note(s,'Elevation explains part of the spatial variability in rainfall. The observed correlation is 0.43, and the scatter is substantial. This motivates an elevation covariate plus a residual spatial component, rather than treating elevation as a complete explanation. The association is descriptive and is not a causal effect. I also compared adding east and north coordinates; their predictive value is evaluated rather than assumed from a visible map pattern.',55)

# 4
raw=normality.loc['Raw'];log=normality.loc['Log']
s=new('HW4 | GAUSSIAN WORKING ASSUMPTION','Log residuals are more symmetric; symmetry is not Gaussianity','New diagnostic: spatial parametric bootstrap of Shapiro–Wilk W (9,999 simulations). See analysis notes for assumptions.')
tx(s,f'Original scale · skewness {raw.Skewness:.2f}',70,145,550,25,True,B)
tx(s,f'Log scale · skewness {log.Skewness:.2f}',682,145,546,25,True,B)
picture(s,'qq_raw.png',52,184,575,304);picture(s,'qq_log.png',653,184,575,304)
for x,w,stat,pval in [(52,575,raw.W,f'{raw.Spatial_bootstrap_p:.4f}'),(653,575,log.W,f'{log.Spatial_bootstrap_p:.4f}')]:
 rect(s,x,499,w,64,LIGHT);tx(s,f'W = {stat:.3f}  ·  spatially calibrated p = {pval}',x+16,519,w-32,23,True,B,max_h=34)
take(s,'Raw-scale null rejected; log-scale null not rejected. This is not proof of joint Gaussianity.',size=23)
note(s,f'''The same exploratory OLS trends include elevation, east and north on both response scales. Log transformation reduces residual skewness from {raw.Skewness:.2f} to {log.Skewness:.2f}; this alone does not establish Gaussianity. I added a formal Shapiro–Wilk statistic calibrated by 9999 parametric simulations at the same station locations. For each scale I fit a Gaussian spatial null with that trend and spherical covariance, simulate correlated responses and refit the OLS trend before recomputing W. The raw calibrated p-value is {raw.Spatial_bootstrap_p:.4f}; the log p-value is {log.Spatial_bootstrap_p:.4f}. At 5 percent, the raw null is rejected and the log null is not. Naive iid Shapiro p-values are not the inferential result. Calibration is plug-in and conditional on the fitted spherical covariance and chosen diagnostic; it does not prove joint Gaussianity or validate stationarity, isotropy or model selection. Monte Carlo standard errors are {raw.MC_SE:.5f} and {log.MC_SE:.5f}.''',75)

# 5
s=new('HW4 | MODELLING CHOICES','Twelve candidates separate scale, trend and covariance choices','HW4 pp. 5–7. Matérn κ = 1.5 was specified before validation; it was not estimated.')
for x,w,h,b in [(52,345,'2 response scales','Original rainfall\nLog rainfall'),(465,345,'2 mean structures','Elevation\nElevation + east + north'),(878,350,'3 covariance families','Exponential\nSpherical\nMatérn, κ = 1.5')]:
 card(s,x,158,w,221,h,b,LIGHT,24)
tx(s,'×',405,247,40,36,True,B);tx(s,'×',819,247,40,36,True,B)
rect(s,52,414,1176,144,PALE)
tx(s,'Why fix Matérn smoothness at κ = 1.5?',72,432,1136,28,True,B)
tx(s,'A smoother alternative to exponential covariance. κ = 0.5 would duplicate the exponential; κ = 1.5 assumes one mean-square derivative.',72,479,1136,25,max_h=76)
take(s,'Fixing κ keeps the comparison manageable, but does not estimate smoothness from these data.',size=23)
note(s,'The twelve models cross two response scales, two trends and three covariance families. The original report states the rationale for fixed Matérn kappa 1.5: it is a smoother comparison than the exponential, whereas kappa 0.5 is exactly exponential and would duplicate a candidate. Under the Matérn model kappa 1.5 gives one mean-square derivative. It is an assumption, not an estimated result. Range and smoothness play different roles; the data were not used to select among a continuum of smoothness values.',45)

# 6
s=new('HW4 | WHAT THE SCORES MEASURE','The criterion reflects the prediction target','Same five folds, seed 3996; refit ML and krige within training folds. CRPS added in this revision.')
for x,w,h,b in [(52,372,'95% Interval Score','Primary: central 95% predictive intervals.'),(454,372,'RMSE','Predictive means; larger errors receive more weight.'),(856,372,'CRPS','The full predictive distribution.')]:
 card(s,x,151,w,186,h,b,LIGHT,23)
table(s,['Criterion','Preferred model','Score (mm)'],[
 ['95% Interval Score','Log + elevation + spherical',f'{scores.loc[6,"IS95"]:.2f}'],
 ['RMSE','Log + elevation + spherical',f'{scores.loc[6,"RMSE"]:.2f}'],
 ['CRPS','Log + elevation + exponential',f'{scores.loc[2,"CRPS"]:.2f}']],52,367,[335,590,251],rowh=53,head_h=51,size=23)
take(s,'No exact IS tie occurred. Near ties call for judging effect size and stability, not a tie-break rule.',size=22)
note(s,'Interval Score was primary because evaluating central 95 percent prediction intervals was a stated objective. RMSE evaluates the predictive mean, whereas CRPS scores the whole predictive distribution. They are complementary, not a universal hierarchy. I added analytic normal and lognormal CRPS using the same stored out-of-fold predictive distributions, and independently checked it by numerical CDF integration. IS and RMSE choose spherical; CRPS chooses exponential. All three choose log rainfall and elevation. The original exact-tie fallback had no effect: all twelve IS values are distinct at full precision. This is one random partition used for selection, not an independent assessment of the whole selection procedure.',65)

# 7
s=new('HW4 | INTERPRET THE MODEL COMPARISON','Response scale matters more than the leading covariance choice','All 12 published IS/RMSE scores reproduced. CRPS is a new supplementary comparison on the same held-out predictions.')
picture(s,'model_scores.png',38,149,808,424)
rect(s,866,157,362,406,LIGHT)
tx(s,'Every log model\noutperforms every\noriginal-scale model',886,176,322,25,True,B,max_h=104)
tx(s,'Only 0.60% separates the two best IS scores.',886,304,322,24,max_h=98)
tx(s,'CRPS prefers exponential by only 0.11% over spherical.',886,420,322,24,max_h=104)
take(s,'Spherical is a reasonable working choice; the scores do not establish a uniquely best family.',size=23)
note(s,'Log-model Interval Scores range from 1009.6 to 1035.2 mm, versus 1312.7 to 1329.3 for original-scale models. This is strong predictive support for transformation within the candidate set. The spherical and Matérn elevation-log models differ by 6.01 mm, only 0.60 percent in IS. Spherical has a lower fold IS in only two of five folds, although it wins the aggregate score. CRPS instead prefers exponential at 98.664 versus spherical at 98.769, a 0.107 percent difference relative to the better score. Thus the main conclusion about scale and elevation is more robust than the covariance-family ranking. These small differences are descriptive, not a test of statistical significance or proof that the covariance shapes are equivalent. Additional coordinate terms do not improve the best score.',85)

# 8
s=new('HW4 | SELECTED MODEL & PREDICTIONS','The fitted spatial model gives a rainfall surface','HW4 pp. 8–14. Final ML fit uses all 189 observations. Map shows predicted means (mm).')
picture(s,'variogram.png',52,145,688,295)
rect(s,52,457,688,118,LIGHT)
tx(s,'Range 108.9 km  ·  Nugget 0.0194',72,473,648,25,True,B)
tx(s,'Partial sill 0.1363  ·  Total sill 0.1557',72,513,648,24)
tx(s,'Variance units: squared log rainfall',72,549,648,18,color=MUTED)
picture(s,'mean_map.png',788,145,440,427)
take(s,'Elevation association: about 4.05% higher median rainfall per 100 m, within the fitted trend.',size=23)
note(s,'After selection, ML is fitted to all 189 stations. The selected spherical residual covariance has range 108.9 km, partial sill 0.1363 and nugget 0.0194. These are log-scale variance parameters; total sill is their sum. The elevation coefficient is 0.3968 per 1000 m, corresponding to approximately 4.05 percent higher median rainfall per 100 m in the fitted trend, holding the spatial residual component fixed. This is an association, not causation. Universal kriging combines the covariate trend with station information and provides predictive uncertainty. The map shows mean rainfall, not observations. Covariance estimates and selected structure are treated as fixed; trend estimation is already accounted for by the universal-kriging correction. Stationarity and isotropy remain working assumptions.',60)

# 9
s=new('HW5 | CHANGE INFERENCE, RETAIN THE STRUCTURE','Represent parameter uncertainty in the predictive distribution','Revised HW5 pp. 2–6. Same log-elevation-spherical structure; priors fixed across validation folds.')
rect(s,52,151,1176,105,PALE)
tx(s,'The joint posterior describes uncertainty about unknown parameters.',72,167,1136,27,True,B)
tx(s,'Prediction integrates conditional predictive distributions over that posterior.',72,211,1136,25)
table(s,['Modelling choice','Prior used'],[
 ['Trend coefficients','Flat prior for intercept and elevation slope'],
 ['Partial sill','Scaled inverse-χ²: df = 4, scale = 0.1'],
 ['Range','10, 30, …, 610 km; weights ∝ exp(−range / 150)'],
 ['Nugget / partial sill','Uniform on 0, 0.05, …, 1.5']],52,290,[347,829],rowh=53,head_h=51,size=23)
take(s,'Each validation fold has its own training posterior; the final posterior uses all 189 stations.',size=23)
note(s,'Bayesian inference represents epistemic uncertainty about unknown parameters through probability distributions; it does not assert that fixed physical parameters change during prediction. The posterior predictive distribution integrates the conditional predictive distribution over the joint posterior, retaining conditional spatial and observation variation. We keep the selected model structure, so model-selection uncertainty is not propagated. The priors are working choices stated here: flat trend, scaled inverse chi-squared partial sill, an exponentially weighted discrete range prior and uniform relative nugget. The number 150 is a prior scale, not a fixed range. The posterior is recomputed using only training data within each validation fold. Final estimation and mapping use all observations.',60)

# 10
s=new('HW5 | WHAT IS IDENTIFIED BY THE DATA?','The range remains uncertain even after using all stations','Revised HW5 p. 7. Posterior medians and equal-tailed 95% credible intervals, conditional on the selected model.')
table(s,['Parameter','ML estimate','Posterior median','95% credible interval'],[
 ['Intercept','6.270','6.231','5.693–6.564'],
 ['Elevation / 1,000 m','0.397','0.409','0.276–0.540'],
 ['Partial sill','0.136','0.160','0.082–0.410'],
 ['Nugget','0.019','0.022','0.012–0.034'],
 ['Range (km)','108.9','150','90–370']],52,151,[370,210,270,326],rowh=53,head_h=55,size=23,highlight=[4])
tx(s,'Several range–variance combinations remain plausible.',65,494,1150,28,True,B)
tx(s,'Range and partial sill have posterior correlation ≈ 0.79.',65,542,1150,24)
take(s,'Uncertain covariance parameters do not automatically imply very different spatial predictions.',size=23)
note(s,'The range posterior median is 150 km, but the 95 percent credible interval is 90 to 370 km. The data do not determine one correlation distance precisely. Range and partial sill are strongly positively associated in the posterior, about 0.79, so multiple combinations remain plausible. The elevation coefficient is positive throughout its reported credible interval. These intervals describe parameters, not rainfall at a new location. Marginal medians are summaries and are not combined into a single plug-in Bayesian parameter vector. Predictive distributions average over the joint posterior. Parameter uncertainty can coexist with stable predictions because predictions depend on combinations of parameters and on conditioning on observed stations; this is a statistical explanation to assess with the validation and maps, not a claim that uncertainty disappears.',80)

# 11
s=new('HW5 | PRIOR SENSITIVITY','The range shifts; the elevation association is more stable','Revised HW5 pp. 11–13. Full-data prior sensitivity check; no new validation was run for the alternative prior.')
table(s,['Posterior summary','Main prior\nscale 150 km','Alternative prior\nscale 75 km'],[
 ['Median range','150 km','130 km'],
 ['95% credible interval for range','90–370 km','70–290 km'],
 ['Median elevation coefficient','0.409','0.407']],52,157,[538,319,319],rowh=62,head_h=77,size=23)
rect(s,52,452,1176,112,LIGHT)
tx(s,'Different parameters are informed differently by the data.',72,469,1136,28,True,B)
tx(s,'Long-distance covariance is less firmly determined; the positive elevation association persists.',72,514,1136,24,max_h=65)
take(s,'Sensitivity is parameter-specific. This check does not show that the entire analysis is prior-driven.',size=23)
note(s,'Halving the range-prior scale from 150 to 75 shifts the posterior median range from 150 to 130 km. The elevation coefficient barely changes, from 0.409 to 0.407. Thus the result is parameter-specific sensitivity, not wholesale dependence of every conclusion on the prior. Estimating long-distance covariance is difficult with one spatial realisation over a finite uneven network; range–variance trade-offs are consistent with that limited identification. The covariate association is more stable across these two prior specifications. Only one alternative prior was checked, so this is not a comprehensive robustness study. The reported validation and maps still use the main prior; the alternative was not revalidated.',65)

# 12
s=new('HW5 | PREDICTIVE PERFORMANCE','Probabilistic scoring improves more than the point forecast','Revised HW5 pp. 6–7. Same five folds; point predictions compared using median-based MAE.')
table(s,['Measure','Maximum Likelihood\nkriging','Bayesian\nkriging'],[
 ['95% Interval Score ↓','1,009.55','980.65'],
 ['MAE (mm) ↓','134.94','134.22'],
 ['Coverage (target 95%)','92.59%','93.65%']],52,151,[282,247,221],rowh=67,head_h=76,size=21)
picture(s,'fold_improvement.png',815,156,410,303)
tx(s,'IS: −2.86%',66,463,345,31,True,B)
tx(s,'MAE: −0.72 mm',417,463,359,31,True,B)
tx(s,'Only two additional stations fall inside the 95% intervals.',66,519,712,23,max_h=64)
tx(s,'Lower Bayesian IS\nin 3 of 5 folds.',844,496,368,25,True,TEAL,max_h=79)
take(s,'A modest change in predictive uncertainty can improve IS while central predictions stay similar.',size=23)
note(s,'Bayesian interval score improves by 28.90 mm, or 2.86 percent. Median-based MAE improves by only 0.72 mm, from 134.94 to 134.22. Coverage moves from 175 of 189 observations to 177 of 189, closer to but still below 95 percent. The right-hand chart shows fold-specific interval-score improvement; negative bars are folds where Bayesian scores are worse. Only three of five folds favour Bayesian IS. The central predictions barely change, whereas integrating parameter uncertainty changes the predictive distribution enough to improve interval scoring modestly on this split. These overlapping training folds are not independent replicates for a significance test. Scores do not prove exact calibration or universal improvement.',65)

# 13: training-only interval calibration, original outer partition.
s=new('FOLLOW-UP | INTERVAL CALIBRATION','Can calibrating ML intervals improve the score?','Original five-fold partition (seed 3996). Calibration uses training data only; lower Interval Score is better.')
rect(s,52,148,1176,103,LIGHT)
tx(s,'Why investigate calibration?',72,163,1136,26,True,B)
tx(s,'Close ML–Bayesian results prompted a check: can ML reduce penalties for observations outside its intervals?',72,205,1136,23,max_h=65)
tx(s,'Keep ML predictive medians fixed. Tune log-scale predictive spread.',65,274,1150,26,True,B)
for x,w,h,b in [(52,362,'1  TRAIN','Inner cross-validation chooses the spread adjustment with the lowest IS.'),(459,362,'2  FREEZE','Keep that adjustment fixed before evaluating the held-out fold.'),(866,362,'3  TEST','Score the adjusted intervals on the original outer test fold.')]:
 rect(s,x,323,w,160,LIGHT,True)
 tx(s,h,x+20,342,w-40,25,True,B)
 tx(s,b,x+20,389,w-40,21,max_h=88)
arrow(s,422,403,450);arrow(s,829,403,857)
cal=pd.read_csv(ROOT/'results/calibration_original_scores.csv').set_index('Method')
for j,(key,label) in enumerate([('ML','ML kriging'),('Calibrated ML','Calibrated ML kriging'),('Bayesian','Bayesian kriging')]):
 x=52+407*j;rect(s,x,503,362,76,PALE if key=='Bayesian' else LIGHT)
 tx(s,label,x+16,513,330,21,True,B)
 tx(s,f"IS = {cal.loc[key,'IS']:,.2f}",x+16,543,330,26,True,B)
take(s,'Calibration improved ML; Bayesian had the lowest IS of the three methods on this split.',size=23)
note(s,'This follow-up asks whether adjusting ML intervals can reduce the difference in Interval Score. The score balances interval width against the distance of an observation outside the interval, with penalty factor 40 for a 95 percent interval. For each original outer training set, three repetitions of inner five-fold CV provide out-of-fold predictions. A single multiplier of log-scale predictive standard deviation, constrained to 1 through 3, is selected to minimise inner mean IS in millimetres. It is frozen before outer-test scoring. The median exp(m) stays fixed; interval limits become exp(m plus or minus 1.96 times the adjusted standard deviation). The original split gives IS 1009.55 for ML, 1002.56 for calibrated ML and 980.65 for Bayesian. Calibration improves ML by 0.69 percent, but Bayesian retains the lowest IS on this partition. ML point-prediction MAE and median-based RMSE are unchanged. This is a supplementary postprocessing method, not Bayesian parameter integration or a guarantee of 95 percent coverage. The result is explicitly limited to this partition and this score.',55)

# 14
s=new('HW5 | MAPS & LIMITATIONS','The median rainfall maps are very similar','Revised HW5 pp. 14–16. Both maps show predictive medians in mm, using the same colour scale.')
for j,(name,title) in enumerate([('ml_median_map.png','Maximum Likelihood kriging'),('bayes_median_map.png','Bayesian kriging')]):
 x=52+601*j;rect(s,x,142,575,440,WHITE,True);tx(s,title,x+18,155,539,26,True,B,align=PP_ALIGN.CENTER)
 picture(s,name,x+25,195,525,379,crop_top=.088)
take(s,'Similar medians do not mean identical predictive distributions. Extrapolation remains uncertain.',size=23)
note(s,'The two maps show predictive medians on the same scale. Their broad rainfall patterns are very similar, matching the very small MAE improvement. Similar central predictions do not imply identical distributions or parameter certainty. The model still extrapolates geographically and in elevation at some grid points, and Bayesian parameter integration does not correct a wrong mean or covariance model. Random-fold validation mainly measures prediction within the observed network. There are no observed rainfall values at the 1005 grid points with which to score these maps. The requested map-symbol key remains omitted.',55)

# 15
s=new('ANSWER TO THE PRESENTATION QUESTION','Parameter uncertainty matters, but the predictive gains are modest','Findings are conditional on this dataset, selected model structure, priors and validation split.')
rows=[('01','Transformation mattered most','All log models had better IS than all original-scale models.'),('02','Range is not precisely identified','Its posterior is dispersed and prior-sensitive; elevation is more stable.'),('03','Gains remain modest on the original split','Bayesian has the lowest IS, including against calibrated ML; maps stay similar.')]
for j,(n,h,b) in enumerate(rows):
 y=152+125*j;rect(s,52,y,1176,108,LIGHT)
 tx(s,n,72,y+21,75,38,True,B);tx(s,h,164,y+14,1042,28,True,B);tx(s,b,164,y+59,1042,24,max_h=39)
tx(s,'Scope: original random split; selection uncertainty omitted; extrapolation not validated.',65,548,1150,23,color=MUTED,max_h=61)
tx(s,'Next: spatial validation and broader prior sensitivity checks.',65,594,1150,23,max_h=61)
note(s,'Accounting for parameter uncertainty changes probabilistic prediction more visibly than the central rainfall pattern in this example, but the improvement is modest. The main structural choice supported by validation is the logarithmic response scale; covariance-family rankings are much less decisive and vary by score. The range is weakly determined compared with the stability of the elevation coefficient across two priors. The posterior predictive distribution captures parameter uncertainty within the fixed structure, not uncertainty in the structure itself. In the original partition shown here, calibrated ML improves IS from 1009.55 to 1002.56, while Bayesian achieves 980.65. This comparison does not establish a universal winner. These conclusions are conditional on the original random partition and do not validate extrapolation. Next steps include spatially separated validation and broader sensitivity checks. Thank you.',45)

# Footer/progress and structural checks.
assert len(p.slides)==15
for i,s in enumerate(p.slides):
 tx(s,f'{i+1:02d} / 15',1130,678,98,18,color=MUTED)
 for j in range(15):rect(s,52+j*78.4,713,73.4,3,B if j<=i else BORDER,False,False)
out=ROOT/'Spatial_Statistics_Professor_Revision.pptx';p.save(out)
q=Presentation(out);assert len(q.slides)==15
assert zipfile.ZipFile(out).testzip() is None
text='\n'.join(sh.text for sl in q.slides for sh in sl.shapes if sh.has_text_frame)
for phrase in ['Elevation gives a baseline','Allow parameter values to vary','RMSE breaks an exact score tie','Precision agriculture']:
 assert phrase not in text
(ROOT/'slide_text.txt').write_text('\n\n'.join(f'SLIDE {i+1}\n'+'\n'.join(sh.text for sh in sl.shapes if sh.has_text_frame) for i,sl in enumerate(q.slides)))
(ROOT/'textboxes.json').write_text(json.dumps(boxes,indent=2))
print(out)
print('Verified: 15 slides; requested wording removed; speaker notes total 890 seconds.')
