import os,sys,ipaddress,socket
from pathlib import Path
from PIL import Image,ImageDraw
from reportlab.graphics.barcode.qr import QrCodeWidget
from server import Handler,ThreadingHTTPServer,init
from subprocess import run

def address():
    for info in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET):
        ip=ipaddress.ip_address(info[4][0])
        if ip.is_private and not ip.is_loopback and not ip.is_link_local:
            return str(ip)
    raise SystemExit('Connectez le PC au Wi-Fi puis relancez le programme.')

def generate(ip):
    url='http://'+ip+':8766/'
    q=QrCodeWidget(url)
    q.qr.make()
    rows=q.qr.modules
    size=(len(rows)+8)*24
    img=Image.new('RGB',(size,size),'white')
    draw=ImageDraw.Draw(img)
    for y,row in enumerate(rows,4):
        for x,bit in enumerate(row,4):
            if bit:draw.rectangle((x*24,y*24,x*24+23,y*24+23),fill='#103c33')
    img.save('QR-RACHMA.png')
    Path('adresse.js').write_text("const wifiURL='"+url+"'")
    run([sys.executable,'offline.py'],check=True)
    return url

if __name__=='__main__':
    os.chdir(Path(__file__).parent)
    ip=address()
    http=ThreadingHTTPServer((ip,8766),Handler)
    init()
    url=generate(ip)
    print('RACHMA :',url,' - Gardez cette fenetre ouverte.')
    import webbrowser
    webbrowser.open(url)
    http.serve_forever()

