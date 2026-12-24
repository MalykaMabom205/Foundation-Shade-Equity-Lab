"""Regenerate the final PDF from the pinned, verified research tables."""
from pathlib import Path
import argparse,hashlib,json,math
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,white
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape

BASE=Path(__file__).resolve().parent
P=BASE/'inputs'
def verify():
    m=json.loads((P/'sha256_manifest.json').read_text())
    for f,h in m.items():assert hashlib.sha256((P/f).read_bytes()).hexdigest()==h,f
    return len(m)
def data(n,f):return pd.read_csv(P/f'nb{n:02d}'/f)
def meta(n):return json.loads((P/f'nb{n:02d}'/f'notebook{n:02d}_summary.json').read_text())
def exact():
    s2,s3,s4=[meta(i) for i in (2,3,4)]
    assert s2['core_rows']==s3['core_query_and_candidate_rows']==s4['queries']==5832
    assert s2['source_hashes_sha256']['2021']==s3['source_sha256']==s4['source_sha256']
    assert s2['core_brands']==s3['core_brands']==s4['brands']==99
    assert s2['core_lines']==s3['core_product_lines']==s4['product_lines']==250
    assert s3['reference_pairs_passed']==34 and s4['notebook03_reconciliation_passed']
    a=data(4,'group_policy_summary.csv')
    assert a.query("group_type=='all' and policy=='distance' and cutoff==5").iloc[0].n_total==5832
    return s2,s3,s4
W,H=letter; M=46; BODY=W-2*M
ink=HexColor('#252A33'); muted=HexColor('#596574'); navy=HexColor('#18283D'); blue=HexColor('#436A83'); terr=HexColor('#A96755'); pale=HexColor('#F3EEE8'); line=HexColor('#D7DDE1'); bg=HexColor('#FCFBF9')
fontdir=Path('/usr/share/fonts/truetype/dejavu')
for name,file in [('Body','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf'),('Title','DejaVuSerif.ttf')]:
    if (fontdir/file).exists():pdfmetrics.registerFont(TTFont(name,str(fontdir/file)))
    else:pdfmetrics.registerFont(pdfmetrics.Font(name,'Helvetica-Bold' if name=='Bold' else 'Times-Roman' if name=='Title' else 'Helvetica','WinAnsiEncoding'))
def p(c,s,y,size=10.4,leading=15.0,width=BODY,x=M,color=ink,font='Body'):
    st=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading,textColor=color,spaceAfter=0)
    ob=Paragraph(s,st);_,h=ob.wrap(width,1000);ob.drawOn(c,x,y-h);return y-h
def line_text(c,s,x,y,font='Body',size=9,color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,y,s)
def h2(c,s,y):
    return p(c,s,y,15,19,font='Bold',color=navy)-8
def page(c,n,title,sub):
    c.setFillColor(bg);c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(navy);c.rect(0,H-11,W,11,fill=1,stroke=0)
    line_text(c,'FOUNDATION SHADE EQUITY LAB  /  RESEARCH REPORT',M,H-34,'Bold',8.3,muted)
    y=p(c,title,H-56,27,31,font='Title',color=navy)-8
    y=p(c,sub,y,10,14,color=muted)-16
    c.setStrokeColor(line);c.line(M,y,W-M,y);return y-19
def finish(c,n):
    c.setStrokeColor(line);c.line(M,38,W-M,38)
    line_text(c,'Malyka Mabom  •  December 2026  •  Historical digital catalog research',M,23,'Body',8,muted)
    c.setFont('Bold',8);c.setFillColor(muted);c.drawRightString(W-M,23,f'{n:02d} / 05');c.showPage()
def table(c,rows,widths,y,small=9.1):
    ps=ParagraphStyle('cell',fontName='Body',fontSize=small,leading=small+3,textColor=ink)
    hs=ParagraphStyle('head',fontName='Bold',fontSize=small,leading=small+3,textColor=white)
    cells=[[Paragraph(escape(str(v)),hs if i==0 else ps) for v in row] for i,row in enumerate(rows)]
    t=Table(cells,colWidths=widths,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('ROWBACKGROUNDS',(0,1),(-1,-1),[white,pale]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,-1),(-1,-1),.5,line)]))
    _,h=t.wrap(BODY,1000);t.drawOn(c,M,y-h);return y-h-12
