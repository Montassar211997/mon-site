const $=id=>document.getElementById(id),esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;")
const btn=(title,action,cls='')=>`<button type="button" class="${cls}" onclick="${action}">${title}</button>`
let H,D,T='',timer,step,rule,target,amount,notifyTimer,routeNo=0
function error(e){let t=$('toast');(modal.open?modal:document.body).append(t);t.hidden=false;t.textContent=e.message;clearTimeout(notifyTimer);notifyTimer=setTimeout(()=>t.hidden=true,3800)}
window.onunhandledrejection=e=>error(e.reason)
async function api(a,b={}){
 let r=await fetch('/'+a,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).catch(()=>{throw Error('Connexion perdue. Vérifiez les scores avant de réessayer.')})
 let d=await r.json();if(d.error)throw Error(d.error);return d
}
function raw(value){return '<bdi>'+esc(value)+'</bdi>'}
function show(html){app.innerHTML='<div class="narrow">'+html+'</div>'}
function dialog(html){document.body.append($('toast'));modal.innerHTML=html;modal.showModal()}
function go(p){modal.close();if(location.hash=='#'+p)route();else location.hash=p}
const games=['Belote','Rami','Domino','Chkobba']
function art(i){
 const hero=i<0
 function card(x,y,r,v,c){
 let red=c=='♥'||c=='♦',color=red?'#cd4639':'#173e35'
 return `<g transform="translate(${x} ${y}) rotate(${r})"><rect x="-49" y="-70" width="104" height="150" rx="10" fill="#153b3226"/><rect x="-52" y="-75" width="104" height="150" rx="10" fill="#fff9e9" stroke="#d4c6a9"/><rect x="-44" y="-67" width="88" height="134" rx="5" fill="none" stroke="#dfd7bf"/><g fill="${color}" font-family="Georgia" text-anchor="middle"><text x="-32" y="-43" font-size="23" font-weight="bold">${v}</text><text x="-32" y="-23" font-size="20">${c}</text><text y="25" font-size="70">${c}</text><text transform="rotate(180)" x="-32" y="-43" font-size="23">${v}</text></g></g>`
 }
 function tile(x,y,r,dark){
 return `<g transform="translate(${x} ${y}) rotate(${r})"><rect x="-37" y="-69" width="78" height="150" rx="12" fill="#11282066"/><rect x="-39" y="-75" width="78" height="150" rx="12" fill="${dark?'#153c36':'#fff9e7'}"/><path d="M-32 0H32" stroke="#afac91" stroke-width="2"/>${[[-18,-56],[18,-56],[0,-36],[-18,-16],[18,-16],[-18,17],[0,36],[18,55]].map(([a,b])=>`<circle cx="${a}" cy="${b}" r="6" fill="${dark?'#fff2cd':'#163f33'}"/>`).join('')}</g>`
 }
 return `<svg aria-hidden="true" viewBox="0 0 420 270" style="background:${['#f8dfcf','#d9e8dc','#f4e6c3','#dbe6f3'][i]||'transparent'}"><g fill="none" stroke="${hero?'#ffda9740':'#ffffff88'}">${[106,124,142,160,178].map(r=>`<circle cx="210" cy="140" r="${r}"/>`).join('')}</g>${[[54,83],[347,53],[369,189],[101,216]].map(([x,y])=>`<path transform="translate(${x} ${y})" fill="${hero?'#ffcc6c':'#c49548'}" d="M0 -15Q1 -1 12 0Q1 1 0 15Q-1 1 -12 0Q-1 -1 0 -15"/>`).join('')}<g transform="translate(210 135) scale(${hero?1.18:1.16})">${i==2?tile(-39,0,-17,true)+tile(40,5,17,false):i==1?card(-62,5,-20,'7','♣')+card(0,-8,0,'8','♣')+card(62,5,20,'9','♣'):i==3?card(-34,0,-13,'7','♦')+card(34,3,14,'A','♣'):card(-42,0,-19,'K','♠')+card(25,-7,11,'A','♥')+(hero?'<g transform="translate(84 48) scale(.72)">'+tile(0,0,33,true)+'</g>':'')}</g></svg>`
}
function cards(){return '<div class="grid">'+games.map((g,i)=>`<button class="game" onclick="setup(${i})">${art(i)}<div class="between"><b>${g}</b><i>↗</i></div><small>${['4 joueurs · Équipes','2 à 6 joueurs','2 à 4 joueurs','2 ou 4 · Tunisienne'][i]}</small></button>`).join('')+'</div>'}
function historyList(all=false){return H.history.length?H.history.slice(0,all?undefined:3).map(d=>`<a class="box between" href="#g/${d.id}"><div>${d.config.game} · ${raw(d.labels.join(' / '))}<br><small>${d.date} · Objectif ${d.target}</small></div><b>${d.totals.join(' – ')}</b><span class="tag">${d.status}</span></a>`).join(''):'<div class="empty muted">Vos parties apparaîtront ici dès le premier lancement.</div>'}
function home(){app.innerHTML=`<section class="hero">${art(-1)}<div><div class="mini">✦ &nbsp; Carnet de scores</div><h1>À vous de jouer.<br><em>On compte les points.</em></h1><p>Suivez vos scores en direct, entre amis ou au café.</p><div class="row">${btn('＋ Nouvelle partie',"go('new')",'gold')}${btn('Rejoindre',"invite()",'ghost')}</div></div></section><div class="section between"><h2>Choisissez votre jeu</h2><small>4 jeux</small></div>${cards()}<div class="section between"><h2>Parties récentes</h2><a class="link" href="#history">Tout voir →</a></div>${historyList()}`}
function invite(){dialog('<h2>Rejoindre une partie</h2><label>Code ou lien<input id="code"></label>'+actions('Rejoindre',"joinCode()"))}
function joinCode(){let s=$('code').value.trim().split('/').pop();if(!/^[\w-]{24}$/.test(s))throw Error('Code invalide');go('g/'+s)}
const actions=(label,fn)=>'<div class="actions">'+btn('Fermer','modal.close()')+btn(label,fn,'primary')+'</div>'
function setup(i){
 let variants=Object.keys(H.catalog).filter(k=>H.catalog[k].game==games[i]&&!H.off.includes(k))
 if(!variants.length)return show('Aucune variante disponible.')
 show(`<a href="#">← Accueil</a><h1>${games[i]}</h1><div class="box"><label>Variante d’essai · règles à valider<select onchange="configure(this.value)">${variants.map(k=>`<option value="${k}">${H.catalog[k].mode}</option>`).join('')}</select></label><div id="config"></div></div>`)
 configure(variants[0]);scrollTo(0,0)
}
function configure(k){
 rule=k;target=null
 let r=H.catalog[k];amount=r.limits[0]
 $('config').innerHTML=`<p class="muted">Fin après une manche dès qu’un total atteint ou dépasse le seuil. ${r.low?'Le plus petit':'Le plus grand'} total gagne. Victoire partagée en cas d’égalité. Bonus à compter manuellement.</p><h3>À combien de points se termine la partie ?</h3><div class="row">${r.presets.map(x=>btn(x+' pts','pick('+x+',this)','preset')).join('')}</div><label>Ou objectif personnalisé<input id="custom" type="number" min="1" max="9999" placeholder="1 à 9 999" oninput="pick(+this.value)"></label><div id="players"></div><p>Responsable de saisie · <b>Vous</b></p><div id="summary"></div><div class="actions"><button class="primary" id="start" disabled onclick="review()">Vérifier la partie →</button></div>`
 players()
}
function players(){
 let r=H.catalog[rule],prev=names()
 $('players').innerHTML=`<div class="between"><h3>Joueurs (${amount})</h3><div>${amount>r.limits[0]?btn('−','amount--;players()'):''} ${amount<r.limits[1]?btn('+','amount++;players()'):''}</div></div>`+Array.from({length:amount},(_,i)=>`<label>${r.teams?'Équipe '+(i<2?'A':'B')+' · ':''}Joueur ${i+1}<input maxlength="30" class="person" oninput="check()" value="${esc(prev[i]||'')}" placeholder="Prénom ou pseudo"></label>`).join('')
 check()
}
function names(){return [...document.querySelectorAll('.person')].map(x=>x.value.trim())}
function pick(x,el){target=x;if(el)$('custom').value='';document.querySelectorAll('.preset').forEach(b=>b.classList.toggle('selected',b===el));check()}
function check(){let n=names();$('start').disabled=!(Number.isInteger(target)&&target>0&&target<=9999&&n.every(Boolean)&&new Set(n.map(x=>x.toLowerCase())).size==amount)}
function review(){
 let r=H.catalog[rule];dialog(`<h2>${r.game} · ${target} points</h2><p>${r.mode}</p><p>${names().map((n,i)=>(r.teams&&i%2==0?'<br>Équipe '+(i?'B':'A')+' · ':'')+raw(n)).join(' ')}</p>Vous tenez les scores. L’objectif sera verrouillé.${actions('Démarrer','createGame(this)')}`)
}
async function createGame(el){el.disabled=true;try{go('g/'+(await api('create',{rule,target,names:names(),table:T})).id)}finally{el.disabled=false}}

