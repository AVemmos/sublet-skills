#!/usr/bin/env python3
'''End Credits Roll: write credits.html, film-style scrolling end credits.
Standard library only, no network. Reads one JSON file. Author: AVemmos'''
import argparse, hashlib, html, json, os, re, sys

MARK = '<!-- end-credits-roll -->'
SILLY = [('Best Supporting Timeout', 'the wifi'),
         ('Stunt Double for the Live Demo', 'a screenshot'),
         ('Catering', 'one heroic vending machine'),
         ('Emotional Support', 'the rubber duck'),
         ('Continuity', 'git stash'),
         ('Lighting', 'a laptop at 4% battery'),
         ('Original Score', 'the hum of the projector'),
         ('Dialogue Coach', 'the 404 page')]
EXAMPLE = {
    'project': 'Snow Day Planner',
    'tagline': 'A weekend, planned before the cocoa cools',
    'own': [{'role': 'Group voting step', 'name': 'my_label'},
            {'role': 'Glue code and demo', 'name': 'my_label'}],
    'bought': [{'name': 'Current Weather Data', 'seller': 'dbakhru', 'role': 'Conditions'},
               {'name': 'Roamie', 'seller': 'sharanya36', 'role': 'Day plan'}],
    'silly': [{'role': 'Key Grip', 'name': 'the one working HDMI adapter'}],
    'thanks': ['Everyone who clapped'],
    'closing': 'Fin. Thank you for watching.'}

PAGE = '''<!doctype html>
<!-- end-credits-roll -->
<html lang=en><head><meta charset=utf-8><title>__TITLE__ - credits</title>
<meta name=viewport content='width=device-width,initial-scale=1'>
<style>
html,body{margin:0;height:100%;background:#05070d;color:#eef2f7;overflow:hidden;font-family:Georgia,'Times New Roman',serif}
#snow{position:fixed;top:0;left:0}
#roll{position:absolute;top:0;left:0;width:100%;text-align:center;font-size:clamp(16px,2.4vw,30px)}
h1{font-size:2.6em;letter-spacing:.08em;margin:0 0 .2em}
h2{font-size:.7em;font-weight:normal;letter-spacing:.3em;text-transform:uppercase;color:#8fa3bf;margin:3em 0 1em}
.sub{font-style:italic;color:#b9c6d8;margin:0}
.row{display:flex;gap:1.2em;margin:.6em 8%}
.role{flex:1;text-align:right;color:#9fb0c8}
.name{flex:1;text-align:left;font-weight:bold}
.name small{display:block;font-weight:normal;font-size:.7em;color:#9fb0c8}
.c,.dim{margin:.5em 10%}
.dim{margin-top:4em;font-size:.6em;color:#6f819b}
#fin{margin-top:45vh;font-size:1.8em;letter-spacing:.1em}
#hint{position:fixed;bottom:10px;left:0;width:100%;text-align:center;font:12px sans-serif;color:#5d6d85}
.still,.still body{overflow:auto;height:auto}
.still #roll{position:static;padding:10vh 0}
.still #fin{margin-top:4em}
</style></head><body>
<canvas id=snow></canvas>
<div id=roll>
__BODY__
</div>
<div id=hint>Space: pause | R: restart</div>
<script>
(function(){
var SEC=__SECONDS__,N=__SNOW__,roll=document.getElementById('roll'),fin=document.getElementById('fin'),
hint=document.getElementById('hint'),c=document.getElementById('snow'),g=c.getContext('2d'),
fl=[],paused=false,done=false,y=0,last=null,i;
if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){
document.documentElement.className='still';hint.textContent='';return}
function size(){c.width=innerWidth;c.height=innerHeight}
function endY(){return innerHeight/2-(fin.offsetTop+fin.offsetHeight/2)}
function toggle(){paused=!paused;hint.textContent=paused?'Paused. Space to resume':''}
function frame(t){
var dt=last===null?0:Math.min((t-last)/1000,.1),f;last=t;
if(done)y=endY();
else if(!paused){y-=(innerHeight-endY())/SEC*dt;if(y<=endY()){y=endY();done=true}}
roll.style.transform='translateY('+y+'px)';
g.clearRect(0,0,c.width,c.height);g.fillStyle='rgba(255,255,255,.75)';
for(i=0;i<fl.length;i++){f=fl[i];f.y+=f.v*dt;if(f.y>1){f.y=0;f.x=Math.random()}
g.beginPath();g.arc(f.x*c.width,f.y*c.height,f.r,0,6.3);g.fill()}
requestAnimationFrame(frame)}
for(i=0;i<N;i++)fl.push({x:Math.random(),y:Math.random(),r:1+Math.random()*2,v:.02+Math.random()*.05});
document.addEventListener('keydown',function(ev){
if(ev.code==='Space'||ev.key===' '){ev.preventDefault();toggle()}
else if(ev.key==='r'||ev.key==='R'){y=innerHeight;done=false;paused=false;hint.textContent=''}});
document.addEventListener('click',toggle);
window.addEventListener('resize',size);
size();y=innerHeight;
setTimeout(function(){if(!paused)hint.textContent=''},5000);
requestAnimationFrame(frame);
})();
</script></body></html>
'''


