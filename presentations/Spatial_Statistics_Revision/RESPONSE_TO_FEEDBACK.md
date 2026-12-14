# Response to the presentation feedback

This revision reduces the presentation from **25 to 15 slides**, including a supplementary original-partition interval-calibration comparison. It retains the HW4 → HW5 narrative and makes the main question explicit:

> How much does accounting for parameter uncertainty affect spatial prediction and the assessment of predictive uncertainty?

The speaker notes allocate approximately **14 minutes 50 seconds**, leaving a short transition margin. This is a speaking guide, not a measured rehearsal. The revised HW4 and HW5 reports remain unchanged.

## Feedback → change → result

| Feedback | Revision | New slide(s) |
|---|---|---|
| Too long; too much familiar methodology | Removed Tobler's-law and industry-applications slides, the numerical teaching example, extended kriging explanations and posterior-sampling tutorial. Combined the introduction and used a results-based final slide rather than a separate thank-you slide. | All; 15-slide deck |
| Old slide 3: clarify the relationship between homeworks | HW4 specifies, estimates by ML and selects a geostatistical structure by predictive validation. HW5 retains that selected structure and changes to Bayesian estimation and prediction. | 2, 9 |
| Old slide 6: replace “Elevation gives a baseline” | Used the requested title “Elevation explains part of the spatial variability in rainfall”. Described elevation consistently as a covariate and the relationship as an association, not causation. | 3, 8 |
| Old slide 7: symmetry is insufficient; add a formal test accounting for spatial dependence | Added a Shapiro–Wilk statistic calibrated by 9,999 spatial parametric simulations at the actual station locations. Refit the exploratory OLS trend in every simulation. The plot residuals include elevation, east and north on both scales. Raw p = 0.0002; log p = 0.2925. These are model-conditional diagnostics, not proof of joint Gaussianity. | 4; analysis details below |
| Old slide 8: justify fixed Matérn κ = 1.5 | Recovered the stated rationale from the original Rmd: a smoother candidate; κ = 0.5 duplicates exponential covariance. Explained that κ = 1.5 assumes one mean-square derivative and that smoothness was not estimated. | 5 |
| Old slide 9: explain the criterion hierarchy and compare IS, RMSE and CRPS | Kept IS primary because central 95% prediction intervals were a stated HW4 target. Distinguished mean accuracy (RMSE), whole-distribution quality (CRPS), and interval quantiles (IS). Added CRPS for all 12 candidates using exactly the original folds and predictive distributions. IS/RMSE choose spherical; CRPS chooses exponential. All three choose log rainfall plus elevation. | 6–7 |
| Old slide 9: exact ties and practically negligible differences | Verified that no exact IS tie occurred. Removed the tie-break rule from the presentation. Reported the 0.60% IS gap between spherical and Matérn and the 0.11% CRPS gap between exponential and spherical. The notes report that spherical beats Matérn on fold IS in only two of five folds. Near ties are interpreted by size and stability, without a significance claim. | 6–7 |
| Old slide 14: “allow parameter values to vary” is misleading | Replaced it with epistemic uncertainty represented by the joint posterior and integration of conditional predictive distributions over that posterior. Clarified fold-specific training posteriors and the final full-data posterior. | 9 |
| Emphasise scale vs covariance choice | Every log model has lower IS than every original-scale model. The preferred covariance family changes with scoring criterion, with very small gaps. The spherical model remains a reasonable working choice, not a uniquely established covariance truth. | 7, 15 |
| Emphasise uncertain range vs stable elevation coefficient | Retained the parameter table and 90–370 km range credible interval. Discussed limited range identification, range–partial-sill dependence (posterior correlation ≈ 0.79), and the comparatively stable elevation association. | 10–11 |
| Emphasise 2.86% IS gain vs 0.72 mm MAE gain and similar maps | Retained the comparison, added the reported fold-specific IS changes, and interpreted modest probabilistic-scoring gains alongside almost unchanged central forecasts. No claim of significant or universal improvement. | 12, 14–15 |
| Give prominence to results and limitations | Retained the prior sensitivity comparison, maps, coverage below nominal 95%, one random partition, selection optimism/uncertainty, and extrapolation limits. | 6–7, 10–15 and notes |

## Additional computation: model-choice criteria

The 12-candidate HW4 analysis was rerun from repository revision `ecdf7a9a5a1d70750583c21542ffcaf53449bacc`, using the same R `sample` split with seed **3996**, five folds, two ML starts, parameter limits, universal-kriging prediction target and back-transformation. All 12 reported IS and RMSE values reproduce to their published rounding. CRPS was newly calculated; it was **not** part of the original selection procedure.

