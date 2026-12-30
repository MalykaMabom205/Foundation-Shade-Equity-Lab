"""Foundation Shade Equity Lab — Streamlit application (Notebook 05)."""
import html, json
import numpy as np
import pandas as pd
import altair as alt
import streamlit as st
import app_logic as logic
import shade_matcher as engine

st.set_page_config(page_title="Foundation Shade Equity Lab",layout="wide",initial_sidebar_state="expanded")
C=logic.DATA
PAL=['#9C6154','#58798B','#A78266','#806376','#C6A18D']
st.markdown("""
<style>
.block-container{padding-top:2.1rem;padding-bottom:3rem;max-width:1320px}
h1,h2,h3{letter-spacing:-.035em;font-family:Georgia, 'Times New Roman', serif!important}
h1{font-size:clamp(2rem,4vw,3.35rem)!important;line-height:1.04!important}
[data-testid="stSidebar"]{border-right:1px solid #dfd1c9}
[data-testid="stMetric"]{border:1px solid #e4d8d0;border-radius:13px;padding:14px 16px;background:#fffdfb}
.hero{padding:26px 28px 24px;background:linear-gradient(110deg,#F2E5DD,#F7ECE6 55%,#EEDCE1);border:1px solid #E2D1C7;border-radius:17px;margin-bottom:13px}
.hero h1{margin:0 0 8px;color:#39282A}
.hero p{margin:0;color:#5B4B4B;font-size:.99rem;max-width:830px}
.hero-kicker{font-size:.73rem;letter-spacing:.12em;text-transform:uppercase;font-weight:750;color:#794C51;margin-bottom:9px}
.reference{background:#FFFCFA;border:1px solid #E7D9D1;border-radius:13px;padding:12px;display:flex;gap:15px;align-items:center;min-height:118px}
.swatch{border:1px solid #0002;width:90px;height:89px;flex:0 0 90px;border-radius:9px}
.ref-name{font-family:Georgia,serif;font-size:1.26rem;font-weight:bold;margin:0;line-height:1.2}
.details{font-size:.88rem;color:#6D5755;line-height:1.4;overflow-wrap:anywhere}
.ranks{display:grid;grid-template-columns:repeat(auto-fit,minmax(205px,1fr));gap:12px;margin:8px 0 15px}
.match{border:1px solid #E2D7CE;border-radius:13px;overflow:hidden;background:#FFFDFB}
.match-color{height:104px;position:relative;border-bottom:1px solid #0001}
.match-rank{position:absolute;top:8px;left:8px;background:#fffdf5;color:#4C3A37;border-radius:6px;padding:3px 7px;font-size:.73rem;font-weight:bold}
.match-hex{position:absolute;bottom:8px;right:8px;background:#fffdf5;color:#4C3A37;border-radius:6px;padding:3px 7px;font-size:.73rem;font-family:monospace}
.match-body{padding:13px;min-height:160px}
.match-brand{font-weight:750;color:#4B303A;font-size:.83rem}
.match-name{font-family:Georgia,serif;font-size:1.10rem;color:#2F2626;line-height:1.2;margin:5px 0;overflow-wrap:anywhere}
.match-product{font-size:.80rem;color:#6E5A57;line-height:1.3;overflow-wrap:anywhere;min-height:32px}
.match-measures{display:flex;gap:12px;flex-wrap:wrap;margin-top:11px;font-size:.81rem;color:#433535}
.evidence{font-size:.76rem;line-height:1.3;color:#6C5659;margin-top:8px;overflow-wrap:anywhere}
.swatch-strip{display:flex;flex-wrap:wrap;gap:3px;margin:10px 0}
.strip-item{height:35px;width:16px;border:1px solid #0002;border-radius:3px}
.note{border-left:3px solid #B68070;background:#F5EBE3;border-radius:0 8px 8px 0;padding:10px 13px;margin:10px 0;color:#593E3C;font-size:.88rem}
</style>
""",unsafe_allow_html=True)

def esc(x):return html.escape(str(x),quote=True)
def pct(x):return '—' if pd.isna(x) else f'{x:.1%}'
def dec(x,n=2):return '—' if x is None or pd.isna(x) else f'{x:.{n}f}'
def intfmt(x):return '—' if pd.isna(x) else f'{x:,.0f}'
def note(text):st.markdown('<div class="note">'+esc(text)+'</div>',unsafe_allow_html=True)
@st.cache_data(show_spinner=False)
def load():
    logic.verify_data()
    return logic.load_catalog(),logic.load_audit(),json.loads((C/'notebook04_summary.json').read_text())