def s(v):
    return v.strip() if isinstance(v, str) else ''


def get(it, k):
    return s(it.get(k)) if isinstance(it, dict) else ''


def lst(v):
    return v if isinstance(v, list) else []


def e(t):
    return html.escape(t, quote=True)


def mentions(text, people):
    t = text.lower()
    return any(re.search(r'(?<!\w)' + re.escape(p) + r'(?!\w)', t) for p in people)


def validate(d):
    if not isinstance(d, dict):
        return None, ['top level must be a JSON object']
    errs = []
    c = {'project': s(d.get('project')), 'tagline': s(d.get('tagline')),
         'closing': s(d.get('closing')) or 'The End',
         'own': [], 'bought': [], 'silly': [],
         'thanks': [s(t) for t in lst(d.get('thanks')) if s(t)]}
    if not c['project']:
        errs.append('project name is missing')
    for i, it in enumerate(lst(d.get('own')), 1):
        role, name = get(it, 'role'), get(it, 'name')
        if role and name:
            c['own'].append((role, name))
        else:
            errs.append('own #%d needs a role and a name' % i)
    for i, it in enumerate(lst(d.get('bought')), 1):
        name, seller = get(it, 'name'), get(it, 'seller')
        if not name:
            errs.append('bought #%d has no listing name' % i)
        elif not seller:
            errs.append('bought item %s has no seller: copy the label from the listing, nothing is guessed' % name)
        else:
            c['bought'].append((get(it, 'role') or 'Component', name, seller))
    people = {n.lower() for _, n in c['own']}
    for _, n, sl in c['bought']:
        people |= {n.lower(), sl.lower()}
    for i, it in enumerate(lst(d.get('silly')), 1):
        role, name = get(it, 'role'), get(it, 'name')
        if not (role and name):
            errs.append('silly #%d needs a role and a name' % i)
        elif mentions(role + ' ' + name, people):
            errs.append('silly #%d names a builder, seller or listing: silly credits are for things (the wifi, the coffee)' % i)
        else:
            c['silly'].append((role, name))
    return c, errs


def pick_silly(project, n):
    h = int(hashlib.sha256(project.lower().encode('utf-8')).hexdigest(), 16)
    pool, out = list(SILLY), []
    while pool and len(out) < n:
        out.append(pool.pop(h % len(pool)))
        h //= 7
    return out


def row(left, right, small=''):
    sm = '<small>%s</small>' % e(small) if small else ''
    return '<div class=row><span class=role>%s</span><span class=name>%s%s</span></div>' % (e(left), e(right), sm)


