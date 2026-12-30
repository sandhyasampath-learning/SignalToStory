"""Recalculate historical pilot metrics from the limited CSV extracts. Offline only."""
import csv
from decimal import Decimal as D
from pathlib import Path
from statistics import median

base = Path(__file__).resolve().parents[1] / 'evaluation'

def rows(name, count):
    with (base / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        data = list(csv.DictReader(f))
    if len(data) != count or len({r['feedback_id'] for r in data}) != count:
        raise ValueError('Check record count and unique IDs in ' + name)
    return data

def require(value, expected, label):
    if value != expected:
        raise ValueError(f'{label} was {value}, expected {expected}')
    print(f'{label}  {value}')

reports = rows('classification', 30)
require(len({r['source_ref'] for r in reports}), 28, 'Distinct sources')
for key in ('initial', 'revised'):
    score = sum(r[key+'_category'] == r['expected_category'] for r in reports)
    require(score, 26 if key == 'initial' else 30, key.capitalize()+' categories matched out of 30')
tests = rows('retrieval', 11)
require(sum(r['expected_status']==r['observed_status'] for r in tests),11,'Retrieval status matches out of 11')
ranks = []
for r in tests:
    if r['target_section']:
        hits = r['sections_in_rank_order'].split(' / ')
        rank = hits.index(r['target_section'])+1
        if len(hits)!=5 or len(set(hits))!=5 or rank!=int(r['section_rank']):
            raise ValueError(r['feedback_id']+' retrieval mismatch')
        ranks.append(rank)
require(len(ranks),8,'Targets retrieved in five results')
require(ranks.count(1),5,'First-ranked targets out of 8')
cases = rows('scenarios',10)
require(sum(r['initial']=='PASS' for r in cases),7,'Initial passes out of 10')
require(sum(r['retest']=='PASS' and r['expected_outcome']==r['observed_outcome']
            and D(0)<D(r['elapsed_seconds'])<D(300) for r in cases),10,'Retest passes under five minutes')
require(sum(r['unauthorized_change']!='no' for r in cases),0,'Unauthorized changes')
require(median(D(r['elapsed_seconds']) for r in cases),D('25.823'),'Median seconds with scripted decisions')
trials = rows('benchmark',3)
for r in trials:
    if D(r['n8n_s'])+D(r['pm_review_s'])!=D(r['assisted_total_s']):
        raise ValueError(r['feedback_id']+' time mismatch')
    if r['manual_action']!=r['assisted_action'] or r['approval_recorded']!='No' or r['jira_writes']!='0':
        raise ValueError(r['feedback_id']+' action mismatch')
    for m in ('manual','assisted'):
        if not set(r['required_rule_ids'].split())<=set(r[m+'_rule_ids'].split()):
            raise ValueError(r['feedback_id']+' rule mismatch')

def total(data, key):
    return sum(D(r[key]) for r in data)

def reduction(data):
    return round(100*(1-total(data,'assisted_total_s')/total(data,'manual_s')),2)

require(total(trials,'manual_s'),D('4288.110'),'Total manual seconds')
require(total(trials,'assisted_total_s'),D('66.383'),'Total assisted seconds')
require(total(trials,'n8n_s')/len(trials),D('17.42'),'Mean n8n seconds per draft')
require(reduction(trials),D('98.45'),'Recorded reduction in percent')
require(reduction([r for r in trials if r['feedback_id']!='FB-020']),D('94.22'),'Reduction excluding FB-020 in percent')
print('PASS. Recorded metrics verified. No live tests ran.')