try: catalog,audit,summary=load()
except Exception as e:
    st.error(f'Unable to load the pinned research data: {e}')
    st.stop()
brands=logic.brand_options(catalog)
def hero(title,desc):
    st.markdown(f'<div class="hero"><h1>{esc(title)}</h1><p>{esc(desc)}</p></div>',unsafe_allow_html=True)
def table(d):
    st.dataframe(d,hide_index=True,width="stretch")
def csv_download(d,label,name):
    st.download_button(label,d.to_csv(index=False).encode('utf-8'),file_name=name,mime='text/csv')
def chart_bars(data,x,y,color=None,percent=False,height=270,x_order=None,tooltips=None):
    enc={'x':alt.X(x+':N',sort=x_order,axis=alt.Axis(labelAngle=-30,title=None)),
        'y':alt.Y(y+':Q',axis=alt.Axis(format='.0%' if percent else ',.0f',title=None),scale=(alt.Scale(domain=[0,1],zero=True) if percent else alt.Scale(zero=True))),
        'tooltip':tooltips or [x,y]}
    if color:
        enc['color']=alt.Color(color+':N',scale=alt.Scale(range=PAL),legend=alt.Legend(title=None))
        enc['xOffset']=color+':N'
        c=alt.Chart(data).mark_bar(cornerRadiusTopLeft=4,cornerRadiusTopRight=4).encode(**enc)
    else:c=alt.Chart(data).mark_bar(color='#9C6154',cornerRadiusTopLeft=4,cornerRadiusTopRight=4).encode(**enc)
    st.altair_chart(c.properties(height=height),width='stretch')

with st.sidebar:
    st.markdown("#### FOUNDATION SHADE EQUITY LAB")
    page=st.radio("Explore",["Shade Finder","Brand Coverage","Recommendation Equity","Methods & Data"],label_visibility="collapsed",key="page")
    st.divider()
    st.caption("Historical 2021 catalog · The Pudding")
    st.write("5,832 foundation records · 99 brands")
    st.caption("Digital swatches only. Product availability and actual on-skin color are not verified.")
    st.divider()
    st.subheader("Beauty research suite")
    st.markdown("[Makeup Intelligence Lab · Ulta](https://makeup-intelligence-lab.streamlit.app/)")
    st.markdown("[Sephora Skincare Intelligence](https://beauty-consumer-intelligence-research.streamlit.app/)")
    st.caption("Independent companion studies; datasets and analytical methods remain separate.")

