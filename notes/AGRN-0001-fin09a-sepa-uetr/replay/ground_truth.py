import xml.etree.ElementTree as ET, os, json, csv, sys, hashlib
NS={'x':'urn:iso:std:iso:20022:tech:xsd:pain.002.001.10'}
def extract(d, outcsv, label):
    rows=[]; totals={'docs':0,'occ':0,'distinct':set()}
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.xml'): continue
        p=os.path.join(d,fn); totals['docs']+=1
        t=ET.parse(p); r=t.getroot()
        txs=r.findall('.//x:TxInfAndSts',NS)
        for i,tx in enumerate(txs):
            u=tx.findtext('x:OrgnlUETR',None,NS); e=tx.findtext('x:OrgnlEndToEndId',None,NS); ins=tx.findtext('x:OrgnlInstrId',None,NS); sts=tx.findtext('x:TxSts',None,NS)
            if u: totals['occ']+=1; totals['distinct'].add(u)
            rows.append({'set':label,'fixture':fn,'tx_index':i,'expected_uetr':u or '','expected_e2e':e or '','expected_instr':ins or '','status':sts or ''})
    with open(outcsv,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()) if rows else []); w.writeheader(); w.writerows(rows)
    return totals, rows
base=os.path.dirname(os.path.abspath(__file__))
for name, d in [('corpus66',os.path.join(base,'..','corpus66')),('fixtures8',os.path.join(base,'..','fixtures'))]:
    tot,rows=extract(d, os.path.join(base,'ground_truth',f'{name}_ground_truth.csv'), name)
    print(name, tot['docs'], tot['occ'], len(tot['distinct']), 'txrows', len(rows))