def stat(c,x,y,w,value,label,detail):
    c.setFillColor(pale);c.roundRect(x,y-83,w,83,8,fill=1,stroke=0)
    p(c,value,y-10,23,27,width=w-20,x=x+10,font='Title',color=navy)
    p(c,label,y-40,9.3,12,width=w-20,x=x+10,font='Bold')
    p(c,detail,y-55,8.1,10,width=w-20,x=x+10,color=muted)
def bars(c,y,items,maximum=100,unit='%',label_width=150):
    x=M+label_width; w=BODY-label_width-57
    for label,v,color in items:
        line_text(c,label,M,y-12,'Body',9.4)
        c.setFillColor(HexColor('#E7E9EA'));c.roundRect(x,y-18,w,17,3,fill=1,stroke=0)
        c.setFillColor(color);c.roundRect(x,y-18,max(.5,w*v/maximum),17,3,fill=1,stroke=0)
        line_text(c,f'{v:.2f}{unit}' if unit=='%' else f'{v:g}{unit}',x+w+8,y-12,'Bold',9.2)
        y-=28
    return y-8
def build(out):
    verify();s2,s3,s4=exact()
    c=canvas.Canvas(str(out),pagesize=letter)
    c.setTitle('Foundation Shade Equity Lab | Research Report')
    c.setAuthor('Malyka Mabom')
    # PAGE 1
    y=page(c,1,'Foundation Shade Equity Lab','Color coverage, perceptual retrieval and recommendation access in a historical beauty catalog')
    y=p(c,'<b>Research question.</b> Which products and brands cover a broader range of digital lightness and explicit undertone evidence, and how do distance and undertone constraints change cross-brand discovery?',y,12.2,18)-23
    ww=(BODY-20)/3
    stat(c,M,y,ww,'5,832','Foundation records','2021 core cohort')
    stat(c,M+ww+10,y,ww,'99','Brands','250 product lines')
    stat(c,M+2*(ww+10),y,ww,'34 / 34','Reference tests','CIEDE2000 validation')
    y-=109
    y=h2(c,'Executive findings',y)
    for lead,body in [
        ('Unequal catalog depth','469 of 5,777 distinct within-line colors (8.12%) had digital L* below 40. 107 of 250 named foundation lines lacked any such color.'),
        ('Options, not just existence','At the primary cutoff (distance ≤5, absolute lightness difference ≤10), both depth groups had at least one alternative; median qualifying brands were 41 vs 76.'),
        ('Stricter criteria expose gaps','At ΔE00 ≤2, access to five different brands was 68.0% vs 92.98%; at ≤5 the disparity was 0.80 percentage points.'),
        ('Text evidence is incomplete','Only 2,526 of 5,832 rows had any resolved canonical undertone evidence. Filtering on shared or strict labels reduces the applicable population and option count.')
    ]:
        y=p(c,'<b>'+lead+'.</b> '+body,y,10.5,15)-9
    y-=5
    c.setFillColor(pale);c.roundRect(M,y-68,BODY,68,8,stroke=0,fill=1)
    p(c,'<b>Interpretation boundary.</b> This is a descriptive audit of historical digital swatches and a deterministic retrieval system. It does not measure skin-tones, verified product fit, current stock or consumer discrimination.',y-10,10.2,14,width=BODY-24,x=M+12)
    finish(c,1)
    # PAGE 2
    y=page(c,2,'01 / Data and coverage','Two separate historical snapshots; primary analysis uses a transparent named-foundation title heuristic.')
    cohorts=data(2,'cohort_sizes.csv')
    rows=[['Cohort','Rows','Brands / lines','Distinct line colors','L* <40']]
    for key,name in [('selected_2018_lines','2018 selected lines'),('all_2021_listings','2021 full catalog'),('core_named_foundation','2021 core named')]:
        r=cohorts[cohorts.cohort==key].iloc[0];rows.append([name,f'{r.source_rows:,}',f'{r.brands} / {r.product_lines}',f'{r.distinct_line_colors:,}',f'{r.lower_L40_colors:,} ({r.lower_L40_color_share:.1%})'])
    y=table(c,rows,[136,63,90,104,BODY-393],y)
    y=p(c,'Both snapshots had valid HEX for all source rows. Repeated colors within each product-line unit are collapsed for coverage; named shade rows are retained for recommendation evaluation. The 2018 source lacked shade identifiers; the two snapshots have different sampling frames and are not a trend test.',y,9.8,14)-14
    y=h2(c,'Observed coverage examples',y)
    b=data(2,'2021_core_brand_metrics.csv').set_index('brand')
    chosen=["Juvia's Place","Morphe","FENTY BEAUTY by Rihanna","KVD Vegan Beauty","Smashbox"]
    rows=[['Brand (historical)','Lines','Median L* span','L* <40 colors','Lower + cool-only lines']]
    for nm in chosen:
        r=b.loc[nm];rows.append([nm,int(r.product_lines),f'{r.median_line_span:.1f}',f'{r.row_weighted_lower_color_share:.1%}',f'{r.lines_with_lower_cool_only}/{r.product_lines}'])
    y=table(c,rows,[158,50,92,95,BODY-395],y,8.65)
    y=p(c,'Illustrative profiles, not a leaderboard: Juvia’s Place and Morphe had broad observed lightness spans in one sampled line each; Fenty had lower-lightness cool-only evidence in all three sampled lines. KVD and Smashbox illustrate multi-line evidence. Missing text is not proof of absent undertones.',y,9.8,14)-9
    y=p(c,'Shade-count vs span Spearman ρ = 0.639 (237 eligible core lines); vs lower-lightness share ρ = 0.330. Count alone is not an inclusivity measure. Independent text annotation remains pending.',y,9.8,14)
    finish(c,2)
    # PAGE 3
    y=page(c,3,'02 / Retrieval and validation','Perceptual distance ranking, cross-brand exclusion and explicit filter abstention.')
    y=p(c,'HEX swatches are interpreted as sRGB (D65), linearized, converted through XYZ to CIELAB, and ranked by RGB Euclidean, CIE76 or CIEDE2000. CIEDE2000 adjusts lightness, chroma and hue differences; lower scores mean closer digital colors. The engine excludes all source-brand shades, applies user-selected gates, and never relaxes a failed policy silently.',y)-16
    y=h2(c,'Exhaustive cross-brand benchmark',y)
    metrics=data(3,'metric_summary.csv')
    rows=[['Rank metric','Mean top-1 ΔE00','Median top-1 ΔE00','Top-1 agreement*','Top-5 overlap*']]
    names={'ciede2000':'CIEDE2000','cie76':'CIE76','rgb':'RGB'}
    for r in metrics.itertuples():
        rows.append([names[r.metric],f'{r.mean_top1_delta_e00:.3f}',f'{r.median_top1_delta_e00:.3f}',f'{r.top1_ID_agreement_with_e00:.1%}',f'{r.mean_top5_ID_overlap_with_e00:.1%}'])
    y=table(c,rows,[98,109,112,103,BODY-422],y,8.9)
    y=p(c,'*Agreement and overlap use CIEDE2000’s own ranking as reference, not human labels. All 5,832 queries were evaluated against other brands. All 34 published numerical pairs passed; maximum absolute error was 0.0000495 and maximum symmetry error was zero.',y,9.7,13.7)-15
    y=h2(c,'Example: Juvia’s Place, Sudan / 100',y)
    ex=data(3,'fixed_example_candidates.csv')
    ex=ex[ex.search_variant=='distance_only'].head(3)
    for r in ex.itertuples():
        c.setFillColor(HexColor('#'+str(r.hex_srgb)));c.roundRect(M,y-39,50,39,5,fill=1,stroke=0)
        line_text(c,str(r.brand),M+61,y-12,'Bold',10)
        line_text(c,str(r.shade_display)[:45],M+61,y-28,'Body',9.5,muted)
        c.setFont('Bold',10);c.setFillColor(ink);c.drawRightString(W-M,y-16,f'ΔE00 {r.delta_e00:.3f}')
        y-=50
    y=p(c,'Default example gives 15 qualifying shade rows across 10 brands. Shared explicit cool evidence returns 3 brands; strict single-label support returns 2. These are historical digital candidates, not product-fit endorsements.',y-2,9.7,14)
    finish(c,3)
    # PAGE 4
    y=page(c,4,'03 / Recommendation access','Primary endpoint: at least five alternative brands. Lower digital L* <40 (n=475); other L* ≥40 (n=5,357).')
    y=h2(c,'Five-brand access changes with the cutoff',y)
    sens=data(4,'threshold_weighting_sensitivity.csv')
    d=sens[(sens.L_cut==40)&(sens.outcome=='has_five')&(sens.weighting=='shade_row')].sort_values('delta_e_cut')
    for r in d.itertuples():
        line_text(c,f'ΔE00 ≤ {r.delta_e_cut}',M,y-9,'Bold',10,navy);y-=15
        y=bars(c,y,[('Lower L*',100*r.lower_share,terr),('Other L*',100*r.other_share,blue)])
    y-=3
    y=p(c,'The primary cutoff 5 has a small five-brand access gap (−0.80 pp; conditional 95% resampling interval −1.69 to −0.14 pp). Yet median alternative brands are 41 vs 76. At cutoff 2 the gap is −24.98 pp and remains about −25 to −26 pp under equal-brand, equal-line and unique-within-brand-HEX weighting.',y,9.8,14)-11
    y=h2(c,'Cool-only intersection: paired eligible queries',y)
    paired=data(4,'paired_policy_effects.csv')
    rows=[['Policy','Lower L* (n=57)','Other L* (n=332)']]
    for g,name in [('shared vs distance','Shared explicit'),('strict vs distance','Strict single')]:
        q=paired[paired.comparison==g].set_index('group')
        if g=='shared vs distance':rows.append(['Distance only',f"{q.loc['Lower L*, cool-only','distance_five_share']:.2%}",f"{q.loc['Other L*, cool-only','distance_five_share']:.2%}"])
        rows.append([name,f"{q.loc['Lower L*, cool-only','filtered_five_share']:.2%}",f"{q.loc['Other L*, cool-only','filtered_five_share']:.2%}"])
    y=table(c,rows,[BODY-252,126,126],y)
    y=p(c,'Shared evidence does not show a lower-L* cool-only disadvantage on this endpoint, whereas strict single evidence does. Both compare the same eligible queries. Resampled query brands (2,000 replicates; candidate catalog fixed) describe stability conditional on this catalog, not population inference.',y,9.7,14)
    finish(c,4)
    # PAGE 5
    y=page(c,5,'04 / Conclusions and next steps','A reproducible portfolio research prototype, not a commercial matching or demographic fairness claim.')
    y=h2(c,'Practical implications',y)
    for a,b in [('Retail design','Report depth span, depth-bin counts, explicit undertone evidence and product-line denominators rather than shade count alone.'),('Recommendation design','Show similarity, coverage and label evidence separately. Abstain when constraints fail; offer adjustable cutoffs and clearly label uncertain evidence.'),('Future validation','Collect calibrated physical color measurements and consented human match judgments; test reproducibility under lighting, formula, oxidation and wear; independently annotate product type and undertones.')]:
        y=p(c,'<b>'+a+'.</b> '+b,y,10.1,14.5)-8
    y=h2(c,'Reproducibility and product status',y)
    y=p(c,'Source SHA-256 and original manifests are retained; Notebook 06 checks consistency across Notebooks 02–04. Notebook 05’s 7 matcher tests and 3 Streamlit widget tests passed in the saved Colab run and independent local rerun. The original proxy preview failed. The replacement notebook-native dashboard rendered swatches and tables in the saved Colab run, and the user confirmed visibility. The standalone Streamlit app is ready for local deployment; no hosted app has been verified.',y,10.1,14.5)-13
    y=h2(c,'References and data attribution',y)
    refs=[
        ('The Pudding. Beauty Brawl (2018).','https://github.com/the-pudding/data/tree/master/makeup-shades'),
        ('The Pudding. The Naked Truth (2021).','https://github.com/the-pudding/data/tree/master/foundation-names'),
        ('Sharma, G., Wu, W., & Dalal, E. N. (2005). CIEDE2000 implementation notes and test data.','https://www.hajim.rochester.edu/ece/sites/gsharma/ciede2000/')]
    for label,url in refs:
        y=p(c,'<b>'+escape(label)+'</b><br/><link href="'+url+'" color="#436A83">'+url+'</link>',y,9.2,13)-7
    y=p(c,'Original source license retained (MIT notice in archive); raw source versions identified by Git blobs and SHA-256 in the summary files. See the data dictionary and notebooks for denominators, heuristic labels and exploratory gates.',y,9.1,13,color=muted)
    assert y>50
    finish(c,5)
    c.save()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=BASE/'Foundation_Shade_Equity_Research_Report.pdf');args=ap.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True);build(args.output);print('Wrote',args.output)