if page=="Shade Finder":
    hero("Find your shade across brands","Compare a known foundation or custom HEX swatch with historical alternatives using perceptual color distance.")
    left,right=st.columns([1,2.25],gap="large")
    q=None
    with left:
        st.subheader("Your reference")
        mode=st.radio("Reference type",["Catalog shade","Custom HEX"],horizontal=True,key="mode")
        if mode=="Catalog shade":
            demo=engine.query_from_id(catalog,logic.DEMO_ID)
            keys=list(brands)
            bk=st.selectbox("Brand",keys,index=keys.index(demo['brand_key']),format_func=lambda x:brands[x],key='source_brand')
            d=catalog[catalog.brand_key.eq(bk)]
            products=sorted(d['product'].unique(),key=str.casefold)
            pr=st.selectbox("Foundation",products,index=products.index(demo['product']) if demo['product'] in products else 0,key=f"product_{bk}")
            d=d[d['product'].eq(pr)].sort_values(['L_star','research_shade_id'])
            id_options=d.research_shade_id.tolist()
            shade_names=d.set_index('research_shade_id').apply(lambda r:f"{r.shade_display} · #{r.hex_srgb}",axis=1).to_dict()
            chosen=st.selectbox("Shade",id_options,index=id_options.index(logic.DEMO_ID) if logic.DEMO_ID in id_options else 0,
                          format_func=lambda x:shade_names[x],key=f"shade_{bk}_{pr}")
            q=engine.query_from_id(catalog,chosen)
        else:
            hx=st.color_picker("Choose an sRGB color","#382725",key="custom_hex")
            hx_text=st.text_input("Or enter a six-digit HEX (optional)",value="",placeholder="#382725",key="hex_text")
            excluded=st.selectbox("Exclude a brand (optional)",['']+list(brands),format_func=lambda k:brands.get(k,'None'),key="hex_excluded")
            u=st.selectbox("Reference undertone (self-reported)",['','cool','warm','neutral','olive'],format_func=lambda k:k.title() if k else 'Not specified',key="hex_undertone")
            try:q=engine.query_from_hex(hx_text.strip() or hx,excluded,explicit_undertone=u)
            except ValueError as e:st.error(str(e))
        st.subheader("Matching criteria")
        metric=st.selectbox("Ranking method",list(logic.METRIC_NAMES),format_func=lambda v:logic.METRIC_NAMES[v],key="metric")
        policy=st.selectbox("Undertone evidence",['distance','shared_explicit','strict_single','specified'],
                      format_func=lambda v:{'distance':'No undertone restriction','shared_explicit':'Share an explicit label','strict_single':'Strict single explicit label','specified':'Require a specific label'}[v],key="policy")
        wanted=st.selectbox("Required candidate label",['cool','warm','neutral','olive'],key="wanted") if policy=='specified' else 'cool'
        top_k=st.slider("Maximum results",1,12,5,key="top_k")
        one_per=st.checkbox("One shade per alternative brand",True,key="one_per")
        target_choices=['']+[k for k in brands if q is None or k!=q['brand_key']]
        target=st.selectbox("Target brand (optional)",target_choices,format_func=lambda k:brands.get(k,'All other brands' if q and q['brand_key'] else 'All brands'),key="target")
        with st.expander("Distance and lightness limits",expanded=True):
            gate=st.checkbox("Limit CIEDE2000 distance",True,key="gate")
            max_de=st.slider("Maximum ΔE00",0.,15.,5.,.5,key="max_de",disabled=not gate)
            light_gate=st.checkbox("Limit lightness difference",True,key="light_gate")
            max_l=st.slider("Maximum |ΔL*|",0.,50.,10.,1.,key="max_l",disabled=not light_gate)
            st.caption("Cutoffs are exploratory. ΔE00 is always used for the cutoff, even if another ranking method is chosen.")
    with right:
        if q is None:
            st.info("Enter a valid reference swatch to see results.")
        else:
            color='#'+engine.normalize_hex(q['hex'])
            ref_evidence=' + '.join(sorted(q['label_set'])).title() or 'No resolved label'
            if q['mode']=='hex' and q['label_set']:ref_evidence+=' (self-reported)'
            ref_title=(q['brand']+' · '+q['shade']) if q['mode']=='catalog' else 'Custom digital swatch'
            st.markdown(f'<div class="reference"><div class="swatch" style="background:{color}"></div><div><div class="ref-name">{esc(ref_title)}</div><div class="details">{esc(q["product"])}<br>{color} · L* {q["lab"][0]:.2f}<br>{esc(ref_evidence)}</div></div></div>',unsafe_allow_html=True)
            if q['mode']=='catalog':
                with st.expander("Reference description and source evidence"):
                    st.write(q['description'] or 'No source description.')
                    st.caption('Historical text evidence, not a confirmed on-skin undertone.')
            try:
                matches,diag=logic.search(catalog,q,policy=policy,metric=metric,top_k=top_k,one_per_brand=one_per,
                    max_delta_e00=max_de if gate else None,max_lightness_delta=max_l if light_gate else None,target_brand=target,specified_undertone=wanted)
            except ValueError as e:
                st.warning(str(e)); matches=None
            if matches is not None:
                m=st.columns(3)
                m[0].metric("Qualifying shades",f"{diag['rows_after_distance_gate']:,}")
                m[1].metric("Alternative brands" if q['brand_key'] else "Qualifying brands",f"{diag['candidate_brands_after_gate']:,}")
                m[2].metric("Closest eligible ΔE00",dec(diag['nearest_delta_e00_before_gate']))
                st.subheader("Closest alternatives")
                if matches.empty:
                    st.warning("No candidate satisfies all selected criteria. Adjust a cutoff or filter manually; nothing was relaxed.")
                else:
                    if len(matches)<top_k:st.info(f"Only {len(matches)} results satisfy the current filters.")
                    cards=[]
                    for _,r in matches.iterrows():
                        h='#'+engine.normalize_hex(r.hex_srgb)
                        relation={'shared_explicit':'Shared explicit evidence','different_explicit':'Different explicit evidence','not_comparable':'Evidence not comparable'}[r.label_relationship]
                        ev=logic.evidence_display(r.undertone_labels,r.undertone_status)
                        extra='' if metric=='ciede2000' else f' · {logic.METRIC_NAMES[metric]} {r[engine.METRICS[metric]]:.2f}'
                        cards.append(f'<article class="match"><div class="match-color" style="background:{h}"><span class="match-rank">#{int(r["rank"])}</span><span class="match-hex">{h}</span></div><div class="match-body"><div class="match-brand">{esc(r.brand)}</div><div class="match-name">{esc(r.shade_display)}</div><div class="match-product">{esc(r["product"])}</div><div class="match-measures"><strong>ΔE00 {r.delta_e00:.2f}</strong><span>ΔL* {r.delta_L:+.2f}{esc(extra)}</span></div><div class="evidence">{esc(ev)} · {esc(relation)}</div></div></article>')
                    st.markdown('<div class="ranks">'+''.join(cards)+'</div>',unsafe_allow_html=True)
                    cols=['rank','brand','product','shade_display','hex_srgb','delta_e00','delta_e76','rgb_distance','delta_L','undertone_status','undertone_labels','undertone_evidence','research_shade_id']
                    export=matches[cols].copy()
                    with st.expander("View exact distances and evidence"):
                        display=export.rename(columns={'shade_display':'shade','hex_srgb':'HEX','delta_e00':'ΔE00','delta_e76':'ΔE76','rgb_distance':'RGB distance','delta_L':'ΔL*'}).round(3)
                        table(display)
                    csv_download(export,"Download comparison CSV","shade_matches.csv")
                    st.caption(f"Ranked by {logic.METRIC_NAMES[metric]}; positive ΔL* indicates a lighter digital swatch.")
                note("These are historical digital color candidates, not confirmed foundation matches. Verify in person; shade oxidation, lighting, formula, screen calibration and current availability can differ.")
                with st.expander("Search diagnostics"):st.json(diag)

