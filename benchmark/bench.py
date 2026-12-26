"""Offline paired render review. Python 3.10+."""
import argparse, csv, hashlib, json, random, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT/'cases.json').read_text(encoding='utf8'))
FIELDS = 'clip case repeat brief check1 check2 inspect_at status story first second framing first_bad_seconds bad_frames notes'.split()
SCORES = FIELDS[8:12]

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write_rows(p, rows):
    with p.open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)

def validate():
    require(len(CASES)==len({c['id'] for c in CASES})==8,'case IDs')
    for k in ('commercial','cinematic'):
        name='muse-2-'+k
        s=(ROOT.parent/'skills'/name/'SKILL.md').read_text(encoding='utf8')
        require(s.startswith('---\nname: '+name+'\ndescription: ') and '\n---\n' in s,'metadata')
        require(all(t in s.lower() for t in ('frame','grip','turn','occlusion')),name)
        group=[c for c in CASES if c['skill']==k]
        require(len(group)==4,'skill coverage')
        for c in group:
            require(len(set(c['checks']))==2 and all(c.values()),c['id'])

def init(d, n=3, ids=None, seed=42, live=False):
    validate()
    cases=[c for c in CASES if not ids or c['id'] in ids]
    require(n>0 and (not ids or len(cases)==len(ids)),'invalid repeat count or case list')
    rng=random.Random(seed)
    jobs=[(c,i,a) for c in cases for i in range(1,n+1) for a in ('brief','directed')]
    rng.shuffle(jobs)
    d.mkdir(parents=True,exist_ok=False)
    for sub in ('media','private'):
        (d/sub).mkdir()
    rows=[]
    key={}
    for j,(c,i,a) in enumerate(jobs,1):
        tag=f'V{j:03}'
        prompt='10 seconds, 9:16 vertical, photorealistic live action. '+c['brief']
        if a=='directed':
            prompt=('USE muse-2-'+c['skill']+' TO EXPAND THIS BRIEF. REPLACE THIS FILE WITH ITS OUTPUT.\n'+prompt) if live else prompt+' '+c['direction']
        (d/'private'/f'{tag}.txt').write_text(prompt,encoding='utf8')
        key[tag]=[c['id'],i,a]
        rows.append(dict(clip=tag,case=c['id'],repeat=i,brief=c['brief'],check1=c['checks'][0],
                         check2=c['checks'][1],inspect_at=c['inspect'],status='pending'))
    write_rows(d/'review.csv',rows)
    (d/'private/key.json').write_text(json.dumps(key,indent=2))
    (d/'settings.json').write_text(json.dumps(dict(model='',date='',settings='',references='none',
        seed_policy='',reviewer='',order_seed=seed,mode='live skill' if live else 'fixed examples'),indent=2))
    print(len(rows),'planned renders')

def frames(d, tag, start, end):
    require(tag in json.loads((d/'private/key.json').read_text()) and 0<=start<end,'unknown clip or interval')
    out=d/'frames'/tag/f'{start}-{end}'
    out.mkdir(parents=True,exist_ok=False)
    subprocess.run(['ffmpeg','-v','error','-i',str(d/'media'/f'{tag}.mp4'),'-ss',str(start),
        '-t',str(end-start),'-fps_mode','passthrough',str(out/'%06d.png')],check=True)
    require(any(out.glob('*.png')),'no frames extracted')

def report(d):
    key=json.loads((d/'private/key.json').read_text())
    cfg=json.loads((d/'settings.json').read_text(encoding='utf-8-sig'))
    with (d/'review.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    require(len(rows)==len(key) and {r['clip'] for r in rows}==set(key),'missing or duplicate rows')
    pairs={}
    audit={}
    seen=set()
    failures=0
    for r in rows:
        tag=r['clip']
        cid,i,a=key[tag]
        require((cid,str(i))==(r['case'],r['repeat']),tag+' mismatched ID')
        pair=pairs.setdefault((cid,i),{})
        st=r['status']
        require(st in ('pending','failed','rated'),tag+' status')
        audit[tag]=dict(prompt=digest(d/'private'/f'{tag}.txt'),status=st)
        if st=='pending':
            require(not any(r[k] for k in SCORES),tag+' pending scores')
            continue
        prompt=(d/'private'/f'{tag}.txt').read_text(encoding='utf8').strip()
        require(prompt and not prompt.startswith('USE muse-2-'),tag+' missing final prompt')
        require(all(str(cfg.get(k,'')).strip() for k in ('model','date','settings','seed_policy','reviewer','mode','references')),'complete settings.json')
        if st=='failed':
            require(r['notes'].strip() and not any(r[k] for k in SCORES),tag+' give failure reason only')
            failures+=1
            pair[a]=0
            continue
        media=d/'media'/f'{tag}.mp4'
        require(media.is_file() and media.stat().st_size>0,tag+' missing video')
        h=digest(media)
        require(h not in seen,tag+' duplicate video')
        seen.add(h)
        audit[tag]['media']=h
        require(all(r[k] in ('0','1') for k in SCORES),tag+' use 0/1')
        pair[a]=min(int(r[k]) for k in SCORES)
        if not pair[a]:
            require(r['notes'].strip() and 0<=float(r['first_bad_seconds'])<10 and int(r['bad_frames'])>0,tag+' document defect')
    lines=['# Paired render audit','',f'{len(rows)} planned | {sum(r["status"]=="rated" for r in rows)} rated | {failures} failed | {sum(r["status"]=="pending" for r in rows)} pending','',
           'Pass counts on completed pairs only. Failed generation counts as a loss against a pass.','','| Case | Complete / planned pairs | Brief passes | Directed passes | Directed wins / ties / losses |','|---|---|---|---|---|']
    for cid in sorted({k[0] for k in pairs})+['All']:
        pool=[v for (k,i),v in pairs.items() if cid in (k,'All')]
        done=[v for v in pool if len(v)==2]
        dif=[v['directed']-v['brief'] for v in done]
        score=' | '.join(str(sum(v[a] for v in done)) for a in ('brief','directed'))+' | '+' / '.join(str(dif.count(j)) for j in (1,0,-1)) if done else '— | — | —'
        lines.append(f'| {cid} | {len(done)} / {len(pool)} | {score} |')
    lines+=['','Provisional, incomplete coverage.' if any(len(p)<2 for p in pairs.values()) else 'Complete for this plan. Descriptive results only.']
    (d/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    (d/'private/audit.json').write_text(json.dumps(dict(settings=cfg,files=audit),indent=2))
    print('\n'.join(lines))
    return lines

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['check','init','report','frames'])
    p.add_argument('folder',nargs='?',type=Path,default=Path('run'))
    p.add_argument('--cases',nargs='+')
    p.add_argument('--repeat',type=int,default=3)
    p.add_argument('--live',action='store_true')
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--window',nargs=3,metavar=('CLIP','START','END'))
    a=p.parse_args()
    if a.action=='check':
        validate()
        print('8 cases and 2 skill documents checked. No render evaluation.')
    elif a.action=='init':
        init(a.folder,a.repeat,a.cases,a.seed,a.live)
    elif a.action=='report':
        report(a.folder)
    else:
        if not a.window or not shutil.which('ffmpeg'):
            p.error('Install FFmpeg and supply --window CLIP START END')
        frames(a.folder,a.window[0],float(a.window[1]),float(a.window[2]))
