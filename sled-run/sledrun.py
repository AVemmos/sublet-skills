#!/usr/bin/env python3
'''Sled Run: write sledrun.html, a one-file canvas game whose snowdrifts carry
your package names. Standard library only, no network. Author: AVemmos'''
import argparse
import hashlib
import html
import json
import os
import re
import sys

MARK = '<!-- sledrun by AVemmos -->'
SPARE = ['snowdrift', 'pinecone', 'mitten', 'icicle', 'cocoa', 'lantern']
DQ, SQ = chr(34), chr(39)
NAME = re.compile('[A-Za-z0-9][A-Za-z0-9._-]*')
STR = re.compile('%s([^%s]*)%s|%s([^%s]*)%s' % (DQ, DQ, DQ, SQ, SQ, SQ))
MAXN, MAXLEN = 40, 16

PAGE = '''<!doctype html>
__MARK__
<html lang='en'><head><meta charset='utf-8'>
<meta name='viewport' content='width=device-width,initial-scale=1'>
<title>Sled Run: __HT__</title>
<style>body{margin:0;background:#1d3557;color:#eef6fc;font:14px sans-serif;text-align:center}
canvas{display:block;margin:12px auto 6px;max-width:94vw;max-height:80vh;border-radius:8px;touch-action:none}</style>
</head><body><canvas id='c' width='360' height='540'></canvas>
<div>Sled Run for __HT__ &middot; arrow keys or A/D, or tap a side &middot; no network</div>
<script>
const N=__NAMES__,T=__TITLE__,SEED=__SEED__;
const c=document.getElementById('c'),x=c.getContext('2d'),W=360,H=540,LW=W/3,SY=460;
let r,rows,dist,lane,over,hit,next,overAt=-1e9,best=0,last=0,started=false;
function rnd(){r=r+0x6D2B79F5|0;let t=Math.imul(r^r>>>15,1|r);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}
function m(){return Math.floor(dist/20)}
function rank(v){return v<50?'bunny slope':v<150?'blue run':v<300?'black diamond':'legend of the lodge'}
function reset(){r=SEED|0;rows=[];dist=0;lane=1;over=false;hit='';next=500}
function spawn(){const a=Math.floor(rnd()*3),ls=[a];
if(rnd()<Math.min(.2+next/20000,.6))ls.push((a+1+Math.floor(rnd()*2))%3);
rows.push({d:next,ls:ls.map(function(l){return{l:l,n:N[Math.floor(rnd()*N.length)]}})});next+=180}
function go(d){if(!started||over){if(performance.now()-overAt>600){started=true;reset()}return}
lane=Math.max(0,Math.min(2,lane+d))}
function draw(){x.fillStyle='#eef6fc';x.fillRect(0,0,W,H);x.fillStyle='#c9dcea';
for(let i=0;i<9;i++){const y=(i*60+dist)%H;x.fillRect(LW-1,y,2,14);x.fillRect(2*LW-1,y,2,14)}
x.textAlign='center';x.textBaseline='middle';x.lineWidth=2;
for(const o of rows){const y=SY-(o.d-dist);for(const q of o.ls){const cx=q.l*LW+LW/2;
x.fillStyle='#fff';x.strokeStyle='#7fa8c9';x.beginPath();x.ellipse(cx,y,LW/2-4,18,0,0,6.2832);x.fill();x.stroke();
x.fillStyle='#1d3557';x.font=Math.max(9,Math.min(14,Math.floor(180/q.n.length)))+'px monospace';x.fillText(q.n,cx,y+1,LW-14)}}
const sx=lane*LW+LW/2;x.fillStyle='#7b241c';x.fillRect(sx-17,SY-12,3,30);x.fillRect(sx+14,SY-12,3,30);
x.fillStyle='#c0392b';x.fillRect(sx-13,SY-16,26,30);
x.fillStyle='#1d3557';x.font='bold 14px sans-serif';x.textAlign='left';x.fillText(m()+' m',10,16);
x.textAlign='right';x.fillText('best '+best+' m',W-10,16);x.textAlign='center';
if(!started||over){x.fillStyle='rgba(255,255,255,.9)';x.fillRect(20,170,W-40,150);x.fillStyle='#1d3557';
x.font='bold 20px sans-serif';x.fillText(over?'Snowed in at '+m()+' m':T,W/2,205,W-60);x.font='14px sans-serif';
x.fillText(over?'A drift called '+hit+' was in the way.':'Dodge the drifts named after your packages.',W/2,240,W-60);
x.fillText(over?'You reached: '+rank(m())+'.':'Arrow keys or A/D, or tap a side.',W/2,265,W-60);
x.fillText(over?'Space or tap: same course again':'Space or tap to start',W/2,295,W-60)}}
function frame(t){const dt=Math.min((t-last)/1000,.05);last=t;
if(started&&!over){dist+=(140+Math.min(dist/25,220))*dt;
while(next<dist+SY+60)spawn();
rows=rows.filter(function(o){return SY-(o.d-dist)<H+40});
for(const o of rows)if(Math.abs(o.d-dist)<24)for(const q of o.ls)if(q.l===lane&&!over){over=true;hit=q.n;overAt=t;best=Math.max(best,m())}}
draw();requestAnimationFrame(frame)}
addEventListener('keydown',function(e){if(e.ctrlKey||e.metaKey||e.altKey)return;
const k=e.key.toLowerCase(),d=k==='arrowleft'||k==='a'?-1:k==='arrowright'||k==='d'?1:k===' '||k==='enter'?0:9;
if(d===9)return;e.preventDefault();if(!e.repeat)go(d)});
c.addEventListener('pointerdown',function(e){const b=c.getBoundingClientRect();go(e.clientX<b.left+b.width/2?-1:1);e.preventDefault()});
reset();requestAnimationFrame(frame);
</script></body></html>
'''


