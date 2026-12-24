# Foundation Shade Equity Lab & Intelligent Shade Matcher
**Malyka Mabom | Data science / responsible recommendation systems**

## Problem
Foundation assortments can be large without providing equally useful options across digital shade depths. This research asks how catalog coverage and explicit undertone evidence influence cross-brand recommendation availability.

## Method
Normalized digital color swatches; applied sRGB to CIELAB; built deterministic CIEDE2000, CIE76 and RGB retrieval; verified 34/34 numerical CIEDE2000 pairs; benchmarked 5,832 named shade queries across 99 brands and 250 product lines; conducted conditional query-brand bootstrap and threshold/weighting sensitivity; created a Streamlit app.

## Findings
- 8.12% (469/5,777) of distinct within-line digital swatches had L* <40; 107/250 product lines had none.
- At the primary cutoff, both depth groups had at least one other-brand candidate, yet median option diversity was 41 vs 76 brands.
- At ΔE00 ≤2, five-brand access was 68.0% vs 92.98%; at ≤5 it was 99.16% vs 99.96%. Absolute ΔL* ≤10 in both comparisons.
- Explicit canonical labels were present for 2,526/5,832 rows; strict single-label policies change available options.
- Ten app tests passed in saved Colab execution and independent local rerun. A notebook-native dashboard replaced the blank Colab proxy preview; saved swatches and tables were verified, and the user confirmed visibility. Six local native-preview scenarios passed. Public Streamlit deployment is not verified.

## Deliverables
Six notebooks, source manifests, statistical tables, five-page research report, color-distance engine, interactive dashboard, test suites and deployment-ready source.

## Limits
Historical digital swatches, not skin measurements, matched consumers, current inventory or evidence of consumer discrimination; exploratory thresholds and unvalidated text label extraction. Not a trained predictive ML model.

## Resume bullets
- Built a reproducible foundation shade coverage and cross-brand retrieval pipeline over 5,832 historical shade records and 99 brands, using CIELAB, CIEDE2000, CIE76 and RGB distance.
- Quantified catalog access disparities under alternate color-distance and undertone filters through stratified metrics, paired policy comparisons and 2,000 conditional query-brand bootstrap resamples.
- Developed and tested a Streamlit shade finder and equity dashboard with explainable distance scores, missing-evidence handling and no-match abstention; passed 10 automated regression/widget tests.

**Project status:** Research and application code complete; public deployment pending. Add a live link only after checking deployment.
