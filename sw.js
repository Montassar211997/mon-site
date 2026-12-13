self.onpush=e=>{let {msg,id}=e.data.json();e.waitUntil(self.registration.showNotification('RACHMA',{body:msg,data:id,icon:'/icon.svg'}))}
self.onnotificationclick=e=>{e.notification.close();e.waitUntil(clients.openWindow('/#g/'+e.notification.data))}
