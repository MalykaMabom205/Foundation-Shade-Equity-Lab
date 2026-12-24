"""Historical digital swatch retrieval, not verified on-skin matches."""
import re
import numpy as np
import pandas as pd

CANONICAL_LABELS={'cool','warm','neutral','olive'}
METRICS={'ciede2000':'delta_e00','cie76':'delta_e76','rgb':'rgb_distance'}
LAB_COLS=['L_star','a_star','b_star']
RGB_COLS=['R','G','B']

def brand_key(brand):
    return ' '.join(str(brand).strip().casefold().split())

def normalize_hex(value):
    h=str(value).strip().upper()
    if not re.fullmatch(r'#?[0-9A-F]{6}',h):
        raise ValueError('Enter a six-digit sRGB hex color, e.g. #80523A.')
    return h.removeprefix('#')

def rgb_to_lab(rgb):
    """Assumed sRGB, D65 reference white; same transform as notebooks 01/02."""
    rgb=np.asarray(rgb,float)/255.0
    linear=np.where(rgb<=0.04045,rgb/12.92,((rgb+0.055)/1.055)**2.4)
    matrix=np.array([[0.4124564,0.3575761,0.1804375],
                     [0.2126729,0.7151522,0.0721750],
                     [0.0193339,0.1191920,0.9503041]])
    xyz=linear @ matrix.T
    q=xyz/np.array([0.95047,1.,1.08883])
    delta=6/29
    f=np.where(q>delta**3,np.cbrt(q),q/(3*delta**2)+4/29)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],axis=-1)

def ciede2000(lab1,lab2):
    """Broadcastable NumPy implementation; kL=kC=kH=1.
    Sharma, Wu & Dalal (2005), Color Research & Application 30(1), 21–30.
    https://www.hajim.rochester.edu/ece/sites/gsharma/ciede2000/
    """
    x,y=np.asarray(lab1,float),np.asarray(lab2,float)
    if x.shape[-1]!=3 or y.shape[-1]!=3:
        raise ValueError('Lab values must have final dimension 3.')
    L1,a1,b1=np.moveaxis(x,-1,0)
    L2,a2,b2=np.moveaxis(y,-1,0)
    C1=np.hypot(a1,b1); C2=np.hypot(a2,b2)
    Cbar=(C1+C2)/2
    G=0.5*(1-np.sqrt(Cbar**7/(Cbar**7+25.0**7)))
    ap1=(1+G)*a1; ap2=(1+G)*a2
    Cp1=np.hypot(ap1,b1); Cp2=np.hypot(ap2,b2)
    hp1=np.mod(np.degrees(np.arctan2(b1,ap1)),360)
    hp2=np.mod(np.degrees(np.arctan2(b2,ap2)),360)
    hp1=np.where(Cp1==0,0,hp1);hp2=np.where(Cp2==0,0,hp2)
    dLp=L2-L1;dCp=Cp2-Cp1
    raw_dhp=hp2-hp1
    # Avoid floating-point branch changes exactly at the 180-degree discontinuity.
    raw_dhp=np.where(np.abs(np.abs(raw_dhp)-180)<=1e-12,np.copysign(180,raw_dhp),raw_dhp)
    zero=(Cp1*Cp2)==0
    dhp=np.where(zero,0,np.where(raw_dhp>180,raw_dhp-360,np.where(raw_dhp<-180,raw_dhp+360,raw_dhp)))
    dHp=2*np.sqrt(Cp1*Cp2)*np.sin(np.radians(dhp/2))
    Lbar=(L1+L2)/2;Cpbar=(Cp1+Cp2)/2
    hsum=hp1+hp2
    hpbar=np.where(zero,hsum,np.where(np.abs(raw_dhp)<=180,hsum/2,
                        np.where(hsum<360,(hsum+360)/2,(hsum-360)/2)))
    T=1-0.17*np.cos(np.radians(hpbar-30))+0.24*np.cos(np.radians(2*hpbar))+0.32*np.cos(np.radians(3*hpbar+6))-0.20*np.cos(np.radians(4*hpbar-63))
    delta_theta=30*np.exp(-((hpbar-275)/25)**2)
    RC=2*np.sqrt(Cpbar**7/(Cpbar**7+25.0**7))
    SL=1+0.015*(Lbar-50)**2/np.sqrt(20+(Lbar-50)**2)
    SC=1+0.045*Cpbar
    SH=1+0.015*Cpbar*T
    RT=-np.sin(np.radians(2*delta_theta))*RC
    u=dLp/SL;v=dCp/SC;w=dHp/SH
    return np.sqrt(np.maximum(0,u*u+v*v+w*w+RT*v*w))