function platformURL(){return location.protocol=='file:'||['localhost','127.0.0.1'].includes(location.hostname)?wifiURL:location.origin+'/'}
function share(path,title){
 let url=path?location.origin+'/#'+path:platformURL(),query='?s='+encodeURIComponent(url)
 dialog(`<h2>${esc(title)}</h2><img class="qr" alt="QR Code" src="${location.protocol=='file:'?'QR_IMAGE_PLACEHOLDER':'/qr'+query}">${!path&&url.startsWith('http:')?'<p>Scannez sur le même réseau Wi-Fi.</p>':''}${!path&&location.origin!=new URL(url).origin?'<p>Lancez d’abord « RACHMA WiFi.cmd » sur le PC.</p>':''}<input dir="ltr" aria-label="Lien" readonly value="${esc(url)}" onclick="this.select()"><div class="actions">${location.protocol=='file:'?'':'<a class="btn" target="_blank" href="/pdf'+query+'">PDF</a>'}${btn('Imprimer','print()')}${btn('Fermer','modal.close()','primary')}</div>`)
}
async function live(id,n){
 if(n!=routeNo)return
 try{
 let d=await api('view',{id});if(n!=routeNo)return
 if(d.join)return show(`<h1>${d.game}</h1><div class="box">${d.status=='En cours'?'<label>Votre pseudo de connexion<input id="alias" maxlength="30"></label>'+btn('Rejoindre en lecture seule',"join('"+id+"')",'primary'):d.status}</div>`)
 if(D?.version!==d.version||D?.connected!==d.connected){
 D=d;let active=d.status=='En cours',edit=active&&d.mine
 show(`<div class="between"><h1>${d.config.game}</h1><span class="tag">${d.status}</span></div><div class="between"><h3>Objectif · ${d.target} pts</h3>${active?btn('Inviter ↗',"share('g/'+D.id,'Rejoindre la partie')"):''}</div><p class="muted">${d.config.mode} · ${d.mine?'Vous tenez les scores':'Lecture seule'} · ${d.connected} accès</p>${d.winners.length?'<h2>🏆 '+d.winners.map(i=>raw(d.labels[i])).join(' et ')+'</h2>':''}<div class="scores">${d.labels.map((l,i)=>`<div class="box"><small>Rang ${1+d.totals.filter(x=>d.config.low?x<d.totals[i]:x>d.totals[i]).length}</small><br><b>${raw(l)}</b><strong>${d.totals[i]}</strong><progress max="${d.target}" value="${d.totals[i]}"></progress></div>`).join('')}</div>${edit?btn('＋ Saisir la manche '+(d.rows.length+1),'roundForm()','primary'):''}<div class="section"><h2>Manches</h2>${d.rows.map((r,i)=>`<div class="line between">N° ${i+1}<b>${r.join(' / ')}</b>${edit?btn('Corriger','roundForm('+i+')'):''}</div>`).reverse().join('')||'Aucune manche saisie.'}</div>${edit?'<div class="actions">'+(d.rows.length?btn('Annuler la dernière manche',"changeGame('undo')"):'')+btn('Annuler la partie',"changeGame('cancel')",'danger')+'</div>':''}`)
 }
 if(d.status=='En cours')timer=setTimeout(()=>live(id,n),2000)
 }catch(e){error(e);if(n==routeNo)timer=setTimeout(()=>live(id,n),5000)}
}
async function join(id){await api('join',{id,alias:$('alias').value.trim()});route()}
function roundForm(i){
 dialog(`<h2>Manche ${(i??D.rows.length)+1}</h2><p>${D.config.mode}</p>`+D.labels.map((x,j)=>`<label>${raw(x)}<input class="pts" type="number" inputmode="numeric" min="0" max="9999" required value="${D.rows[i]?.[j]??''}"></label>`).join('')+actions('Valider',"changeGame('"+(i==null?'add':'edit')+"',"+i+","+D.version+")"))
}
async function changeGame(a,index,version=D.version){
 let points=[...document.querySelectorAll('.pts')].map(e=>e.valueAsNumber)
 if(a!='add'&&!confirm(translate('Confirmer cette modification ?')))return
 await api(a,{id:D.id,version,index,points});modal.close();route()
}
function cafe(){
 show(`<h1>Espace café</h1>${H.email?`<div class="box"><label>Établissement<input id="venue" maxlength="30" value="${esc(H.tables[0]?.[1]||'')}"></label><label>Nom de la table<input id="label" maxlength="30" placeholder="Table 01"></label>${btn('Ajouter une table',"act('seat',{venue:$('venue').value.trim(),label:$('label').value.trim()})",'primary')}</div>`:'<a class="link" href="#account">Créez un compte pour gérer vos tables →</a>'}${H.tables.map(([t,v,l,on,count],i)=>`<div class="box"><h3>${raw(v+' · '+l)}</h3>${count} partie(s)<div class="actions">${on?`<a class="btn" href="#t/${t}">Ouvrir</a>${btn('QR Code',"share('t/"+t+"',H.tables["+i+"].slice(1,3).join(' · '))")}`:''}${btn(on?'Désactiver':'Réactiver',"act('switch',{table:'"+t+"'})")}</div></div>`).join('')}`)
}
async function act(a,b={}){await api(a,b);route()}
function account(){
 show('<h1>Mon compte</h1><div class="box">'+(H.email?esc(H.email)+'<p>Identifiant · '+H.uid+'</p>'+btn('Déconnexion',"act('logout')"):`<p>Enregistrez votre profil invité pour conserver votre historique.</p><label>E-mail<input id="email" type="email"></label><label>Mot de passe<input id="pass" type="password" placeholder="10 caractères minimum"></label><div class="actions">${['register','login'].map((a,i)=>btn(i?'Connexion':'Créer mon compte',"act('"+a+"',{email:$('email').value.trim(),password:$('pass').value})",i?'':'primary')).join('')}</div>`)+'</div>')
}
async function subscribe(){
 let s=await navigator.serviceWorker.ready
 let sub=await s.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:H.key})
 await api('subscribe',{sub});alert(translate('Notifications activées'))
}
async function adminPage(){
 let d=await api('admin')
 show('<h1>Administration</h1><h2>Variantes d’essai</h2>'+Object.entries(H.catalog).map(([k,r])=>'<div class="line between">'+r.game+' · '+r.mode+btn(H.off.includes(k)?'Réactiver':'Suspendre',"act('toggle',{id:'"+k+"'})")+'</div>').join('')+'<h2>Comptes</h2>'+d.users.map(([id,e,b])=>'<div class="line between">'+esc(e)+(id!=H.uid?btn(b?'Débloquer':'Bloquer',"act('block',{id:'"+id+"'})"):'')+'</div>').join('')+'<h2>Établissements · tables</h2>'+d.venues.map(x=>esc(x.join(' · '))).join('<br>')+'<h2>Journal</h2>'+d.events.map(x=>esc(x.join(' · '))).join('<br>'))
}
async function route(){
 let n=++routeNo;clearTimeout(timer);D=null;T='';modal.close();scrollTo(0,0)
 let [p,id]=location.hash.slice(1).split('/')
 if(['g','t'].includes(p)&&!/^[\w-]{24}$/.test(id))p=''
 app.innerHTML=''
 H=await api('home');if(n!=routeNo)return
 nav.innerHTML=`<a class="brand" href="#"><img src="/icon.svg" alt="">RACHMA</a><button data-raw id="language" onclick="switchLanguage()">العربية</button><button class="qrbtn" onclick="share('','Ouvrir RACHMA')"><svg width="17" height="17" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 1h6v6H1zM11 1h6v6h-6zM1 11h6v6H1zM11 10v4h3v3m3-7v3m-7 4h2m4 0h2"/></svg> QR de la plateforme</button><a href="#">Accueil</a><a href="#history">Historique</a><a href="#cafe">Espace café</a>${H.admin?'<a href="#admin">Admin</a>':''}<a href="#notes" aria-label="Notifications"><svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 17h16l-2-4V9a6 6 0 0 0-12 0v4zM10 20q2 3 4 0"/></svg>${H.notes.some(x=>!x[2])?'●':''}</a><a href="#account">${H.email?'Mon compte':'Connexion'}</a>`
 if(p=='g')return live(id,n)
 if(p=='t'){
 let t=await api('table',{table:id});T=id
 app.innerHTML='<h1>'+raw(t.title)+'</h1>'+(t.id?btn('Rejoindre la partie',"go('g/"+t.id+"')",'primary'):'<h2>Nouvelle partie</h2>'+cards());return
 }
 if(p=='new')app.innerHTML='<h1>Nouvelle partie</h1><h2>Choisissez votre jeu</h2>'+cards()
 else if(p=='history')show('<h1>Historique</h1>'+historyList(true))
 else if(p=='account')account()
 else if(p=='cafe')cafe()
 else if(p=='admin')adminPage()
 else if(p=='notes'){
 show('<h1>Notifications</h1>'+(H.key&&'PushManager' in window?btn('Activer les notifications','subscribe()'):'<p>Notifications dans l’application</p>')+(H.notes.map(([m,g,s])=>`<a class="box between" href="#g/${g}">${s?'':'● '}${esc(m)} →</a>`).join('')||'Aucune notification.'))
 await api('read')
 }else home()
}
window.onhashchange=route
if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js')
route()