| Criterion | Preferred candidate | Score (mm) |
|---|---|---:|
| Mean 95% Interval Score | Log / elevation / spherical, model 6 | 1009.5513 |
| RMSE of predictive means | Log / elevation / spherical, model 6 | 195.4233 |
| Mean CRPS | Log / elevation / exponential, model 2 | 98.6641 |

For spherical, CRPS is **98.7693**. The exponential improvement relative to the better CRPS is about **0.107%**. The second-best IS is the log/elevation/Matérn model at **1015.5625**, around **0.60%** above spherical. The precise values are in `results/candidate_scores.csv`.

There are **no exact IS ties**. Folds have overlapping training sets. We do not apply an independence-based test to fold differences or interpret these small gaps as a demonstrated population-level performance difference. Selection and assessment share the same partition, so the selected score may be optimistic. Repeated or spatially separated validation is a future check, not an analysis claimed here.

CRPS was evaluated analytically for the normal predictive distributions on the original scale and lognormal predictive distributions for log models. Selected cases were independently checked against numerical integration of the squared CDF difference. Scores are in millimetres. No interval-width comparison was added to the slides.

## Additional computation: normality with spatial dependence

The residuals are exactly those described by the exploratory Q–Q plots:

- Original scale: OLS rainfall ~ elevation + east + north.
- Log scale: OLS log(rainfall) ~ elevation + east + north.

For each scale separately:

1. Fit a Gaussian spatial null by ML using the same covariates and spherical covariance at the 189 actual locations.
2. Generate **9,999** correlated Gaussian responses from this fitted null.
3. Refit the OLS trend for each simulated response and compute Shapiro–Wilk **W** on those residuals.
4. Use the lower-tail calibration `p = (1 + number(W_sim <= W_observed)) / (9999 + 1)`.

| Response scale | Residual skewness | W | Spatial bootstrap p | Monte Carlo SE |
|---|---:|---:|---:|---:|
| Original | 0.8891 | 0.947114 | 0.0002 | 0.00014 |
| Log | −0.0991 | 0.988573 | 0.2925 | 0.00455 |

At the 5% level, the original-scale Gaussian spatial null is rejected by this diagnostic; the log-scale null is not rejected. A failure to reject is **not proof** of marginal or joint Gaussianity.

The simulations preserve spatial dependence under a **fitted working spherical covariance**. This is a plug-in, model-conditional parametric bootstrap, not a distribution-free spatial normality test. It does not account for the original model-selection process, uncertainty about covariance-family specification, nonstationarity or anisotropy. The ordinary iid Shapiro–Wilk p-values are retained in the results CSV for transparency but are **not used as the inferential conclusion**. The statistic uses OLS residuals and does not depend on re-estimated covariance parameters, so covariance is fitted for the generating null and the **OLS trend** is refitted in each replicate. Re-estimating covariance inside a replicate would not change that replicate's chosen W statistic.

Null-fit parameters differ from the final elevation-only model because these exploratory diagnostics include coordinates: original-scale range ≈ 44.04 km; log-scale range ≈ 89.14 km. The final selected elevation-only ML range remains **108.8744 km**. This distinction prevents confusing the Q–Q diagnostic model with the final selected model.

## Existing HW5 results: retained, not newly rerun

The following values and map images come from the revised HW5 report. They were not represented as a new Bayesian rerun:

- Range posterior median 150 km; 95% credible interval 90–370 km.
- With range-prior scale 75 instead of 150 km: posterior median range 130 km; elevation coefficient 0.407 instead of 0.409.
- Maximum Likelihood kriging / Bayesian kriging: IS 1009.55 / 980.65, median-based MAE 134.94 / 134.22 mm, coverage 92.59% / 93.65%.
- Bayesian IS is lower in **three of five folds**; the right-hand chart on slide 12 uses the reported rounded fold scores.
- Median maps remain similar. The original two images and their common colour scale are retained, without a map-symbol key as previously requested.

The revised deck does not add interval-width comparisons, an explanation of the non-finite Bayesian arithmetic mean, or the removed spatial-correlation-distance tutorial. Credible intervals for parameters are retained because their interpretation is central to the professor's feedback.

## Reproduction and verification

See `README.md` for commands. R 4.5.0 and geoR 1.9-6 were used; `results/sessionInfo.txt` records the runtime. The presentation was opened/exported through LibreOffice, all 15 slides were rendered and visually inspected, and the PPTX ZIP structure and page count were checked.