def label_set(labels,status):
    if status not in ('single_explicit','mixed_explicit') or pd.isna(labels):
        return set()
    return set(str(labels).split('|')) & CANONICAL_LABELS

def prepare_catalog(d):
    """Normalize minimal columns from Notebook 02; preserve historical source identities."""
    required={'research_shade_id','brand','product','name','specific','description','url','hex_srgb',
              'product_scope','title_format','undertone_status','undertone_labels','undertone_evidence',
              *LAB_COLS,*RGB_COLS}
    missing=required-set(d.columns)
    if missing: raise ValueError(f'Missing catalog fields: {sorted(missing)}')
    d=d.copy().sort_values('research_shade_id',kind='stable').reset_index(drop=True)
    if not d.research_shade_id.is_unique:raise ValueError('Research shade IDs are not unique.')
    d['brand_key']=d.brand.map(brand_key)
    d['hex_srgb']=d.hex_srgb.map(normalize_hex)
    # Read ID string, no float parsing; preserve programmatically extracted codes.
    for c in ('name','specific','description','undertone_labels','undertone_evidence'):
        d[c]=d[c].fillna('').astype(str)
    d['shade_display']=d.apply(lambda r:' / '.join(dict.fromkeys([x for x in [r['name'],r['specific']] if x.strip()])) or r['description'],axis=1)
    if not np.isfinite(d[LAB_COLS+RGB_COLS].to_numpy(dtype=float)).all(): raise ValueError('Catalog colors must be finite.')
    return d

def find_source_shades(catalog,brand='',product='',shade='',limit=30):
    """Literal substring search for named/coded historical records; returned IDs are selectable."""
    d=catalog
    for term,col in [(brand,'brand'),(product,'product')]:
        if term:d=d[d[col].str.contains(str(term),case=False,regex=False,na=False)]
    if shade:
        fields=d[['name','specific','description']].astype(str).agg(' '.join,axis=1)
        d=d[fields.str.contains(str(shade),case=False,regex=False,na=False)]
    cols=['research_shade_id','brand','product','shade_display','description','hex_srgb','L_star','undertone_status','undertone_labels','title_format']
    return d[cols].head(limit).copy()

def query_from_id(catalog,shade_id):
    q=catalog.loc[catalog.research_shade_id.eq(str(shade_id))]
    if len(q)!=1:raise ValueError(f'Unknown shade ID {shade_id!r}. Use find_source_shades first.')
    r=q.iloc[0]
    return dict(mode='catalog',id=str(r.research_shade_id),brand=str(r.brand),brand_key=str(r.brand_key),
                product=str(r['product']),shade=str(r.shade_display),hex=str(r.hex_srgb),
                lab=r[LAB_COLS].to_numpy(float),rgb=r[RGB_COLS].to_numpy(float),
                label_set=label_set(r.undertone_labels,r.undertone_status),
                undertone_status=str(r.undertone_status),title_format=str(r.title_format),
                description=str(r.description))

def query_from_hex(hex_value,excluded_brand='',explicit_undertone='',title_format='format_unconfirmed'):
    h=normalize_hex(hex_value);rgb=np.array([int(h[i:i+2],16) for i in (0,2,4)],float)
    label=explicit_undertone.strip().lower()
    if label and label not in CANONICAL_LABELS:raise ValueError('Explicit undertone must be cool, warm, neutral, olive or blank.')
    return dict(mode='hex',id='custom-hex',brand=str(excluded_brand),brand_key=brand_key(excluded_brand),
                product='',shade='Custom digital swatch',hex=h,lab=rgb_to_lab(rgb),rgb=rgb,
                label_set={label} if label else set(),undertone_status='user_supplied' if label else 'unknown',
                title_format=title_format,description='User-supplied hex swatch, not a measured foundation or skin color.')