def norm(title):
    return ' '.join(title.split())[:60] or 'Sled Run'


def clean(raw):
    '''Package name from one requirement string or key, or None.'''
    s = raw.split('@')[0].strip(' ,' + DQ + SQ + chr(9))
    if not s or s[0] in '#-' or '://' in s or s.lower() == 'python':
        return None
    m = NAME.match(s)
    return m.group(0)[:MAXLEN] if m else None


def from_requirements(text):
    return [clean(line) for line in text.splitlines()]


def from_pyproject(text):
    out, sect, grab = [], '', False
    for line in text.splitlines():
        s = line.strip().split(' #')[0]
        if s.startswith('#'):
            continue
        if not grab and s.startswith('['):
            sect = s.strip('[] ')
            continue
        if sect == 'project' and not grab and s.replace(' ', '').startswith('dependencies='):
            grab, s = True, s.split('=', 1)[1]
        if grab:
            out += [clean(a or b) for a, b in STR.findall(s)]
            grab = ']' not in STR.sub('', s)
        elif sect == 'tool.poetry.dependencies' and '=' in s:
            out.append(clean(s.split('=')[0]))
    return out


def tidy(names):
    out, seen = [], set()
    for n in names:
        n = clean(n) if n else None
        if n and n.lower() not in seen:
            seen.add(n.lower())
            out.append(n)
    return out[:MAXN]


def read(path):
    with open(path, 'rb') as f:
        raw = f.read()
    bom = raw[:2] in (bytes([255, 254]), bytes([254, 255]))
    return raw.decode('utf-16' if bom else 'utf-8-sig', 'replace')


def collect(folder):
    found, used = [], []
    for fn in sorted(os.listdir(folder)):
        low, p = fn.lower(), os.path.join(folder, fn)
        if low == 'pyproject.toml':
            parse = from_pyproject
        elif low.startswith('requirements') and low.endswith('.txt'):
            parse = from_requirements
        else:
            continue
        if os.path.isfile(p):
            found += parse(read(p))
            used.append(fn)
    return found, used


def build(title, names):
    title = norm(title)
    seed = int(hashlib.sha256(title.encode('utf-8')).hexdigest()[:8], 16)
    js = json.dumps(title).replace('<', chr(92) + 'u003c')
    page = PAGE.replace('__MARK__', MARK).replace('__NAMES__', json.dumps(names))
    page = page.replace('__SEED__', str(seed)).replace('__HT__', html.escape(title))
    return page.replace('__TITLE__', js)


def selftest():
    toml = chr(10).join([
        '[project]', 'name = ~x~', 'dependencies = [',
        '  ~uvicorn[standard]>=0.2~,  # web', '  ~flask; python_version > !3.8!~,', ']',
        '[tool.poetry.dependencies]', 'python = ~>=3.10~', 'httpx = ~*~',
    ]).replace('~', DQ).replace('!', SQ)
    reqs = chr(10).join(['Flask>=2', '', '  --hash=sha256:ab', 'rich'])
    page = build('</script><b>Snow', ['numpy', 'flask'])
    checks = [
        clean('requests==2.31.0') == 'requests',
        clean('uvicorn[standard]>=0.20') == 'uvicorn',
        clean('-r base.txt') is None and clean('# note') is None,
        clean('git+https://example.com/x.git@main') is None,
        clean('mypkg @ https://example.com/m.whl') == 'mypkg',
        [n for n in from_requirements(reqs) if n] == ['Flask', 'rich'],
        [n for n in from_pyproject(toml) if n] == ['uvicorn', 'flask', 'httpx'],
        tidy(['Flask', 'flask', 'a b', 'x' * 30]) == ['Flask', 'a', 'x' * MAXLEN],
        len(tidy(['p%d' % i for i in range(99)])) == MAXN,
        build('Snow Day', ['a']) == build('Snow  Day ', ['a']) != build('Snow Night', ['a']),
        '</script><b>' not in page and page.count('</script>') == 1,
        MARK in page[:300] and '__' not in page and '://' not in page,
    ]
    for i, ok in enumerate(checks, 1):
        if not ok:
            print('FAIL check %d' % i)
    print('SELFTEST: %d/%d' % (sum(checks), len(checks)))
    return 0 if all(checks) else 1


def main():
    ap = argparse.ArgumentParser(description='Write sledrun.html, a one-file sled game.')
    ap.add_argument('title', nargs='?', help='project name; seeds the course')
    ap.add_argument('--dir', default='.', help='folder to read package names from')
    ap.add_argument('--names', help='comma-separated names to use instead of reading files')
    ap.add_argument('--out', default='sledrun.html')
    ap.add_argument('--force', action='store_true', help='overwrite a file this script did not write')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not os.path.isdir(a.dir):
        sys.exit('not a folder: %s' % a.dir)
    title = a.title or os.path.basename(os.path.abspath(a.dir)) or 'Sled Run'
    if a.names:
        names, src = tidy(a.names.split(',')), 'typed list'
    else:
        found, used = collect(a.dir)
        names, src = tidy(found), ', '.join(used)
    if not names:
        names, src = SPARE, 'built-in winter words (no package names found)'
    if os.path.exists(a.out) and not a.force:
        if MARK not in read(a.out)[:300]:
            sys.exit('%s exists and was not written by sledrun.py; use --force or --out' % a.out)
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(build(title, names))
    safe = norm(title).encode('ascii', 'replace').decode()
    print('SLED RUN: %s | drift names %d | names from: %s | course seeded by: %s'
          % (a.out, len(names), src, safe))
    print('names: ' + ', '.join(names))


if __name__ == '__main__':
    sys.exit(main())
