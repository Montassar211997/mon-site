from dataclasses import dataclass

@dataclass
class Engine:
    game: str
    mode: str
    teams: bool
    limits: tuple
    presets: tuple
    low: bool=False
    def validate(self,names:list,target:int):
        assert_valid(type(target)==int and 1<=target<=9999,"Choisissez un objectif entre 1 et 9 999.")
        assert_valid(isinstance(names,list) and self.limits[0]<=len(names)<=self.limits[1],"Nombre de joueurs incorrect.")
        for n in names: name(n)
        assert_valid(len(set(n.casefold() for n in names))==len(names),"Utilisez des noms distincts.")
    def evaluate(self,rows:list,size:int,target:int)->dict:
        totals=[0]*size
        for row in rows:
            assert_valid(isinstance(row,list) and len(row)==size and all(type(x)==int and 0<=x<=9999 for x in row),"Points entiers de 0 à 9 999 requis.")
            totals=[x+y for x,y in zip(totals,row)]
        best=(min if self.low else max)(totals)
        winners=[i for i,x in enumerate(totals) if x==best] if rows and self.finish(totals,target) else []
        return dict(totals=totals,winners=winners,status='Terminée' if winners else 'En cours')

def assert_valid(ok,msg="Accès refusé"):
    if not ok: raise ValueError(msg)

def name(n):
    assert_valid(isinstance(n,str) and 0<len(n)<=30 and n.strip()==n and n.isprintable(),"Nom requis, 30 caractères maximum.")
    return n

class Belote(Engine):
    def finish(self,t:list,k:int)->bool:return t[0]>=k or t[1]>=k
class Rami(Engine):
    def finish(self,t:list,k:int)->bool:return any(x>=k for x in t)
class Domino(Engine):
    def finish(self,t:list,k:int)->bool:return max(t)>=k
class Chkobba(Engine):
    def finish(self,t:list,k:int)->bool:return max(t[0],t[1])>=k

rules=[
 Belote("Belote","Équipes · points déclarés",True,(4,4),(200,400,600)),
 Rami("Rami","Pénalités · le plus bas gagne",False,(2,6),(100,200,500),True),
 Rami("Rami","Points · le plus haut gagne",False,(2,6),(100,200,500)),
 Domino("Domino","Individuel · points remportés",False,(2,4),(50,100,150)),
 Domino("Domino","Équipes · points remportés",True,(4,4),(50,100,150)),
 Chkobba("Chkobba","Duel · total avec bonus inclus",False,(2,2),(11,21,31)),
 Chkobba("Chkobba","Équipes · total avec bonus inclus",True,(4,4),(11,21,31))]
catalog={str(i)+'-v1':vars(r) for i,r in enumerate(rules)}

