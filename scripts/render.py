"""Original hand-drawn profile renderer. Python standard library only.
Glyph outlines derived from Patrick Hand (SIL OFL), bundled locally.
"""
import argparse, datetime as dt, html, json, math, os, random, textwrap
import urllib.request
import urllib.parse
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
FONT = json.loads((ROOT / 'scripts/glyphs.json').read_text())
INK = '#f4edda'

def text(s, x, y, size=25, color=INK):
    parts=[]
    for ch in str(s):
        g=FONT['glyphs'].get(ch, FONT['glyphs']['?'])
        if g['path']:
            parts.append(f'<path d="{g["path"]}" transform="translate({x:.2f} {y}) scale({size/FONT["units"]:.5f} {-size/FONT["units"]:.5f})"/>')
        x+=g['width']*size/FONT['units']
    return f'<g fill="{color}" aria-label="{html.escape(str(s),quote=True)}">'+''.join(parts)+'</g>'

def line(points,color=INK,width=2):
    return '<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in points)+f'" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'

def box(x,y,w,h,fill='none',color=INK,seed=4):
    r=random.Random(seed)
    p=[(x,y),(x+w*.5,y+r.uniform(-2,2)),(x+w,y+1),(x+w+r.uniform(-2,2),y+h),(x+w*.45,y+h+r.uniform(-2,2)),(x,y+h),(x,y)]
    return f'<path d="M{x} {y}h{w}v{h}h{-w}z" fill="{fill}"/>'+line(p,color,2)+line([(a+2,b-2) for a,b in p],color,.65)

def star(x,y,size=10,color='#ffd16a'):
    pts=[(x+math.sin(i*math.pi/5)*(size if i%2==0 else size*.43),y-math.cos(i*math.pi/5)*(size if i%2==0 else size*.43)) for i in range(11)]
    return line(pts,color,2)

def card(title,body,h=300,w=900,bg='#254435',ink=INK):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{html.escape(title)}</title><rect width="{w}" height="{h}" rx="22" fill="{bg}"/>'+box(14,14,w-28,h-28,color=ink)+f'<path d="M36 67Q170 58 400 65" stroke="#dab75c" stroke-width="21" opacity=".3"/>'+text(title,36,63,34,ink)+star(w-45,44)+star(w-65,62,6,'#9fdde3')+body+'</svg>'

def save(name,svg):
    ASSETS.mkdir(exist_ok=True)
    # CSS stays INSIDE the SVG image, never in the README. No scripts or CDN.
    css = """<style>
    @keyframes shimmer{0%,100%{opacity:.55}50%{opacity:1}}
    @keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}
    @keyframes draw{0%{stroke-dashoffset:1;opacity:.3}35%,100%{stroke-dashoffset:0;opacity:1}}
    @keyframes arrive{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}
    .spark{animation:shimmer 4s ease-in-out infinite}
    .inkline{stroke-dasharray:1;stroke-dashoffset:0;animation:draw 9s ease-in-out infinite}
    .lettering{animation:arrive .9s ease-out both}
    .button-arrow{animation:float 3s ease-in-out infinite}
    @media(prefers-reduced-motion:reduce){*{animation:none!important}}
    </style>"""
    svg=svg.replace('</title>','</title>'+css,1)
    svg=re.sub(r'<g fill=', '<g class="lettering" fill=',svg)
    # Only decorative star outlines pulse, never change the underlying metrics.
    svg=svg.replace('stroke="#ffd16a" stroke-width="2"','class="spark" stroke="#ffd16a" stroke-width="2"')
    if name=='graph.svg':
        svg=svg.replace('stroke="#ffdc88" stroke-width="3"','class="inkline" pathLength="1" stroke="#ffdc88" stroke-width="3"')
    if name in ('github.svg','linkedin.svg','email.svg'):
        svg=svg.replace('class="lettering" fill="#283730" aria-label="-&gt;"','class="button-arrow" fill="#283730" aria-label="-&gt;"')
    (ASSETS/name).write_text(svg)