def search_shades(catalog,query,*,metric='ciede2000',scope='core',top_k=5,
                  one_per_brand=True,undertone_filter='none',single_only=False,
                  same_title_format=False,max_lightness_delta=None,max_delta_e00=5.0,
                  target_brand=''):
    """Perceptual swatch candidates. Gates never silently relax. CIEDE2000 gate independent of metric."""
    if metric not in METRICS:raise ValueError(f'Metric must be one of {list(METRICS)}.')
    if scope not in ('core','all'):raise ValueError("Scope must be 'core' or 'all'.")
    if not isinstance(top_k,int) or not 1<=top_k<=100:raise ValueError('top_k must be an integer 1..100.')
    for val in (max_lightness_delta,max_delta_e00):
        if val is not None and (not np.isfinite(val) or val<0):raise ValueError('Thresholds must be nonnegative finite values or None.')
    if undertone_filter not in {'none','shared_explicit',*CANONICAL_LABELS}:raise ValueError('Invalid undertone filter.')
    eligible=catalog.copy()
    if scope=='core':eligible=eligible[eligible.product_scope.eq('core_named_foundation')]
    pool_before=len(eligible)
    if query['brand_key']:eligible=eligible[eligible.brand_key.ne(query['brand_key'])]
    if query['mode']=='catalog':eligible=eligible[eligible.research_shade_id.ne(query['id'])]
    if target_brand:eligible=eligible[eligible.brand_key.eq(brand_key(target_brand))]
    if same_title_format:
        if query['title_format'] in ('format_unconfirmed','multiple_format_terms'):
            raise ValueError('Query format is unconfirmed; choose a known title format or disable this filter.')
        eligible=eligible[eligible.title_format.eq(query['title_format'])]
    if max_lightness_delta is not None:
        eligible=eligible[(eligible.L_star-query['lab'][0]).abs()<=max_lightness_delta]
    # Single-only only when a label compatibility filter is active.
    selected_labels=set(query['label_set']) if undertone_filter=='shared_explicit' else ({undertone_filter} if undertone_filter!='none' else set())
    if undertone_filter=='shared_explicit' and not selected_labels:
        raise ValueError('Query has no explicit canonical label; shared-label filter cannot be evaluated.')
    if selected_labels:
        compat=[bool(label_set(l,s)&selected_labels) and (not single_only or s=='single_explicit') for l,s in zip(eligible.undertone_labels,eligible.undertone_status)]
        eligible=eligible.loc[np.asarray(compat,dtype=bool)]
    eligible=eligible.copy()
    diag=dict(metric=metric,scope=scope,initial_scope_rows=pool_before,
              eligible_before_distance_gate=len(eligible),source_brand_excluded=query['brand_key'] or None,
              requested_top_k=top_k,one_per_brand=one_per_brand,max_delta_e00=max_delta_e00,
              max_lightness_delta=max_lightness_delta,undertone_filter=undertone_filter,
              single_only=single_only,same_title_format=same_title_format,target_brand=target_brand or None)
    lab=eligible[LAB_COLS].to_numpy(float);rgb=eligible[RGB_COLS].to_numpy(float)
    eligible['rgb_distance']=np.linalg.norm(rgb-query['rgb'],axis=1)
    eligible['delta_e76']=np.linalg.norm(lab-query['lab'],axis=1)
    eligible['delta_e00']=ciede2000(query['lab'],lab)
    eligible['delta_L']=lab[:,0]-query['lab'][0]
    eligible['delta_a']=lab[:,1]-query['lab'][1]
    eligible['delta_b']=lab[:,2]-query['lab'][2]
    eligible['explicit_label_overlap']=[bool(label_set(l,s)&query['label_set']) for l,s in zip(eligible.undertone_labels,eligible.undertone_status)]
    # No shared explicit label is not a mismatch if either source has no canonical evidence.
    eligible['label_relationship']=[
        'not_comparable' if not query['label_set'] or not label_set(l,s) else
        'shared_explicit' if label_set(l,s)&query['label_set'] else 'different_explicit'
        for l,s in zip(eligible.undertone_labels,eligible.undertone_status)]
    diag['nearest_delta_e00_before_gate']=float(eligible.delta_e00.min()) if len(eligible) else None
    if max_delta_e00 is not None:eligible=eligible[eligible.delta_e00<=max_delta_e00]
    diag['rows_after_distance_gate']=len(eligible);diag['candidate_brands_after_gate']=int(eligible.brand_key.nunique())
    result=eligible.sort_values([METRICS[metric],'research_shade_id'],kind='stable')
    if one_per_brand: result=result.drop_duplicates('brand_key')
    result=result.head(top_k).copy()
    result.insert(0,'rank',np.arange(1,len(result)+1))
    diag['returned_rows']=len(result)
    diag['status']=('no_eligible_candidates' if diag['eligible_before_distance_gate']==0 else
                    'abstain_distance_gate' if diag['rows_after_distance_gate']==0 else
                    'fewer_than_requested' if len(result)<top_k else 'candidates_returned')
    return result,diag