def build(c, seconds=45, snow=80, silly_n=3):
    b = ['<h1>%s</h1>' % e(c['project'])]
    if c['tagline']:
        b.append('<p class=sub>%s</p>' % e(c['tagline']))
    if c['own']:
        b.append('<h2>Built by</h2>')
        b += [row(r, n) for r, n in c['own']]
    if c['bought']:
        b.append('<h2>With components by</h2>')
        b += [row(r, n, 'by ' + sl) for r, n, sl in c['bought']]
    silly = c['silly'] + [p for p in pick_silly(c['project'], silly_n) if p not in c['silly']]
    if silly:
        b.append('<h2>Also starring</h2>')
        b += [row(r, n) for r, n in silly]
    if c['thanks']:
        b.append('<h2>Special thanks</h2>')
        b += ['<p class=c>%s</p>' % e(t) for t in c['thanks']]
    b.append('<p class=dim>No sellers were invented in the making of these credits.</p>')
    b.append('<div id=fin>%s</div>' % e(c['closing']))
    return (PAGE.replace('__SECONDS__', str(seconds)).replace('__SNOW__', str(snow))
            .replace('__TITLE__', e(c['project'])).replace('__BODY__', '\n'.join(b)))


def selftest():
    good, errs = validate(EXAMPLE)
    page = build(good, 30, 80, 3)
    evil = build(validate({'project': '<script>x</script>'})[0], 30, 0, 0)
    e1 = validate({'project': 'P', 'bought': [{'name': 'Roamie'}]})[1]
    e2 = validate({'project': 'P', 'bought': [{'name': 'Roamie', 'seller': 'sharanya36'}],
                   'silly': [{'role': 'Villain', 'name': 'Sharanya36'}]})[1]
    checks = [
        ('example validates', not errs),
        ('own work, then bought, then silly',
         0 < page.find('Built by') < page.find('With components by') < page.find('Also starring')),
        ('seller labels shown', 'by dbakhru' in page and 'by sharanya36' in page),
        ('text is escaped', '<script>x' not in evil and '&lt;script&gt;x' in evil),
        ('missing seller refused', len(e1) == 1 and 'no seller' in e1[0]),
        ('silly credit naming a seller refused', len(e2) == 1),
        ('missing project refused', len(validate({'own': []})[1]) == 1),
        ('same name, same silly picks',
         pick_silly('Snow Day', 3) == pick_silly('snow day', 3) and len(pick_silly('Snow Day', 3)) == 3),
        ('--silly 0 adds none', 'Also starring' not in evil),
        ('marker present, no placeholders left', MARK in page[:300] and '__' not in page),
    ]
    ok = 0
    for name, passed in checks:
        ok += bool(passed)
        print(('ok   ' if passed else 'FAIL ') + name)
    print('selftest: %d/%d' % (ok, len(checks)))
    return 0 if ok == len(checks) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description='Write film-style scrolling end credits to one HTML file.')
    ap.add_argument('data', nargs='?', help='credits JSON file')
    ap.add_argument('-o', '--out', default='credits.html')
    ap.add_argument('--seconds', type=int, default=45, help='roll length, 10 to 600')
    ap.add_argument('--silly', type=int, default=3, help='built-in silly credits to add (0 for none)')
    ap.add_argument('--no-snow', action='store_true')
    ap.add_argument('--force', action='store_true', help='overwrite a file this script did not make')
    ap.add_argument('--example', action='store_true', help='print an example credits JSON')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.example:
        print(json.dumps(EXAMPLE, indent=1))
        return 0
    if not a.data:
        ap.error('give a credits JSON file, or use --example or --selftest')
    try:
        with open(a.data, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError) as x:
        print('Cannot read %s: %s' % (a.data, x))
        return 2
    c, errs = validate(d)
    if errs:
        print('Not written. Fix these first:')
        for m in errs:
            print(' - ' + m)
        return 2
    if os.path.exists(a.out) and not a.force:
        with open(a.out, encoding='utf-8', errors='replace') as f:
            if MARK not in f.read(300):
                print('%s exists and was not made by this script. Use --force or another -o name.' % a.out)
                return 2
    secs = max(10, min(a.seconds, 600))
    page = build(c, secs, 0 if a.no_snow else 80, max(0, a.silly))
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(page)
    seen = {}
    for _, _, sl in c['bought']:
        seen.setdefault(sl.lower(), sl)
    print('Wrote %s (%d s roll). Open it in your demo browser: Space or click pauses, R restarts.' % (a.out, secs))
    print('Sellers credited (%d): %s' % (len(seen), ', '.join(seen.values()) or 'none listed'))
    if not c['own']:
        print('Note: no own work listed, so the roll starts without a Built by section.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
