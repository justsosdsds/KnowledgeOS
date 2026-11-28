"""Read-only, partial migration from desktop IR2 ir.db to Mobile JSON.
Usage: python migrate_ir.py /path/to/ir.db mobile-backup.json
No Anki collection, card history, rich HTML/media, graph edges, or anchors migrated.
"""
import argparse, json, sqlite3, datetime, re
from pathlib import Path
from html.parser import HTMLParser

class Plain(HTMLParser):
    def __init__(self): super().__init__(); self.out=[]; self.hide=0
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style'): self.hide+=1
        if tag in ('p','div','br','li','h1','h2','h3','tr'): self.out.append('\n')
    def handle_endtag(self, tag):
        if tag in ('script','style'): self.hide=max(0,self.hide-1)
        if tag in ('p','div','li','tr'): self.out.append('\n')
    def handle_data(self, data):
        if not self.hide: self.out.append(data)

def plain(s):
    p=Plain(); p.feed(s or ''); return re.sub(r'\n{3,}','\n\n',''.join(p.out)).strip()
def migrate(path):
    path=Path(path).resolve()
    if not path.is_file(): raise ValueError('ir.db 文件不存在')
    with sqlite3.connect(path.as_uri()+'?mode=ro', uri=True) as db:
        db.row_factory=sqlite3.Row
        tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if 'ir_topics' not in tables: raise ValueError('此数据库不是 IR2 ir.db（缺少 ir_topics）')
        def rows(name): return [dict(r) for r in db.execute('SELECT * FROM '+name)] if name in tables else []
        concepts=rows('ir_concepts'); cids={c['id'] for c in concepts}; topics=rows('ir_topics'); tids={t['id'] for t in topics}; links=rows('ir_concept_topics'); slinks=rows('ir_concept_sources'); readiness={r['topic_id']:r for r in rows('ir_extract_readiness')}; today=datetime.date.today().isoformat()
        def finite(x,default):
            try:
                v=float(x); return v if __import__('math').isfinite(v) else default
            except (TypeError,ValueError): return default
        def date(v):
            try: return datetime.date.fromisoformat(v).isoformat()
            except (TypeError,ValueError): return today
        out={'version':1,'topics':[],'concepts':[{'id':'c'+str(c['id']),'title':c.get('title') or '未命名','parent':'c'+str(c['parent_id']) if c.get('parent_id') in cids else None} for c in concepts],'cards':[],'budget':20}
        for t in topics:
            r=readiness.get(t['id'],{}); state=r.get('readiness_status') or 'raw'; state=state if state in ('raw','worth','paraphrased','recall_queue','ready_to_card','rework','carded','archived') else 'raw'; status=t.get('status'); status=status if status in ('done','archived') else 'active'; status='archived' if t.get('is_suspended') else status
            text=plain(t.get('html_content')) if t.get('source_format')=='html' else (t.get('raw_content') or plain(t.get('html_content'))); text=text or t.get('raw_content') or ''
            related={l['concept_id'] for l in links if l.get('topic_id')==t['id']}|{l['concept_id'] for l in slinks if l.get('source_id')==t.get('source_id')}
            out['topics'].append({'id':'t'+str(t['id']),'title':t.get('title') or '未命名','text':text,'parent':'t'+str(t['parent_id']) if t.get('parent_id') in tids else None,'priority':max(0,min(100,finite(t.get('priority_percent'),50))),'interval':max(1,finite(t.get('interval_days'),1)),'factor':max(.1,finite(t.get('a_factor'),2)),'due':date(t.get('due_date')),'status':status,'seen':int(t.get('seen_count') or 0),'extracts':int(t.get('extract_count') or 0),'postpones':int(t.get('postpone_count') or 0),'position':0,'concepts':['c'+str(c) for c in sorted(related & cids)],'readiness':state,'paraphrase':r.get('paraphrase') or '','question':r.get('question') or '','recallDue':date(r.get('recall_due_date')) if r.get('recall_due_date') else None})
        return out

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('database');ap.add_argument('output');args=ap.parse_args();p=Path(args.output)
    if p.exists(): ap.error('输出文件已存在，为避免覆盖，请换一个文件名')
    result=migrate(args.database);p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(f"已转换 {len(result['topics'])} 个阅读主题、{len(result['concepts'])} 个知识节点。未迁移 Anki 卡片及复习记录。")
