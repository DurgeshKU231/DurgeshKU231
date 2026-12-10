import os, json, urllib.request
from datetime import datetime, timezone
from pathlib import Path

query = '''query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }'''
request = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query':query,'variables':{'login':os.environ['GITHUB_REPOSITORY_OWNER']}}).encode(), headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'DOS-telemetry'})
with urllib.request.urlopen(request, timeout=30) as response:
    result=json.load(response)
if result.get('errors'):
    raise RuntimeError(result['errors'])
calendar=result['data']['user']['contributionsCollection']['contributionCalendar']
weeks=calendar['weeks']; days=[d for w in weeks for d in w['contributionDays']]
counts=[d['contributionCount'] for d in days]; peak=max(counts,default=0)
totals=[sum(d['contributionCount'] for d in w['contributionDays']) for w in weeks]
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 420" role="img" aria-label="GitHub contribution telemetry">','<rect width="900" height="420" rx="12" fill="#0b0b0b"/>']
def label(x,y,value,size=13,color='#a3a3a3'):
    parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="monospace">{value}</text>')
def line(y):
    parts.append(f'<path d="M32 {y} H868" stroke="#333"/>')
label(32,32,'05 / ACTIVITY TELEMETRY'); label(730,32,'SIGNAL.LOG'); line(48)
for x,name,value in [(32,'CONTRIBUTIONS',calendar['totalContributions']),(320,'ACTIVE DAYS',sum(c>0 for c in counts)),(610,'PEAK DAY',peak)]:
    label(x,78,name); label(x,121,value,38,'#f5f5f5')
line(140)
for y in [165,195,225,255]: line(y)
step=836/max(1,len(weeks)); maximum=max(totals,default=0) or 1
for i,total in enumerate(totals):
    h=max(2,90*total/maximum); x=32+i*step
    parts.append(f'<rect x="{x:.2f}" y="{255-h:.2f}" width="{step*.65:.2f}" height="{h:.2f}" fill="'+('#dedede' if total else '#333333')+'"/>')
label(32,277,'WEEKLY CONTRIBUTIONS / LAST YEAR',11)
for i,w in enumerate(weeks):
    for d in w['contributionDays']:
        row=(datetime.fromisoformat(d['date']).weekday()+1)%7
        c=d['contributionCount']; shade=36 if not c else round(85+150*c/max(1,peak))
        parts.append(f'<rect x="{32+i*step:.2f}" y="{290+row*12}" width="{min(step-2,10):.2f}" height="10" rx="1" fill="rgb({shade},{shade},{shade})"/>')
line(382); label(32,404,'SOURCE / GITHUB API',11); label(530,404,'SYNC / '+datetime.now(timezone.utc).strftime('%Y-%m-%d UTC'),11)
parts.append('</svg>'); Path('assets').mkdir(exist_ok=True); Path('assets/telemetry.svg').write_text('\n'.join(parts),encoding='utf-8')
