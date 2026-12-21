#!/usr/bin/env python3
"""Validate IDs and emit transactional SQL (no network, no credentials)."""
import argparse, hashlib, json
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads((ROOT/'data'/p).read_text())
def rows(v): return v.values() if isinstance(v,dict) else v
def ident(*s):return hashlib.sha256('|'.join(map(str,s)).encode()).hexdigest()[:24]
def quote(v):
    if v is None:return 'NULL'
    if isinstance(v,int):return str(v)
    if isinstance(v,(dict,list)):return quote(json.dumps(v,ensure_ascii=False,separators=(',',':')))+'::jsonb'
    return "'"+str(v).replace("'","''")+"'"
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path);args=parser.parse_args()
    tables=defaultdict(dict)
    def add(t,key,**fields):
        if key in tables[t]:
            if tables[t][key]!=fields:raise ValueError(f'Duplicate {t}: {key}')
            return
        tables[t][key]=fields
    subjects=['polity','economy','geography','environment','science','history']
    def node(id,parent,subject,title,payload):
        add('taxonomy_nodes',id,id=id,parent_id=parent,subject=subject,title=title,payload=payload)
    for sub in subjects:
        tax=read(f'taxonomy/{sub}.json'); node(sub,None,sub,tax.get('subject_name',sub),{})
        for topic in rows(tax['parent_topics']):
            tid=topic['topic_id'];node(tid,sub,sub,topic['title'],topic)
            for m in rows(topic['microtopics']):node(m['microtopic_id'],tid,sub,m['title'],m)
        bank=read(f'recall/{sub}.json')
        for m in rows(bank['modules']):
            mid=m['module_id'];tid=mid if mid in tables['taxonomy_nodes'] else m.get('parent_topic_id')
            assert tid in tables['taxonomy_nodes'],(mid,tid)
            add('recall_items',mid,id=mid,topic_id=tid,subject=sub,payload=m)
        src=read(f'sources/{sub}.json')
        for s in rows(src.get('sources',[])):
            sid=s['source_id'];key=sid
            if key in tables['academic_sources']:
                # Existing shared source IDs can have subject-specific metadata.
                # Preserve the original ID, and append distinct subject records to payload.
                old=tables['academic_sources'][key];p=old['payload']
                if 'by_subject' not in p:p={'source_id':sid,'by_subject':{old['subject']:p}}
                p['by_subject'][sub]=s;old['payload']=p
            else:add('academic_sources',key,id=key,subject=sub,payload=s)
        for r in rows(src.get('references',[])):
            if not isinstance(r,dict) or not r.get('reference_id'):continue
            rid=r['reference_id'];add('academic_sources',rid,id=rid,subject=sub,payload=r)
    for file in ['prelims','assam_history','upsc_mains']:
        for q in read('questions/'+file+'.json'):
            k=q['id'];year=q.get('year');year=int(year) if str(year).isdigit() else None
            tid=next((q.get(p+'MicroId') for p in ['polity','economy','geography','environment','science','history'] if q.get(p+'MicroId') in tables['taxonomy_nodes']),None)
            add('questions',k,id=k,subject=q.get('topic') or q.get('paper') or file,exam_type=q.get('examGroup') or q.get('exam') or file,year=year,topic_id=tid,verification_status=q.get('answerStatus') or q.get('audit_status'),payload=q)
    for paper in read('questions/apsc_mains.json'):
        for topic in paper['topics']:
            for q in topic['pyqs']:
                k='apsc-mains-'+ident(paper['key'],topic['id'],q['year'],q['qno'],q['text'])
                add('questions',k,id=k,subject=paper['key'],exam_type='apsc_mains',year=int(q['year']),topic_id=None,verification_status=None,payload={**q,'legacy_topic_id':topic['id']})
    for sub in ['polity','history','economy','geography']:
        for c in read(f'flashcards/{sub}.json')['cards']:
            cid=c['card_id'];mid=c['recall_module_id'];assert mid in tables['recall_items'],(cid,mid)
            tid=c.get('microtopic_id');assert tid in tables['taxonomy_nodes'],(cid,tid)
            add('flashcards',cid,id=cid,subject=sub,topic_id=tid,recall_id=mid,payload=c)
    for sub in ['polity','history','economy','geography']:
        for m in rows(read(f'flashcards/{sub}-question-mappings.json')['mappings']):
            q,mid=m['question_id'],m['module_id'];assert q in tables['questions'],q;assert mid in tables['recall_items'],mid
            add('question_recall_mappings',(q,mid),question_id=q,recall_id=mid,payload=m)
            for rank,cid in enumerate(m['recommended_concept_card_ids'],1):
                assert cid in tables['flashcards'],cid
                add('flashcard_question_links',(cid,q),flashcard_id=cid,question_id=q,rank=rank,payload=m)
        for rel in rows(read(f'flashcards/{sub}-relationships.json')['relationships']):
            mid=rel['module_id'];assert mid in tables['recall_items'],mid
            for typ,targets in rel.items():
                if not isinstance(targets,list):continue
                for target in targets:
                    if not isinstance(target,str):continue
                    card=target if target in tables['flashcards'] else None
                    module=target if target in tables['recall_items'] else None
                    # Non-ID textual relationship annotations remain in the source envelope.
                    if not (card or module):
                        if target.startswith(('FC-','POL-M','HIS-M','ECO-M','GEO-M')):raise ValueError((mid,typ,target))
                        continue
                    key=ident(mid,typ,target)
                    add('flashcard_relationships',key,id=key,source_card_id=None,source_recall_id=mid,target_card_id=card,target_recall_id=module,relation_type=typ,payload={'source':mid,'target':target})
    # Preserve untouched source documents, exam configurations and metadata as archival envelopes.
    for p in sorted((ROOT/'data').rglob('*.json')):
        if p.name=='index.json':continue
        name=str(p.relative_to(ROOT/'data'));add('academic_documents',name,id=name,payload=json.loads(p.read_text()))
    for t,vals in tables.items():print(t,len(vals))
    if args.output:
        order=['taxonomy_nodes','academic_sources','questions','recall_items','flashcards','question_recall_mappings','flashcard_question_links','flashcard_relationships','academic_documents']
        with args.output.open('w') as out:
            out.write("BEGIN;\nSET LOCAL standard_conforming_strings=on;\n")
            for t in order:
                for fields in tables[t].values():
                    names=list(fields);pk={'question_recall_mappings':['question_id','recall_id'],'flashcard_question_links':['flashcard_id','question_id']}.get(t,['id'])
                    out.write(f"INSERT INTO {t} ({','.join(names)}) VALUES ({','.join(quote(x) for x in fields.values())}) ON CONFLICT ({','.join(pk)}) DO UPDATE SET "+','.join(f'{n}=EXCLUDED.{n}' for n in names if n not in pk)+";\n")
            out.write('COMMIT;\n')
if __name__=='__main__':main()