elif page=="Brand Coverage":
    hero("How broad is each shade range?","Compare historical brand assortments by shade count, digital lightness and explicit undertone evidence.")
    overview=logic.brand_summary(catalog)
    m=st.columns(4);m[0].metric("Shade records",f"{len(catalog):,}");m[1].metric("Brands",catalog.brand_key.nunique());m[2].metric("Product lines",catalog.line_id.nunique());m[3].metric("L* <40 records",f"{catalog.lower_lightness.sum():,}")
    default=[k for k in ['juvia\'s place','fenty beauty','maybelline'] if k in brands]
    selected=st.multiselect("Compare brands (up to 5)",list(brands),default=default or list(brands)[:2],max_selections=5,format_func=lambda x:brands[x],key="coverage_brands")
    if selected:
        st.subheader("Depth profile")
        cc=logic.coverage_counts(catalog,selected)
        chart_bars(cc,'L_band','shade_rows','brand',x_order=logic.DEPTH_BANDS,tooltips=['brand','L_band','shade_rows'])
        sub=overview[overview.brand_key.isin(selected)].copy()
        table(sub[['brand','shade_rows','distinct_swatches','product_lines','min_L','max_L','L_span','lower_rows','lower_share','explicit_share']].round(3).rename(columns={'lower_share':'L* <40 share','explicit_share':'Explicit evidence share'}))
        st.subheader("Digital swatch strips")
        for bk in selected:
            d=catalog[catalog.brand_key.eq(bk)].sort_values('L_star').drop_duplicates('hex_srgb')
            # Display at most 100 evenly spaced colors; numerical counts use all records.
            sample=d.iloc[np.unique(np.linspace(0,len(d)-1,min(len(d),100),dtype=int))]
            st.markdown(f"**{esc(brands[bk])}** — {len(d):,} distinct swatches" + (" (100 displayed, evenly sampled)" if len(d)>100 else ""))
            strip=''.join(f'<div class="strip-item" style="background:#{engine.normalize_hex(r.hex_srgb)}" title="{esc(r.shade_display)} - #{engine.normalize_hex(r.hex_srgb)}"></div>' for _,r in sample.iterrows())
            st.markdown('<div class="swatch-strip">'+strip+'</div>',unsafe_allow_html=True)
    else:st.info("Select at least one brand to compare.")
    st.subheader("All-brand catalog")
    sort=st.selectbox("Sort by",['shade_rows','distinct_swatches','L_span','lower_share','explicit_share'],format_func=lambda v:{'shade_rows':'Shade records','distinct_swatches':'Distinct swatches','L_span':'Digital lightness span','lower_share':'Lower-lightness share','explicit_share':'Explicit undertone evidence share'}[v],key='coverage_sort')
    sort_table=overview.sort_values([sort,'brand'],ascending=[False,True]).drop(columns='brand_key')
    table(sort_table.round(3));csv_download(sort_table,"Download brand coverage CSV","brand_coverage.csv")
    note("L* is digital swatch lightness, not an actual person's skin tone. Shade rows may repeat a digital color. Larger range or span alone does not establish brand inclusivity.")

