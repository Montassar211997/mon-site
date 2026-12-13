import os,json,sqlite3,hashlib,secrets,threading,time,mimetypes
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import urlsplit
from rules import *
from dataclasses import asdict
from reportlab.graphics.barcode import createBarcodeDrawing

root=Path(__file__).parent
db=os.getenv('DATABASE',str(root/'rachma.sqlite'))
def init():
    with sqlite3.connect(db) as c:
        c.executescript((root/'001.sql').read_text()+'CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,uid TEXT);')

    c.close()

def token():return secrets.token_urlsafe(18)
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def password(s,salt):return hashlib.scrypt(s.encode(),salt=salt.encode(),n=16384,r=8,p=1).hex()
def push(sub,msg,g):
    try:
        from pywebpush import webpush
        webpush(json.loads(sub),json.dumps(dict(msg=msg,id=g)),vapid_private_key=os.environ['VAPID_PRIVATE'],vapid_claims={'sub':os.environ['VAPID_SUBJECT']},timeout=6)
    except Exception:print('Échec Web Push')

def run(c,u,a,b):
    q=c.execute
    def one(sql,*args):
        r=q(sql,args).fetchone()
        assert_valid(r,'Introuvable ou accès refusé')
        return r[0]
    email=one('select email from users where id=? and blocked=0',u)
    admin=bool(email and email==os.getenv('ADMIN_EMAIL') and one('select id from users where email=?',email)==os.getenv('ADMIN_UID'))
    g=b.get('id','')
    t=b.get('table') or None
    if a=='home':
        hist=[json.loads(x) for x, in q('select data from games join members on game=id where uid=? order by games.rowid desc',(u,))]
        return dict(uid=u,email=email,admin=admin,catalog=catalog,off=[x for x, in q('select rule from disabled')],history=hist,tables=q('select token,venue,label,enabled,(select count(*) from games where seat=token) from seats where owner=?',(u,)).fetchall(),notes=q('select msg,game,seen from notices where uid=? order by id desc limit 50',(u,)).fetchall(),key=os.getenv('VAPID_PUBLIC'))
    if a=='read':q('update notices set seen=1 where uid=?',(u,));return {}
    if a=='subscribe':
        url=urlsplit(b['sub']['endpoint'])
        assert_valid(url.scheme=='https' and url.hostname in ['fcm.googleapis.com','updates.push.services.mozilla.com','web.push.apple.com','wns2-pn1p.notify.windows.com'] and not url.username and not url.port and '\\' not in url.netloc)
        q('insert or replace into subscriptions values(?,?)',(u,json.dumps(b['sub'])))
        return {}
    if a=='admin':
        assert_valid(admin)
        return dict(users=q('select id,email,blocked from users where email is not null').fetchall(),venues=q('select venue,count(*) from seats group by venue').fetchall(),events=q('select ts,action,game from audit order by rowid desc limit 50').fetchall())
    if a in ('block','toggle'):
        assert_valid(admin and g!=u)
        if a=='block':q('update users set blocked=1-blocked where id=?',(g,))
        elif q('select 1 from disabled where rule=?',(g,)).fetchone():q('delete from disabled where rule=?',(g,))
        else:q('insert into disabled values(?)',(g,))
    elif a=='seat':
        assert_valid(email,'Créez un compte pour gérer vos tables.')
        q('insert into seats values(?,?,?,?,1)',(token(),u,name(b['venue']),name(b['label'])))
    elif a=='switch':
        q('update seats set enabled=1-enabled where token=? and owner=?',(t,u))
    elif a in ('table','create'):
        if t:
            venue,label=q('select venue,label from seats where token=? and enabled=1',(t,)).fetchone() or (None,None)
            assert_valid(venue,'Table indisponible')
            active=q("select id from games where seat=? and json_extract(data,'$.status')='En cours'",(t,)).fetchone()
            if a=='table':return dict(title=venue+' · '+label,id=active and active[0])
            assert_valid(not active,'Une partie est déjà en cours.')
        assert_valid(a=='create')
        k=b['rule']
        assert_valid(k in catalog and not q('select 1 from disabled where rule=?',(k,)).fetchone(),'Variante indisponible')
        e=rules[int(k.split('-')[0])]
        n=b['names'];target=b['target']
        e.validate(n,target)
        labels=[n[0]+' & '+n[1],n[2]+' & '+n[3]] if e.teams else n
        g=token()
        d=dict(id=g,rule=k,config=asdict(e),names=n,labels=labels,target=target,rows=[],version=0,date=time.strftime('%d/%m/%Y'),**e.evaluate([],len(labels),target))
        q('insert into games values(?,?,?,?)',(g,u,t,json.dumps(d)))
        q('insert into members values(?,?,?)',(g,u,'Responsable'))
    else:
        d=json.loads(one('select data from games where id=?',g))
        mine=u==one('select owner from games where id=?',g)
        member=q('select 1 from members where uid=? and game=?',(u,g)).fetchone()
        if a=='join' and not member:
            assert_valid(d['status']=='En cours','Partie fermée')
            assert_valid(one('select count(*) from members where game=?',g)<len(d['names']),'Partie complète')
            q('insert into members values(?,?,?)',(g,u,name(b['alias'])))
            return dict(id=g)
        if a=='join':return dict(id=g)
        if a=='view':
            if not member:return dict(join=True,game=d['config']['game'],status=d['status'])
            return dict(**d,mine=mine,connected=one('select count(*) from members where game=?',g))
        assert_valid(mine)
        assert_valid(d['version']==b['version'] and d['status']=='En cours','Partie modifiée ou fermée. Actualisez.')
        old=d['rows'].copy()
        if a=='cancel':d['status']='Annulée'
        else:
            if a=='add':d['rows'].append(b['points'])
            elif a=='edit':d['rows'][b['index']]=b['points']
            elif a=='undo':d['rows'].pop()
            else:raise ValueError()
            engine=type(rules[int(d['rule'].split('-')[0])])(**d['config'])
            d.update(engine.evaluate(d['rows'],len(d['labels']),d['target']))
        d['version']+=1
        q('update games set data=? where id=?',(json.dumps(d),g))
        b['before']=old
        msg=d['config']['game']+' · '+(d['status'] if d['status']!='En cours' else 'Manche '+str(len(d['rows']))+' · score actualisé')
        q('insert into notices(uid,msg,game) select uid,?,game from members where game=?',(msg,g))
        if os.getenv('VAPID_PRIVATE') and d['status']!='En cours':
            for sub, in q('select sub from subscriptions join members using(uid) where game=?',(g,)):
                threading.Thread(target=push,args=(sub,msg,g),daemon=True).start()
    q('insert into audit(uid,action,game,details) values(?,?,?,?)',(u,a,g,json.dumps(b)))
    return dict(id=g)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,data,mime='application/json',code=200,cookie=None):
        if isinstance(data,dict):data=json.dumps(data).encode()
        if isinstance(data,str):data=data.encode()
        self.send_response(code)
        if cookie:self.send_header('Set-Cookie','sid='+cookie+'; HttpOnly; Path=/; SameSite=Lax; Max-Age=2592000'+('; Secure' if os.getenv('HTTPS') else ''))
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers();self.wfile.write(data)
    def do_GET(self):
        p=self.path.split('?')[0][1:] or 'index.html'
        if p in ['index.html','adresse.js','lang.js','app.js','style.css','sw.js','icon.svg','manifest.webmanifest']:
            return self.send((root/p).read_bytes(),{'js':'text/javascript','webmanifest':'application/manifest+json'}.get(p.split('.')[-1],mimetypes.guess_type(p)[0] or 'text/plain'))
        if p in ('qr','pdf'):
            from urllib.parse import parse_qs
            s=parse_qs(urlsplit(self.path).query).get('s',[''])[0]
            if s.startswith(('https://','http://')) and len(s)<400:
                qr=createBarcodeDrawing('QR',value=s,width=300,height=300)
                return self.send(qr.asString('svg' if p=='qr' else 'pdf'),'image/svg+xml' if p=='qr' else 'application/pdf')
        self.send_error(404)
    def do_POST(self):
        c=sqlite3.connect(db,timeout=10)
        try:
            assert_valid(self.headers.get('Content-Type')=='application/json')
            l=int(self.headers['Content-Length']);assert_valid(0<l<20000)
            b=json.loads(self.rfile.read(l));a=self.path[1:]
            c.execute('begin immediate')
            sid=SimpleCookie(self.headers.get('Cookie','')).get('sid')
            h=digest(sid.value if sid else '')
            row=c.execute('select uid from sessions where token=?',(h,)).fetchone()
            cookie=None
            if not row or a in ('login','logout'):
                c.execute('delete from sessions where token=?',(h,))
                u=token();cookie=token()
                if a=='login':
                    user=c.execute('select id,password from users where email=? and blocked=0',(b['email'].lower(),)).fetchone()
                    assert_valid(user and secrets.compare_digest(password(b['password'],user[0]),user[1]),'Connexion impossible')
                    u=user[0]
                else:c.execute('insert into users(id) values(?)',(u,))
                c.execute('insert into sessions values(?,?)',(digest(cookie),u))
            else:u=row[0]
            if a=='register':
                assert_valid('@' in b['email'] and len(b['password'])>=10,'Adresse et 10 caractères minimum requis')
                assert_valid(c.execute('update users set email=?,password=? where id=? and email is null',(b['email'].lower(),password(b['password'],u),u)).rowcount)
                a='home'
            result=run(c,u,'home' if a in ('login','logout') else a,b)
            c.commit()
            self.send(result,cookie=cookie)
        except sqlite3.IntegrityError:self.send(dict(error='Adresse, table ou pseudo déjà utilisé.'),code=409)
        except Exception as ex:self.send(dict(error=str(ex) if type(ex)==ValueError and str(ex) else 'Demande incorrecte'),code=400)
        finally:c.close()

if __name__=='__main__':
    init()
    ThreadingHTTPServer((os.getenv('HOST','127.0.0.1'),int(os.getenv('PORT','8766'))),Handler).serve_forever()

