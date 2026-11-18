#!/usr/bin/env python3
"""Run PolyMorph batch transforms for a CSV (id,text) dataset."""
import argparse, csv, json, os, sys, time
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from polymorph.core import FORMATS, ollama_generate, ollama_verify, deterministic_checks, extractive_summary, word_count

p=argparse.ArgumentParser()
p.add_argument('--input',required=True,help='CSV file with id and text columns')
p.add_argument('--output',default='results')
p.add_argument('--model',default='llama3.2:3b')
p.add_argument('--limit',type=int,default=200)
p.add_argument('--verify',action='store_true',help='Also run factual verifier for each generated format (slow)')
args=p.parse_args()
out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(args.input).head(args.limit)
if not {'id','text'}.issubset(df.columns): raise SystemExit('Input must have columns id,text')
records=[]; baselines=[]
for index,row in df.iterrows():
    doc_id=str(row['id']); source=str(row['text'])
    print(f'[{index+1}/{len(df)}] {doc_id}',flush=True)
    baseline=extractive_summary(source,150)
    baselines.append({'id':doc_id,'source':source,'baseline':baseline,'baseline_words':word_count(baseline)})
    for fmt in FORMATS:
        try:
            output=ollama_generate(source,fmt,args.model)
            checks=deterministic_checks(output,fmt)
            factual=ollama_verify(source,output,args.model) if args.verify else None
            records.append({'id':doc_id,'format':fmt,'source':source,'output':output,'word_count':word_count(output),'checks':checks,'checks_json':json.dumps(checks,ensure_ascii=False),'factual':factual,'factual_json':json.dumps(factual,ensure_ascii=False) if factual else ''})
            (out/'outputs'/doc_id).mkdir(parents=True,exist_ok=True)
            (out/'outputs'/doc_id/(fmt.lower().replace(' ','_')+'.txt')).write_text(output,encoding='utf-8')
        except Exception as exc:
            print(f'  ERROR {fmt}: {exc}',flush=True)
            records.append({'id':doc_id,'format':fmt,'source':source,'output':'','word_count':0,'checks':[],'checks_json':'[]','factual':None,'factual_json':'','error':str(exc)})
results=pd.DataFrame(records)
results.to_csv(out/'outputs.csv',index=False)
pd.DataFrame(baselines).to_csv(out/'baseline_summaries.csv',index=False)
# Aggregate metrics from deterministic checks.
checks=[c for r in records for c in r.get('checks',[]) if c]
metrics={'documents_processed':len(df),'generated_outputs':len(records),'format_count':len(FORMATS),'constraint_checks_total':len(checks),'constraint_checks_passed':sum(bool(c.get('passed')) for c in checks),'constraint_check_pass_rate':(100*sum(bool(c.get('passed')) for c in checks)/len(checks) if checks else 0),'output_all_checks_pass_rate':(100*sum(bool(r.get('checks')) and all(c.get('passed') for c in r['checks']) for r in records)/len(records) if records else 0),'human_sample_document_ids':list(df['id'].astype(str).head(50))}
(out/'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
# 50-source rating template, one row per format and per document.
sample=df.head(50)
rating=[]
for _,row in sample.iterrows():
    for fmt in FORMATS:
        rating.append({'id':str(row['id']),'format':fmt,'source':str(row['text']),'output':'','rating_clarity':'','rating_factual_accuracy':'','rating_relevance':'','rating_usefulness':'','reviewer_notes':''})
pd.DataFrame(rating).to_csv(out/'human_rating_template_50.csv',index=False)
print(json.dumps(metrics,indent=2))
