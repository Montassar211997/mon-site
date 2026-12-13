import unittest,io
import server as s
from server import *
class Tests(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(':memory:')
        self.c.executescript((root/'001.sql').read_text())
        self.c.executescript("insert into users(id,email) values('a','a@a'),('b',NULL),('c',NULL);")
    def call(self,a,u='a',**b):return run(self.c,u,a,b)
    def test_rules(self):
        for engine in rules:
            for x in [0,False,None,10000,-5]:
                with self.assertRaises(ValueError):engine.validate(list('abcd')[:engine.limits[0]],x)
            for x in [99,100,101]:
                d=engine.evaluate([[50,0],[x-50,10]],2,100)
                self.assertEqual(d['winners'],([] if x<100 else [int(engine.low)]))
            self.assertEqual(engine.evaluate([[100,100]],2,100)['winners'],[0,1])
            with self.assertRaises(ValueError):engine.evaluate([[-1,20]],2,100)
    def test_flow(self):
        self.call('seat',venue='Café',label='1')
        t=self.call('home')['tables'][0][0]
        b=dict(table=t,names=['A','B'],rule='5-v1',target=11)
        g=self.call('create',**b)['id']
        with self.assertRaises(ValueError):self.call('create',**b)
        self.call('join','b',id=g,alias='B')
        with self.assertRaises(ValueError):self.call('join','c',id=g,alias='C')
        with self.assertRaises(ValueError):self.call('add','b',id=g,version=0,points=[1,1])
        self.call('add',id=g,version=0,points=[1,2])
        with self.assertRaises(ValueError):self.call('add',id=g,version=0,points=[1,2])
        self.call('edit',id=g,version=1,index=0,points=[3,4])
        self.call('undo',id=g,version=2)
        self.call('add',id=g,version=3,points=[12,4])
        self.assertEqual(self.call('view','b',id=g)['winners'],[0])
        self.assertEqual(self.call('home','b')['history'][0]['target'],11)
        self.assertFalse(self.call('table',table=t)['id'])
        self.call('switch',table=t)
        with self.assertRaises(ValueError):self.call('table',table=t)
        with self.assertRaises(ValueError):self.call('admin')
    def test_qr(self):
        qr=createBarcodeDrawing('QR',value='http://localhost/#t/'+token())
        self.assertTrue(qr.asString('pdf').startswith(b'%PDF'))
        self.assertIn('<svg',str(qr.asString('svg')))
    def test_http(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            s.db=tmp+'/test.db';init()
            class Mock:
                def __init__(self,msg):self.w=io.BytesIO();self.r=io.BytesIO(msg)
                def makefile(self,*args):return self.r
                def sendall(self,b):self.w.write(b)
            cookie=''
            def post(a,**b):
                nonlocal cookie
                data=json.dumps(b).encode()
                sock=Mock(f'POST /{a} HTTP/1.0\r\nCookie: {cookie}\r\nContent-Type: application/json\r\nContent-Length: {len(data)}\r\n\r\n'.encode()+data)
                Handler(sock,('localhost',0),None)
                hdr,body=sock.w.getvalue().decode().split('\r\n\r\n')
                if 'Set-Cookie:' in hdr:cookie=hdr.split('Set-Cookie: ')[1].split(';')[0]
                return json.loads(body)
            auth=dict(email='test@example.org',password='samplepassword')
            uid=post('home')['uid']
            self.assertEqual(post('register',**auth)['uid'],uid)
            self.assertNotEqual(post('logout')['uid'],uid)
            self.assertEqual(post('login',**auth)['uid'],uid)
            for k,r in catalog.items():
                data=dict(rule=k,names=list('abcdef')[:r['limits'][0]])
                self.assertIn('error',post('create',**data))
                g=post('create',target=10,**data)['id']
                post('add',id=g,version=0,points=[1,11])
                self.assertEqual(post('view',id=g)['status'],'Terminée')

