# Foundation Shade Equity Lab & Intelligent Shade Matcher
**Malyka Mabom | Portfolio research prototype**

## Connected beauty research suite

- [Makeup Intelligence Lab · Ulta](https://makeup-intelligence-lab.streamlit.app/) — Makeup reviews, AI rating classification, aspect sentiment and personalized product discovery.
- [Sephora Skincare Intelligence](https://beauty-consumer-intelligence-research.streamlit.app/) — Skincare consumer research, review classification evaluations and explainability.
- [Foundation Shade Equity Lab](https://foundation-shade-equity-lab.streamlit.app/) — Historical foundation shade coverage, equity auditing and cross-brand shade matching.

Source code: [Sephora skincare and Ulta makeup](https://github.com/MalykaMabom205/Sephora-ML-App) · [Foundation Shade Equity Lab](https://github.com/MalykaMabom205/Foundation-Shade-Equity-Lab).

The Makeup Intelligence Lab is the navigation hub for these companion studies. Each app retains its own historical source, data grain, scope and evaluation method. The links do not combine raw records, imply retailer-level comparisons, or establish current product availability. These are independent portfolio projects, not affiliated with Sephora or Ulta.

## Research and application
A reproducible end-to-end historical digital foundation shade audit and cross-brand recommendation system. The primary data are 5,832 named foundation shade records, 99 brands and 250 product lines from The Pudding's 2021 snapshot; the 2018 selected-lines dataset is separate historical context.

### Key results
- 469/5,777 distinct within-line colors (8.12%) had L* <40; 107/250 product lines contained none.
- At the primary exploratory cutoff (ΔE00 ≤5, absolute ΔL* ≤10), median option diversity is 41 alternative brands for lower digital L* vs 76 for other digital L*. Five-brand access at ΔE00 ≤2 is 68.0% vs 92.98%.
- 2,526 of 5,832 records have explicit canonical text evidence. Shared and strict single-label constraints change availability. Missing evidence is not a neutral label.
- 34/34 CIEDE2000 reference pairs passed; 10/10 automated application tests passed in the saved Colab execution and an independent local rerun.

Read the [research report](research/Foundation_Shade_Equity_Research_Report.pdf), [portfolio case study](research/PORTFOLIO_CASE_STUDY.md), [data dictionary](research/DATA_DICTIONARY.md), and [key metrics](research/final_key_metrics.json).

## Project roadmap
| Notebook | Purpose |
|---|---|
| 01 | Audit original 2018 and 2021 snapshots, normalize swatches |
| 02 | Analyze digital coverage, evidence labels, scope sensitivity |
| 03 | Cross-brand matcher, numerical validation, exhaustive benchmark |
| 04 | Query-group access, paired label constraints, conditional stability |
| 05 | Interactive Streamlit dashboard, tests, Colab-native dashboard |
| 06 | Synthesize evidence and regenerate PDF report |

Saved original result ZIPs 02–04 are in research/archives. Notebooks in notebooks/ are clean review copies with cell outputs stripped; Notebook 05 includes the tested Colab-native notebook dashboard (no port forwarding or iframe); the user confirmed its visibility. All app logic and pinned data are unchanged. Notebook 06 includes an embedded report-input archive. Earlier raw-source notebooks may require internet to retrieve the pinned Pudding source.

## Deploy or run locally
See DEPLOYMENT.md. The code and research are complete, with public deployment pending. Do not describe the dashboard as live until you test a hosted URL.

## Application details

An interactive, reproducible Streamlit app combining the cross-brand CIELAB
matcher from Notebook 03 with the recommendation-equity audit from Notebook 04.

## Start here
Extract the ZIP into its own folder. From that directory, with Python 3.11 or 3.12:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python test_app.py
python test_ui.py
python -m streamlit run app.py
```

Open the localhost URL printed in the terminal (normally http://localhost:8501).
The app does not require a Kaggle account, an API key, a model download, or an
internet connection once dependencies are installed.

**Colab:** upload Notebook 05 and run all cells. The embedded ZIP extracts these
same files, installs the exact dependencies, runs both test suites, and renders the native dashboard directly through Block 05. Change the Colab form values and rerun the block. Streamlit server verification is optional in Block 04. Use the local start instructions or deploy from GitHub for the full live Streamlit interface.

**GitHub / Streamlit deployment:** create a repository and upload the contents of
this ZIP (including the hidden `.streamlit` folder and `data/`). In Streamlit
Community Cloud, create an app using the repository/branch and main file
`app.py`; choose Python 3.12 if prompted. The pinned requirements will install.
No repository or public app is published by this package.

## Views
- **Shade Finder:** catalog brand/product/shade or custom HEX; optional excluded
  brand, reference undertone, comparison brand, rank metric, label filter,
  distinct brands, maximum count, distance and lightness gates. Results include
  reference swatch, candidate swatches, distances, evidence, CSV and diagnostics.
  No silent filter relaxation.
- **Brand Coverage:** compare up to five brands, inspect digital depth distribution
  and swatch strips, inspect all-brand counts, span and label completeness, export CSV.
- **Recommendation Equity:** explore the exact saved audit group tables by policy,
  cutoff and depth/label/intersection. Show applicable denominators, option counts,
  threshold/weighting sensitivity, paired constraint losses, conditional
  query-brand bootstrap and ranking comparisons.
- **Methods & Data:** methodology, original source attribution, hashes and license.

## Files
`app.py` is the interface, `app_logic.py` is validated application logic,
`shade_matcher.py` is the unchanged Notebook 03 matcher, `data/` contains a pinned
catalog plus the Notebook 04 group-level outputs and regression fixtures.
`test_app.py` checks exact historical pair counts and filtering;
`test_ui.py` runs real widgets through Streamlit AppTest.
`data/app_provenance.json` and `data/sha256_manifest.json` provide reproducibility.

## Scope and claim boundaries
All records are from the 2021 historical The Pudding snapshot; UI uses the
5,832 named foundation records, 99 brands and 250 product lines. Digital sRGB
swatches converted to Lab are not measurements of actual complexions. Label
extraction and product title scope are unvalidated. Prices, stock, wear and actual
on-skin matching are not modeled. ΔE00 and lightness gates are exploratory. The
equity dashboard is a fixed-catalog access audit, not a test of consumer
discrimination nor predictive accuracy; query-brand resampling stability is not
human-population confidence. Verify all candidate shades in person.

Source: The Pudding, The Naked Truth (2021), https://github.com/the-pudding/data/tree/master/foundation-names
(see included source license and attribution). CIEDE2000 reference: Sharma, Wu and Dalal (2005),
https://www.hajim.rochester.edu/ece/sites/gsharma/ciede2000/
