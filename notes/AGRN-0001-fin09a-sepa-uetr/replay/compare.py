import csv, json, collections
base='.'
def load(p):
    with open(p) as f: return list(csv.DictReader(f))
summary={}
details={}
for s in ['corpus66','fixtures8']:
    gt=load(f'ground_truth/{s}_ground_truth.csv')
    gtmap={(r['fixture'],int(r['tx_index'])):r for r in gt}
    for v in ['0.10.0','0.11.0','0.12.0']:
        pr=load(f'raw/parsed_{s}_v{v}.csv')
        dh=load(f'raw/dochash_{s}_v{v}.csv')
        stats={'tx_rows_gt':len(gt),'tx_rows_parsed':len(pr),'occ':0,'distinct_gt':set(),'preserved':0,'missing':0,'altered':0,'assoc_ok':0,'assoc_fail':0,'no_uetr_rows':0,'e2e_preserved':0,'e2e_occ':0,'parse_errors':0,'distinct_parsed_docs':len(set(r['doc_serde_sha256'] for r in dh)),'docs':len(dh)}
        mism=[]
        for r in gt:
            k=(r['fixture'],int(r['tx_index']))
            p=next((x for x in pr if x['fixture']==r['fixture'] and int(x['tx_index'])==int(r['tx_index'])),None)
            if p is None: stats['parse_errors']+=1; continue
            if p.get('parse_error'): stats['parse_errors']+=1
            if r['expected_e2e']:
                stats['e2e_occ']+=1
                if p['parsed_e2e']==r['expected_e2e']: stats['e2e_preserved']+=1
            if not r['expected_uetr']:
                stats['no_uetr_rows']+=1
                if p['parsed_uetr']: stats['altered']+=1; mism.append((k,'unexpected UETR on no-UETR row',r['expected_uetr'],p['parsed_uetr']))
                continue
            stats['occ']+=1; stats['distinct_gt'].add(r['expected_uetr'])
            if p['parsed_uetr']==r['expected_uetr']: stats['preserved']+=1; stats['assoc_ok']+=1
            elif p['parsed_uetr']=='': stats['missing']+=1; stats['assoc_fail']+=1; mism.append((k,'missing','',''))
            else: stats['altered']+=1; stats['assoc_fail']+=1; mism.append((k,'altered',r['expected_uetr'],p['parsed_uetr']))
        stats['distinct_gt']=len(stats['distinct_gt'])
        summary[(s,v)]=stats; details[(s,v)]=mism[:10]
        print(s,v,stats)
    # collisions special: dochash distinct
for (s,v),st in summary.items(): pass
with open('comparison_summary.json','w') as f: json.dump({f"{k[0]}|{k[1]}":v for k,v in summary.items()},f,indent=1)
# specific checks
def dochash(s,v):
    d={r['fixture']:r['doc_serde_sha256'] for r in load(f'raw/dochash_{s}_v{v}.csv')}; return d
for v in ['0.10.0','0.11.0','0.12.0']:
    h=dochash('fixtures8',v); print('fixtures8',v,'minpair identical:',h['min_pair_alpha.xml']==h['min_pair_beta.xml'],'distinct docs:',len(set(h.values())))
    h66=dochash('corpus66',v); perms=[k for k in h66 if k.startswith('perm')]; print(' corpus66',v,'perm fixtures:',len(perms),'distinct perm results:',len(set(h66[k] for k in perms)),'distinct all:',len(set(h66.values())))
    # negative control: none*.xml and empty.xml in corpus66 - rows with no refs
