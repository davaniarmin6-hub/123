# Spatial Statistics — professor-feedback revision

- [Download PowerPoint](Spatial_Statistics_Professor_Revision.pptx)
- [PDF](Spatial_Statistics_Professor_Revision.pdf)
- [Response to feedback, with statistical details](RESPONSE_TO_FEEDBACK.md)
- [گزارش تغییرات فارسی](CHANGES_FA.md)

The deck has **14 slides**, based on revised HW4 and HW5. New analyses are the spatially calibrated normality diagnostic and CRPS comparison. The existing HW5 posterior results and maps are retained from the report. Source repository head at analysis time: `ecdf7a9a5a1d70750583c21542ffcaf53449bacc`.

## Reproduce the additional analyses

From the repository root, with R and `geoR` installed:

```sh
Rscript presentations/Spatial_Statistics_Revision/analysis/analyse.R
python presentations/Spatial_Statistics_Revision/analysis/verify_scores.py
```

The R script reuses the data preparation, ML fits and kriging functions in the revised HW4 Rmd. `hw4_functions.R` is a verbatim extraction of the relevant chunks with the data path adapted. The script writes full-precision candidate scores, per-station out-of-fold predictions, split assignments, convergence diagnostics, normality bootstrap statistics and session information. It uses no test rainfall in fitting.

`verify_scores.py` checks that all published IS/RMSE scores are reproduced within rounding, each candidate predicts each station once out of fold, no exact IS ties occur, and analytic CRPS agrees with independent numerical integration for selected cases.

## Rebuild the deck

Python dependencies: `python-pptx`, `numpy`, `pandas`, `scipy`, `matplotlib`, `Pillow`, `reportlab`, `lxml`, `pymupdf`. The drawing helpers use Liberation Sans for layout measurement and Arial as the presentation font; Liberation Sans is a metrically compatible substitute when exporting on Linux.

```sh
python presentations/Spatial_Statistics_Revision/build_presentation.py
python presentations/Spatial_Statistics_Revision/render_presentation.py
```

PDF export needs LibreOffice. The renderer first uses a standard installation and then an existing workspace-local fallback. Review PNGs are generated under `render/` and are not committed. All graphics and reported analysis outputs needed to rebuild the PPTX are included. Original map image bytes are retained; native PowerPoint crops remove redundant titles where appropriate.

## Main additional findings

- IS and RMSE select log/elevation/spherical; CRPS selects log/elevation/exponential by approximately 0.11% over spherical.
- Spatially calibrated Shapiro–Wilk p-values: original-scale residuals **0.0002**; log residuals **0.2925**. No rejection for the log-scale diagnostic is not proof of joint Gaussianity.
- No exact IS tie occurred; the original fallback criterion was never invoked.

The working normality null uses elevation plus coordinates and spherical covariance; it is distinct from the final elevation-only model. See the response document for limitations and calibration details.