def static():
    projects=[('tark','TARK AI','AGENTIC AI WORKSPACE & PERSONAL OS',
      ['Chat, deep research, coding and document understanding.', 'Hybrid retrieval / RAG / CRAG / persistent memory.', 'Multi-model routing and connected tools through MCP.'],
      'React / Python / FastAPI / PostgreSQL / LangGraph / Docker','#254435'),
      ('syncora','SYNCORA','AI-POWERED TEAM COLLABORATION',
      ['Channels, direct messages and Kanban task boards.', 'WebRTC audio/video meetings and real-time signaling.', 'AI summaries, decisions, blockers and actionable tasks.'],
      'React / TypeScript / Node.js / MySQL / Socket.io / WebRTC','#233e50'),
      ('churn','CHURN REAPER','CUSTOMER RETENTION & CHURN INTELLIGENCE',
      ['Predict customer churn from behavioral and transaction data.', 'Explain individual risk with XGBoost and TreeSHAP.', 'Evaluate retention offers, customer value and projected ROI.'],
      'Python / React / FastAPI / XGBoost / Scikit-Learn / TreeSHAP','#4b3c2b')]
    for slug,title,sub,rows,stack,bg in projects:
        body=text(sub,38,104,19,'#ffd16a')
        for i,row in enumerate(rows):
            body+=star(46,143+i*37,5)+text(row,63,151+i*37,25)
        body+=line([(38,250),(861,252)],'#8ca99b',1)+text(stack,38,281,21)+text('OPEN PROJECT  ->',660,320,23,'#ffd16a')
        save(f'project-{slug}.svg',card(title,body,345,bg=bg))
    groups=[('languages','Languages',['C','C++','Python','JavaScript','TypeScript']),
      ('web','Frontend / backend / real-time',['React','FastAPI','Node.js','Express','Socket.io','WebRTC']),
      ('ai','AI / retrieval / machine learning',['LangChain','LangGraph','OpenAI SDK','pgvector','XGBoost','TreeSHAP','Scikit-Learn']),
      ('tools','Data / tools / delivery',['PostgreSQL','MySQL','MongoDB','Docker','Git','Vercel','Postman'])]
    for slug,title,items in groups:
        body=''; x=36;y=91
        for i,s in enumerate(items):
            w=28+len(s)*13
            if x+w>860: x=36;y+=64
            body+=box(x,y,w,43,['#ffe19b','#b8dce7','#f0c7d6'][i%3],'#29382e',i)+text(s,x+13,y+30,25,'#29382e')
            x+=w+18
        save(f'skills-{slug}.svg',card(title,body,y+68,bg='#f6f0df',ink='#29382e'))
    for name,label,sub,bg in [('linkedin','LinkedIn',"Let's connect",'#b8e3ed'),('github','GitHub','gpranit16','#ffdc88'),('email','Email','Say hello','#f2bbd0')]:
        body=box(10,10,230,75,bg,'#283730')+text(label,28,45,30,'#283730')+text(sub,28,72,19,'#53645b')+text('->',198,53,29,'#283730')
        save(f'{name}.svg',f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 250 95" role="img"><title>{label}</title>{body}</svg>')
    rows=[('01','Best Innovation','Agentic AI Sprint Workshop + Hackathon / GenAI Club, BMSIT&M'),('02','3rd Place / INR 10,000','National-Level Sustainathon'),('03','100 Days Badge','LeetCode / problem-solving journey')]
    body=''
    for i,(n,title,sub) in enumerate(rows):
        y=108+i*90
        body+=box(36,y-23,44,44,'#ffd16a','#29382e',i)+text(n,44,y+8,27,'#29382e')+text(title,105,y+4,28)+text(sub,105,y+35,21,'#c6d7cb')
    save('achievements.svg',card('Learning milestones',body,375))

def fetch(username,token):
    query='query($login:String!){user(login:$login){\n      login repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}\n      contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions totalPullRequestReviewContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}\n    }}'
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':username}}).encode(),headers={'Authorization':'Bearer '+token,'User-Agent':'Pranit-Profile-Cards','Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=45) as response: payload=json.load(response)
    if payload.get('errors'): raise RuntimeError('GitHub GraphQL: '+ '; '.join(e['message'] for e in payload['errors']))
    user=payload['data']['user']
    if not user: raise RuntimeError('GitHub user not found')
    user['pull_request_totals'] = fetch_pr_totals(username, token)
    user['fetched_at']=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    return user

