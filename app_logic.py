"""Pure data and application logic; verified against Notebooks 03 and 04."""
from pathlib import Path
import hashlib, json
import numpy as np
import pandas as pd
import shade_matcher as engine

BASE=Path(__file__).resolve().parent
DATA=BASE/'data'
DEPTH_BANDS=['<35','35–<50','50–<65','65–<80','≥80']
POLICY_NAMES={'unfiltered':'Cross-brand only (no L* gate)','distance':'Distance + lightness','shared_explicit':'Shared explicit label','strict_single':'Strict single label'}
GROUP_NAMES={'depth':'Lower vs other L*','depth_band':'Digital lightness bands','label':'Undertone evidence','intersection':'Lightness × undertone','label_status':'Evidence status'}
METRIC_NAMES={'ciede2000':'CIEDE2000','cie76':'CIE76','rgb':'RGB Euclidean'}
STATUS_NAMES={'single_explicit':'Single explicit','mixed_explicit':'Mixed explicit','mention_unresolved':'Mention unresolved','no_undertone_mention':'No undertone mention'}
DEMO_ID='NT2021-03070'

def verify_data():
    manifest=json.loads((DATA/'sha256_manifest.json').read_text())
    for name,expected in manifest.items():
        if hashlib.sha256((DATA/name).read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Integrity check failed for {name}')
    return manifest

def load_catalog():
    raw=pd.read_csv(DATA/'shade_catalog_2021.csv',dtype={'research_shade_id':str,'hex_srgb':str,'name':str,'specific':str},keep_default_na=False)
    core=engine.prepare_catalog(raw[raw.product_scope.eq('core_named_foundation')])
    assert len(core)==5832 and core.brand_key.nunique()==99 and core.line_id.nunique()==250
    core['label_known']=core.undertone_status.isin(['single_explicit','mixed_explicit'])
    core['lower_lightness']=core.L_star.lt(40)
    return core

def load_audit():
    return {name:pd.read_csv(DATA/f'{name}.csv') for name in ['group_policy_summary','paired_policy_effects','threshold_weighting_sensitivity','conditional_brand_bootstrap','metric_group_comparison','metadata_availability']}

def brand_options(catalog):
    return catalog.groupby('brand_key').brand.first().sort_values(key=lambda x:x.str.casefold()).to_dict()

def evidence_display(labels,status):
    return str(labels).replace('|',' + ').title() if engine.label_set(labels,status) else STATUS_NAMES.get(status,'Unresolved')

def search(catalog,query,*,policy='distance',metric='ciede2000',top_k=5,one_per_brand=True,
           max_delta_e00=5.,max_lightness_delta=10.,target_brand='',specified_undertone='cool'):
    if policy not in ('distance','shared_explicit','strict_single','specified'):
        raise ValueError('Unknown search policy.')
    if policy in ('shared_explicit','strict_single') and not query['label_set']:
        raise ValueError('The reference has no explicit undertone evidence. Choose distance-only or a specific candidate label; no filter has been relaxed.')
    if policy=='strict_single' and (len(query['label_set'])!=1 or query['undertone_status'] not in ('single_explicit','user_supplied')):
        raise ValueError('Strict single-label matching requires a single explicit reference label. Choose shared evidence instead.')
    if policy=='specified' and specified_undertone not in engine.CANONICAL_LABELS:
        raise ValueError('Select a canonical candidate undertone.')
    filt='none' if policy=='distance' else specified_undertone if policy=='specified' else 'shared_explicit'
    return engine.search_shades(catalog,query,metric=metric,scope='core',top_k=int(top_k),one_per_brand=one_per_brand,
                undertone_filter=filt,single_only=policy=='strict_single',
                max_lightness_delta=max_lightness_delta,max_delta_e00=max_delta_e00,target_brand=target_brand)

def brand_summary(catalog):
    s=catalog.groupby('brand_key').agg(brand=('brand','first'),shade_rows=('research_shade_id','size'),
            distinct_swatches=('hex_srgb','nunique'),product_lines=('line_id','nunique'),
            min_L=('L_star','min'),max_L=('L_star','max'),lower_rows=('lower_lightness','sum'),
            explicit_rows=('label_known','sum')).reset_index()
    s['L_span']=s.max_L-s.min_L
    s['lower_share']=s.lower_rows/s.shade_rows
    s['explicit_share']=s.explicit_rows/s.shade_rows
    return s

def coverage_counts(catalog,selected):
    t=catalog[catalog.brand_key.isin(selected)]
    count=pd.crosstab(t.brand_key,t.digital_L_bin).reindex(index=selected,columns=DEPTH_BANDS,fill_value=0)
    names=brand_options(catalog)
    count.index=[names[k] for k in count.index]
    count.index.name='brand'
    return count.reset_index().melt(id_vars='brand',var_name='L_band',value_name='shade_rows')

def audit_slice(t,group,policy,cutoff):
    d=t[(t.group_type==group)&(t.policy==policy)&(t.cutoff==cutoff)].copy()
    return d.sort_values('group',key=lambda s:s.map({x:i for i,x in enumerate(DEPTH_BANDS)}).fillna(99) if group=='depth_band' else s)