elif page=="Recommendation Equity":
    hero("Does matching access differ?","Explore the fixed-catalog policy audit from Notebook 04. Compare candidate diversity across digital lightness and undertone-evidence groups.")
    a,b,c=st.columns(3)
    with a:policy=st.selectbox("Audit policy",list(logic.POLICY_NAMES),index=1,format_func=lambda p:logic.POLICY_NAMES[p],key='audit_policy')
    with b:cut=st.selectbox("ΔE00 cutoff",[2,5,10],index=1,key='audit_cut')
    with c:group=st.selectbox("Group by",list(logic.GROUP_NAMES),format_func=lambda x:logic.GROUP_NAMES[x],key='audit_group')
    gs=audit['group_policy_summary'];d=logic.audit_slice(gs,group,policy,cut)
    over=gs[(gs.group_type=='all')&(gs.policy==policy)&(gs.cutoff==cut)].iloc[0]
    metrics=st.columns(4)
    metrics[0].metric("Applicable queries",f"{int(over.n_applicable):,} / {int(over.n_total):,}")
    metrics[1].metric("≥1 alternative brand",pct(over.any_share))
    metrics[2].metric("≥5 alternative brands",pct(over.five_share))
    metrics[3].metric("Median alternative brands",intfmt(over.median_candidate_brands))
    note("Rates use applicable queries only. A missing/ambiguous reference label is ineligible for label-dependent policies—not counted as a failed match. The unfiltered policy has no L* gate; other policies use |ΔL*| ≤ 10.")
    st.subheader("Access by group")
    plot=d[['group','n_total','n_applicable','any_share','five_share']].melt(id_vars=['group','n_total','n_applicable'],var_name='endpoint',value_name='share')
    plot['endpoint']=plot.endpoint.map({'any_share':'At least one','five_share':'At least five'})
    chart_bars(plot,'group','share','endpoint',percent=True,height=320,x_order=logic.DEPTH_BANDS if group=='depth_band' else None,
               tooltips=['group','endpoint',alt.Tooltip('share:Q',format='.2%'),'n_applicable','n_total'])
    t=d[['group','n_total','n_applicable','n_any','any_share','n_five','five_share','median_candidate_brands','median_nearest_delta_e00','small_n']].copy()
    for x in ['any_share','five_share']:t[x]=t[x].map(pct)
    t['small_n']=np.where(t.small_n,'Yes','No')
    table(t.round(3).rename(columns={'n_total':'Total','n_applicable':'Applicable','n_any':'≥1 (n)','any_share':'≥1 rate','n_five':'≥5 (n)','five_share':'≥5 rate','median_candidate_brands':'Median brands','median_nearest_delta_e00':'Median nearest ΔE00','small_n':'Applicable n<30'}))
    csv_download(d,"Download selected audit table","equity_group_summary.csv")
    st.subheader("Sensitivity to stricter distances")
    sen=audit['threshold_weighting_sensitivity']
    weighting=st.selectbox("Query weighting",list(sen.weighting.unique()),format_func=lambda x:x.replace('_',' ').title(),key='audit_weight')
    depth=st.selectbox("Lower-lightness threshold (L*)",[35,40,45],index=1,key='audit_depth')
    q=sen[(sen.L_cut==depth)&(sen.outcome=='has_five')&(sen.weighting==weighting)].sort_values('delta_e_cut')
    if not q.empty:
        plot=q.melt(id_vars=['delta_e_cut','lower_n','other_n'],value_vars=['lower_share','other_share'],var_name='group',value_name='share')
        plot['group']=plot.group.map({'lower_share':f'L* < {depth}','other_share':f'L* ≥ {depth}'})
        plot['cutoff']=plot.delta_e_cut.astype(str)
        chart_bars(plot,'cutoff','share','group',percent=True,x_order=['2','5','10'],tooltips=['group','cutoff',alt.Tooltip('share:Q',format='.2%'),'lower_n','other_n'])
        table(q[['delta_e_cut','lower_n','other_n','lower_share','other_share','delta_pp']].round(4))
    st.subheader("Paired undertone constraints")
    pair=audit['paired_policy_effects']
    comparison=st.selectbox("Compare filters",list(pair.comparison.unique()),key='paired_comparison')
    p=pair[pair.comparison==comparison]
    plot=p.melt(id_vars=['group','paired_n'],value_vars=['distance_five_share','filtered_five_share'],var_name='policy',value_name='share')
    plot['policy']=plot.policy.map({'distance_five_share':'Distance only','filtered_five_share':'Label constrained'})
    chart_bars(plot,'group','share','policy',percent=True,tooltips=['group','policy',alt.Tooltip('share:Q',format='.2%'),'paired_n'])
    table(p[['group','paired_n','source_brands','distance_five_share','filtered_five_share','five_loss_pp','median_brands_lost']].round(4))
    with st.expander("Conditional query-brand bootstrap intervals and metric comparisons"):
        st.caption("2,000 query-brand resamples, candidate catalog fixed. Intervals describe conditional stability—not human-population confidence intervals.")
        table(audit['conditional_brand_bootstrap'].round(4))
        table(audit['metric_group_comparison'].round(4))
    note("Neither catalog access nor agreement with CIEDE2000 measures real-world accuracy or demographic fairness. All thresholds are exploratory.")