def fetch_pr_totals(username, token):
    totals = {}
    for label, qualifiers in (('raised', ''), ('merged', ' is:merged')):
        q = f'is:pr is:public author:{username}{qualifiers}'
        url = 'https://api.github.com/search/issues?q=' + urllib.parse.quote(q)
        req = urllib.request.Request(url, headers={
            'Authorization': 'Bearer ' + token,
            'Accept': 'application/vnd.github+json',
            'User-Agent': 'Pranit-Profile-Cards',
        })
        with urllib.request.urlopen(req, timeout=45) as response:
            result = json.load(response)
        if result.get('incomplete_results'):
            raise RuntimeError('Incomplete GitHub PR search results')
        totals[label] = result['total_count']
    return totals

def streaks(days,today=None):
    today=today or dt.datetime.now(dt.timezone.utc).date()
    valid=[d for d in days if dt.date.fromisoformat(d['date'])<=today]
    valid.sort(key=lambda d:d['date'])
    longest=run=0;prev=None
    for d in valid:
        date=dt.date.fromisoformat(d['date'])
        run=(run+1 if prev and date-prev==dt.timedelta(days=1) else 1) if d['contributionCount'] else 0
        longest=max(longest,run);prev=date
    bydate={d['date']:d['contributionCount'] for d in valid}
    end=today if bydate.get(today.isoformat(),0)>0 else today-dt.timedelta(days=1)
    current=0
    while bydate.get(end.isoformat(),0)>0:
        current+=1;end-=dt.timedelta(days=1)
    return current,longest

