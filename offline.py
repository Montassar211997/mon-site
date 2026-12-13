from rules import *
from pathlib import Path
import json,base64
def read(path):return Path(path).read_text(encoding='utf8')
js=read('app.js')
js=js[:js.index('async function api')]+"""
let memory=[]
try{memory=JSON.parse(localStorage.rachmaDemo||'[]')}catch{}
async function api(a,b={}){
 if(a=='home')return {history:memory,catalog:CATALOG,off:[],notes:[]}
 let d=memory.find(x=>x.id==b.id)
 if(a=='view')return structuredClone(d)
 if(a=='create'){
 let n=b.names,r=H.catalog[b.rule],labels=r.teams?[n.slice(0,2).join(' & '),n.slice(2).join(' & ')]:n
 if(!b.target||new Set(n).size!=n.length)throw Error('Configuration incorrecte')
 d={id:crypto.randomUUID().replaceAll('-','').slice(0,24),config:r,labels,target:b.target,status:'En cours',mine:true,connected:1,version:0,rows:[],date:new Date().toLocaleDateString('fr')}
 memory.unshift(d)
 }else{
 if(!d||d.version!==b.version||d.status!='En cours')throw Error('Actualisez la partie')
 if(['add','edit'].includes(a)&&!b.points.every(x=>Number.isInteger(x)&&x>=0&&x<=9999))throw Error('Entrez tous les scores entre 0 et 9 999')
 if(a=='add')d.rows.push(b.points)
 if(a=='edit')d.rows[b.index]=b.points
 if(a=='undo')d.rows.pop()
 if(a=='cancel')d.status='Annulée'
 d.version++
 }
 d.totals=d.labels.map((_,i)=>d.rows.reduce((s,r)=>s+r[i],0))
 d.winners=[]
 if(Math.max(...d.totals)>=d.target){
 let best=(d.config.low?Math.min:Math.max)(...d.totals)
 d.winners=d.totals.flatMap((x,i)=>x===best?[i]:[])
 d.status='Terminée'
 }
 try{localStorage.rachmaDemo=JSON.stringify(memory)}catch{}
 return {id:d.id}
}
""".replace('CATALOG',json.dumps(catalog))+js[js.index('function show'):]
js=js[:js.index('<a href="#cafe">')]+'<span class="tag">Essai sur cet appareil</span>\x60'+js[js.index("\n if(p=='g')"):]
js=js.replace("if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js')",'').replace('Rejoindre\x27,"invite()"','Historique\x27,"go(\x27history\x27)"').replace("active?btn('Inviter","false?btn('Inviter").replace("if(d.status=='En cours')timer","if(false)timer")
icon='data:image/svg+xml;base64,'+base64.b64encode(read('icon.svg').encode()).decode()
html=read('index.html').replace('<link rel="stylesheet" href="/style.css"><link rel="manifest" href="/manifest.webmanifest">','<style>'+read('style.css')+'</style>').replace('<script src="/app.js"></script>','<script>'+js+'</script>').replace('/icon.svg',icon)
for file in ['adresse.js','lang.js']:
 html=html.replace('<script src="/'+file+'"></script>','<script>'+read(file)+'</script>')
html=html.replace('QR_IMAGE_PLACEHOLDER','data:image/png;base64,'+base64.b64encode(Path('QR-RACHMA.png').read_bytes()).decode())
Path('RACHMA.html').write_text(html,encoding='utf8')