else:
    hero("Methods & data","Transparent, reproducible retrieval and statistical audit.")
    st.markdown("### Research pipeline")
    st.markdown("1. Normalize historical digital HEX swatches.\n2. Convert sRGB to CIELAB (D65).\n3. Rank other-brand swatches using CIEDE2000, CIE76 or RGB distance.\n4. Apply explicit undertone and digital lightness constraints without relaxing filters.\n5. Examine candidate availability, option diversity and paired constraint effects.")
    st.markdown("### What the numbers mean")
    st.markdown("**ΔE00** is perceptual digital color difference; smaller values indicate closer swatches. **ΔL*** is candidate L* minus reference L*; a positive value is lighter. An explicit undertone is extracted from historical product text, not inferred from the pixel. A shared label is not verification of compatibility.")
    st.markdown("### Source & limitations")
    st.markdown("Historical [The Pudding — The Naked Truth](https://github.com/the-pudding/data/tree/master/foundation-names) catalog (2021). [Sharma, Wu & Dalal CIEDE2000 reference](https://www.hajim.rochester.edu/ece/sites/gsharma/ciede2000/).")
    st.write("Notebook 03 verified 34 reference color-pair tests; Notebook 04 reconciled all 5,832 query rows at three cutoffs. Notebook 05 uses the saved outputs, not current retailer inventory.")
    st.caption("Unvalidated product-title scope and text evidence; digital swatches differ by display, lighting, product formula, oxidation and photography. No skin-tone ground truth or consumer-match outcome exists in this dataset. No claim of real-world matching accuracy or discrimination can be made.")
    with st.expander("Data provenance and original license"):
        st.json(json.loads((C/'app_provenance.json').read_text()))
        st.text((C/'SOURCE_LICENSE.txt').read_text())
    st.download_button("Download source attribution", (C/'SOURCE_ATTRIBUTION.txt').read_bytes(),file_name="SOURCE_ATTRIBUTION.txt")
st.divider()
st.caption("Foundation Shade Equity Lab · Malyka Mabom · 2021 research snapshot · Digital comparisons only")