def dynamic(data):
    names={'stats':'GitHub stats','streak':'Contribution streak','activity':'Contribution sketchbook','graph':'Daily contributions','milestones':'GitHub milestones'}
    if data is None:
        for name,title in names.items():
            save(name+'.svg',card(title,text('Ready for the first GitHub sync.',38,125,30)+text('Run: Actions > Refresh profile cards > Run workflow',38,170,25),215))
        return
    c=data['contributionsCollection'];cal=c['contributionCalendar'];weeks=cal['weeks']
    days=sorted([d for w in weeks for d in w['contributionDays']],key=lambda d:d['date'])
    current,longest=streaks(days)
    stamp=text('Fetched '+data['fetched_at']+' / trailing year unless labelled',36,286,18,'#c6d7cb')
    pairs=[('Contributions',cal['totalContributions']),('Commits',c['totalCommitContributions']),('Public PRs / all time',data.get('pull_request_totals',{}).get('raised','N/A')),('Issues',c['totalIssueContributions']),('Reviews',c['totalPullRequestReviewContributions']),('Public repositories',data['repositories']['totalCount'])]
    body=''
    for i,(label,value) in enumerate(pairs):
        x=38+(i%3)*285;y=120+(i//3)*92
        body+=text(value,x,y,35,'#ffd16a')+text(label,x,y+30,22)
    save('stats.svg',card('Pranit / GitHub stats',body+stamp,310))
    body=''
    for x,n,label in [(45,cal['totalContributions'],'Contributions / year'),(345,current,'Current streak / days'),(635,longest,'Longest / visible year')]:
        body+=text(n,x,150,54,'#ffd16a')+text(label,x,193,25)
    body+=text('UTC dates. Today may stay open until your next contribution.',36,239,22)+stamp
    save('streak.svg',card('One day at a time',body,310))
    cell=13;step=15;body='';colors=['#354f40','#5b8070','#80af94','#bad8b2','#ffdc88']
    for i,w in enumerate(weeks):
        for d in w['contributionDays']:
            n=d['contributionCount'];level=0 if n==0 else 1 if n<3 else 2 if n<6 else 3 if n<10 else 4
            x=40+i*step;y=105+d['weekday']*step
            body+=f'<g><title>{d["date"]}: {n} contributions</title>'+box(x,y,cell,cell,colors[level],'#91aa99',i+d['weekday'])+'</g>'
    body+=text(f'{days[0]["date"]} to {days[-1]["date"]} / {cal["totalContributions"]} contributions',36,246,23)+stamp
    save('activity.svg',card('Pranit / contribution sketchbook',body,310))
    recent=days[-60:];peak=max([d['contributionCount'] for d in recent]+[1]);pts=[(45+i*810/max(1,len(recent)-1),235-d['contributionCount']/peak*135) for i,d in enumerate(recent)]
    body=line([(45,95),(45,235),(855,235)],'#bed5c4',1)+line(pts,'#ffdc88',3)
    body+=text(str(peak),18,105,18)+text(recent[0]['date'],45,263,20)+text(recent[-1]['date'],745,263,20)+text('Last 60 days',360,263,23)+stamp
    save('graph.svg',card('The little commits add up',body,310))
    body=''
    for i,(label,n) in enumerate([('Commits / year',c['totalCommitContributions']),('Merged public PRs',data.get('pull_request_totals',{}).get('merged','N/A')),('Reviews / year',c['totalPullRequestReviewContributions']),('Public repos',data['repositories']['totalCount']),('Best streak / year',longest)]):
        x=38+i*172
        body+=line([(x,100),(x+140,99),(x+138,176),(x+70,207),(x+2,177),(x,100)],'#e9e4cc',2)+star(x+70,123,11)+text(n,x+54,174,35,'#ffd16a')+text(label,x,241,21)
    save('milestones.svg',card('GitHub / little milestones',body+stamp,310))

def refresh_readme_cache():
    # GitHub's README image proxy can show cached cards after a successful run.
    # Change only the five live-stat image URLs; never replace the SVG artwork.
    readme = ROOT / 'README.md'
    source = readme.read_text(encoding='utf-8')
    version = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d%H')
    for name in ('activity', 'stats', 'streak', 'graph', 'milestones'):
        pattern = r'(src="\\./assets/' + name + r'\\.svg)(?:\\?v=[0-9]+)?(")'
        source = re.sub(pattern, lambda match: match.group(1) + '?v=' + version + match.group(2), source)
    if source != readme.read_text(encoding='utf-8'):
        readme.write_text(source, encoding='utf-8')

def main():
    p=argparse.ArgumentParser();p.add_argument('--refresh',action='store_true');p.add_argument('--placeholder',action='store_true');p.add_argument('--data',type=Path);a=p.parse_args()
    data=None
    if a.refresh:
        token=os.environ.get('GH_TOKEN')
        if not token: raise RuntimeError('GH_TOKEN missing; run the GitHub Actions workflow.')
        # Fetch completely before modifying any files. Failure preserves last good SVGs.
        data=fetch(os.environ.get('PROFILE_USERNAME','gpranit16'),token)
    elif a.data: data=json.loads(a.data.read_text())
    elif not a.placeholder: p.error('Use --refresh, --data FILE or --placeholder')
    # Preserve the existing hand-drawn static SVG designs during scheduled refreshes.
    # Regenerate static art only when explicitly creating placeholder assets.
    if a.placeholder:
        static()
    dynamic(data)
    if a.refresh:
        refresh_readme_cache()
if __name__=='__main__': main()
