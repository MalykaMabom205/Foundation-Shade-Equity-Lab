# Deployment and verification

## Local preview (no Colab proxy)
Use Python 3.12. Extract this archive, open a terminal inside the folder containing app.py, then run:

    python -m pip install -r requirements.txt
    python test_app.py
    python test_ui.py
    python -m streamlit run app.py

Open the local URL printed in the terminal. If dependencies are already installed, no account, API key or network is needed. Windows PowerShell may use 'py -3.12 -m pip' and 'py -3.12 -m streamlit' instead.

## Colab
Open Notebook 05 and run all cells. Block 05 displays an interactive Colab-native form with swatch images, tables and charts. It does not require a server, iframe or proxy. Change settings and rerun Block 05. Optional Block 04 verifies the standalone Streamlit server; for the full live interface run locally or deploy separately.

## GitHub / hosted app (user-controlled)
1. Create a GitHub repository, for example foundation-shade-equity-lab. Choose visibility deliberately; review dataset attribution, original-code licensing and privacy before making public.
2. Extract the ZIP; upload root files and folders including data/, .streamlit/, notebooks/, research/, and .github/. Do not just upload the ZIP as a single file.
3. Check GitHub Actions test results (workflow included; not yet run on GitHub).
4. Sign in to Streamlit Community Cloud, create a new app from the repo and branch, set main file app.py and choose Python 3.12. Follow the provider's visibility and deployment prompts.
5. When the hosted URL starts, test below. Only then add its link to your portfolio. No repository, account or app deployment is created by this archive.

## Acceptance checklist
- [ ] Home / Shade Finder: default Juvia's Place Sudan 100, CIEDE2000 ≤5 and |ΔL*|≤10, 15 shade rows / 10 alternative brands; five results returned.
- [ ] Shared explicit cool: 3 qualifying brands; strict single explicit: 2.
- [ ] ΔE00 cutoff zero: no matches; clearly worded abstention.
- [ ] Custom HEX: valid six-digit input; invalid input rejected; shared label requires evidence.
- [ ] Brand Coverage: select up to five brands; chart, table and CSV update.
- [ ] Recommendation Equity: lower vs other L* at cutoff 5 median 41 / 76 brands; at cutoff 2 five-brand access 68.0% / 92.98%; applicable denominators shown.
- [ ] Methods & Data: data provenance and limitations visible.
- [ ] All pages work at desktop and mobile width; verify browser render (not yet completed).
- [ ] Verify public link and citation before announcing deployment.

## Regenerate final report
Install pandas and reportlab, then run:

    python research/report_source/build_report.py --output research/Foundation_Shade_Equity_Research_Report.pdf

Or upload Notebook 06 to Colab and run all cells.

**Licensing:** the original source MIT notice and attribution are included in data/ and report inputs; no new license chosen for Malyka's project code. Decide on one before public distribution.
