"""Images de l'interface « façade », rendues par Chrome dans src/skin avec le kit Outils/charte-facade.
   python3 scripts/facade_assets.py   — seulement si le dessin change (Playwright requis) ; build_facade_skin.py n'utilise que les PNG."""
import sys
from facade_geo import *
sys.path.insert(0,str(B.parent/'Outils/charte-facade'))
import facade as F
from facade import Dessin,bande_potard,rendre,_lin,ENCRE,OMBRE,CLAIR,FOND
O=B/'src/skin';O.mkdir(parents=True,exist_ok=True)
for f in O.glob('*.png'):f.unlink()
mel=lambda a,b,t:'#'+''.join(f'{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02X}' for i in (1,3,5))
F.DEFS=F.DEFS.replace('</defs>',''.join(_lin(f'v{i}',(mel(c,'#FFFFFF',.22),mel(c,'#000000',.12)))+_lin(f'u{i}',(mel(c,'#FFFFFF',.45),mel(c,'#FFFFFF',.1)))+_lin(f'w{i}',(mel(c,'#E4ECF0',.62),mel(c,'#C6D4DE',.62))) for i,c in enumerate(VOIX))
 +_lin('nuit',('#40596A','#2B4250'))+_lin('solo',('#D9705F','#B94A3D'))+_lin('mute',('#F3F4EF','#D3D7CF'))+_lin('capu',('#FDFEFE','#A9B8C2'))+'</defs>')
J={}
class D(Dessin):
 def rectp(s,x0,y0,x1,y1):s.plaque([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
 def noms(s,L,y):[s.nom(x,y,t) for _,t,x,*_ in L]
 def coul(s,x,y,w,h,t,f,bord='none',c=CLAIR,n=18):
  s.rect(x+1,y+3,w-2,h-4,OMBRE,8,ex='opacity=".28" filter="url(#sb)"');s.rect(x+1.5,y+1.5,w-3,h-5,f,8,bord,2)
  if t:s.texte(x+w/2,y+(h-4)/2+1+n*.35,t,n,600,c)
def im(fn,w,h,f,fond=None):d=D(w,h,fond);f(d);J[fn]=d
OR='#E8952A'
# ---------- fonds ----------
def bank(d):
 d.rectp(22,39,1258,284);d.titre(640,'PATTERNS')
 for a,b,t in ((22,990,'TIMING'),(1000,1258,'MASTER')):d.rectp(a,323,b,504);d.titre((a+b)/2,t,311)
 d.barre(995,298,206);d.noms(BNK,418)
def pattern(d):d.texte(480,221,'PLAYHEAD',17,ancre='start');d.texte(20,277,'VERSION',17,ancre='start')   # 1.5.1 : le haut suit la vue (haut0 / haut1)
im('haut0.png',1280,184,lambda d:(d.rectp(20,39,635,180),d.rectp(645,39,1260,180),d.barre(640,8,172),d.titre(952,'STEPS')))
im('haut1.png',1280,184,lambda d:(d.rectp(20,39,1042,180),d.rectp(1052,39,1260,180)))
def mod(d):
 for j,x in enumerate(MX):d.rectp(x,68,x+550,618);d.texte(x+18,112,f'LFO {j+1}',20,700,ancre='start');d.ecran(x+16,138,518,250,'',(x+19,162,512,200),4,4);[d.texte(x+83+128*k,380,t,13,400) for k,t in enumerate('1234')];d.fleche(x+266,420)
 d.texte(1010,40,'LANE',17,ancre='end');d.rectp(580,250,700,430);d.lien((570,340),(580,340));d.lien((700,340),(710,340));d.noms([MIX],350)
def lignes(d):
 d.rectp(20,8,940,620);d.rectp(950,39,1260,620);d.barre(945,8,612);d.texte(966,85,'PLAYHEAD',17,ancre='start');d.noms(TRK,262);d.noms(GRV,460)
 for y in (124,362,544):d.filet(966,1244,y)
 d.texte(1046,346,'SHIFTED',14,600,ancre='end');d.texte(1086,346,'·  CYCLE',14,600,ancre='start');d.texte(1106,388,'GROOVE',15,700)   # 1.5.1
def config(d):
 for a,b,t in ((20,450,'A01 - A08'),(460,890,'A09 - A16'),(904,1260,'SCALE')):d.rectp(a,39,b,618);d.titre((a+b)/2,t)
 d.barre(897,8,610);d.noms([STA],208);d.filet(922,1242,292);d.texte(1082,330,'COUNT-IN',17);d.filet(922,1242,538)
 for i in range(16):d.coul(32+i//8*440,50+i%8*70,96,56,f'A{i+1:02}','url(#repos)',VOIX[i%8],ENCRE,19)
for n,f in dict(bank=bank,pattern=pattern,mod=mod,lignes=lignes,config=config).items():im(f'bg_{n}.png',1280,628,f,FOND)
for k,L in enumerate((LIN,SEL)):
 def f(d):
  for _,t,x,*_ in L:d.texte(x-20,26,t)                       # y = PY - 53 dans la page
 im(f'noms{k}.png',1240,40,f)
im('numpas.png',200,30*32,lambda d:[d.titre(100,f'STEP {s+1}',21+30*s,18) for s in range(32)])
im('numpasd.png',200,30*32,lambda d:[d.titre(196,f'STEP {s+1}',21+30*s,ancre='end') for s in range(32)])
for i in range(16):im(f'tl{i}.png',240,30,lambda d:d.titre(4,f'· LANE A{i+1:02}',21,ancre='start'))
im('choisi.png',140,134,lambda d:d.rect(1,1,138,132,'#5F8069',12,'#4B6A55',2,'fill-opacity=".3"'))
im('modif.png',12,12,lambda d:d.svg(f'<circle cx="6" cy="6" r="5" fill="{OR}"/>'))
for i in range(16):im(f'lane{i}.png',200,30,lambda d:d.titre(100,f'LANE A{i+1:02}',21))
for q in FACES:im(face_png(*q),q[0],q[1],lambda d,q=q:d.bouton(0,0,q[0],q[1],xml(q[2]),q[3],q[4],q[5],q[6]))
for w,h,t in PANELS:
 def f(d):
  d.panneau(0,0,w,h,t)
  if t[:3]=='RDM':d.texte(w/2,92,'Notes and MUTE stay. Lanes 09–16 are unchanged.',18);d.texte(w/2,126,'01–08: LINE, step edits, A/B, HOLD, play modes and assigned MOD reset.',17,400)
 im(panel_png(w,h,t),w,h,f)
for k,r,b in DIALS:J[f'dial_{k}{r}{"b" if b else ""}.png']=bande_potard(k,r,b)
# ---------- lignes A01 - A16 : m muette, f joue, s choisie ----------
for n,w,h,N,c in (('p',148,52,16,19),('b',148,56,8,20),('t',80,54,16,18)):
 for i in range(N):
  for m,a in ((0,0),(0,1),(1,0)):
   for s in (0,1):
    k=i%8
    def f(d):
     if m:d.svg('<g opacity=".5">')
     d.coul(0,0,w,h,f'A{i+1:02}',f'url(#{"u" if a else "v"}{k})' if s else f'url(#w{k})' if a else 'url(#repos)',VOIX[k] if a or not s else 'none',ENCRE if a or not s else CLAIR,c)
     if m:d.svg('</g>')
    im(f'l{n}{i}_{m}{a}{s}.png',w,h,f)
for a in range(17):im(f'pad_{a}.png',238,50,lambda d:d.coul(0,0,238,50,f'A{a:02}' if a else 'NONE',f'url(#v{(a-1)%8})' if a else 'url(#repos)','none' if a else '#2F5F7A',CLAIR if a else ENCRE,19))
for i in range(16):
 for o in (0,1):im(f'lo{i}{o}.png',100,44,lambda d:d.coul(0,0,100,44,f'A{i+1:02}',f'url(#v{i%8})' if o else 'url(#repos)','none' if o else VOIX[i%8],CLAIR if o else ENCRE,17))
for n,w,h,M,S,z in (('l',104,48,'MUTE','SOLO',18),('s',48,44,'M','S',17)):
 for o in (0,1):
  im(f'ms_{n}m{o}.png',w,h,lambda d:d.coul(0,0,w,h,M,'url(#mute)' if o else 'url(#nuit)','#DCDFD8',ENCRE if o else '#F3F4EF',z))
  im(f'ms_{n}s{o}.png',w,h,lambda d:d.coul(0,0,w,h,S,'url(#solo)' if o else 'url(#nuit)','#D9705F',CLAIR if o else '#F0958A',z))
# ---------- BANK ----------
def led(d,x,y,on):
 if on:d.svg(f'<circle cx="{x}" cy="{y}" r="12" fill="#FF9E3D" opacity=".35"/>')
 d.svg(f'<circle cx="{x}" cy="{y}" r="7" fill="{"#FF9E3D" if on else "#93A9B7"}" stroke="{ENCRE}" stroke-opacity=".35"/>')
for i in range(12):
 for o in (0,1):
  def f(d):d.bouton(0,0,154,106,'',o,'b');d.texte(77,64,'ABCDEFGHIJKL'[i],36,600,CLAIR if o else ENCRE);led(d,24,24,0)
  im(f'motif{i}{o}.png',154,106,f)
im('joue.png',28,28,lambda d:led(d,14,14,1));im('lien.png',60,8,lambda d:d.rect(0,0,60,8,'#4B6A55',4));im('suivant.png',154,106,lambda d:d.rect(2.5,2.5,149,99,'none',8,'#FF9E3D',4))
# ---------- pas : éditeur (0-17), pages 01 - 16 (0-8) et aperçu des variations ----------
def case(d,y,w,h,v,e,r):  # e : 0 vide, 1 coup, 2 hors longueur
 if e==2:d.rect(1,y+1,w-2,h-2,'none',r,'#9DB1BE',1.2,'opacity=".7"');return
 d.rect(0,y,w,h,f'url(#{v})' if e else 'url(#vide)',r);d.rect(3,y+(1.8 if e else h-1.6),w-6,1.8 if e else 1,'#FFFFFF' if e else '#DCE6EC',.9,ex=f'opacity="{.45 if e else .7}"')
def marques(d,y,w,h,k):  # k : 2 accent (barre fine), 3 roulement (2 points fondus), 4 les deux
 if k in (2,4):d.rect(14,y+10,w-28,3.5,'#FFF3DC',1.5,ex='opacity=".8"')
 if k in (3,4):[pointr(d,w/2+(j-.5)*12,y+h/2,'#FFD9A0',3.6) for j in (0,1)]
def point(d,x,y,c,r=9):d.svg(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity=".28"/><circle cx="{x}" cy="{y}" r="{r*5/9:.2f}" fill="{c}"/>')
def pointr(d,x,y,c,r):point(d,x,y,c,r*1.9)  # r = rayon du coeur
def cadre(d,y,w,h,r,c,e):d.rect(e/2,y+e/2,w-e,h-e,'none',r,c,e)
# editcell : genre + 5 choisi + 10 tête + 20 réglages propres ; 40 hors longueur, 41 hors longueur choisi
def editeur(v,w,h,r,detail=1):
 def f(d):
  for s in range(42):
   y=s*h;k=s%5 if s<40 else 0;case(d,y,w,h,v,2 if s>=40 else k>0,r)
   if s>=40:continue
   if detail:marques(d,y,w,h,k)
   if detail and s//20:point(d,w-14,y+h-16,'#FFD9A0' if k else OR)
   if s//10&1:cadre(d,y,w,h,r,ENCRE,3.4 if w>50 else 2.4)
 return f
for v in range(8):
 im(f'pas{v}.png',SW,SH*42,editeur(f'v{v}',SW,SH,8))
 def f(d):  # trackcell : genre + 5 tête + 10 réglages propres ; 20 hors longueur
  for s in range(21):
   y=54*s;k=s%5 if s<20 else 0;case(d,y,18,52,f'v{v}',2 if s==20 else k>0,4)
   if s==20:continue
   if k in (2,4):d.rect(4.5,y+9,9,2.5,'#FFF3DC',1.25,ex='opacity=".8"')
   if k in (3,4):[pointr(d,9,y+22+j*7,'#FFD9A0',1.7) for j in (0,1)]
   if s//10:point(d,9,y+45,'#FFD9A0' if k else OR,4)
   if s//5&1:cadre(d,y,18,52,4,ENCRE,2.6)
 im(f'mini{v}.png',18,54*21,f)
for l in range(16):im(f'bloc{l}.png',64,200,lambda d:(d.rect(1.5,1.5,61,197,f'url(#w{l%8})',8,VOIX[l%8],2.4),d.texte(32,106,f'A{l+1:02}',20,600,ENCRE)))   # gros pad clair, liseré de la couleur
for l in range(16):im(f'rangee{l}.png',912,72,lambda d:d.rect(1,1,910,70,'#F1F6F9',10,VOIX[l%8],1.6))
im('apercu.png',44,36*42,editeur('on_b',44,36,5,0))
im('choix.png',SW,SH*42,lambda d:[cadre(d,s*SH,SW,SH,8,OR,4.5) for s in range(42) if s==41 or s<40 and s//5&1])
for s in range(32):im(f'num{s}.png',30,24*42,lambda d:[d.texte(3,24*e+18,str(s+1),15,600,'#7F96A5' if e>=40 else CLAIR if e%5 else ENCRE,'start') for e in range(42)])
# ---------- MOD ----------
for j in (0,1):
 for w in (None,4,7,8,9,10):
  def f(d):
   for _,t,x,*_ in rangee(j,w):d.texte(x-MX[j]-16,21,t)
   if w==7:d.texte(398,11,'CURVE',13)
  im(f'nm_{j}_{w}.png',518,30,f)
im('t_seuil.png',100,20,lambda d:d.texte(2,15,'THRESHOLD',14,700,'#B94A3D','start'))
im('seuil.png',512,4,lambda d:[d.rect(16*k+2,0.5,11,3,'#B94A3D',1) for k in range(32)]);im('transp.png',512,190,lambda d:None)
p=Dessin(30*16,120*9);p.bande=(30,120,129)
for f in range(129):
 a,b=f%16*30,f//16*120;y=b+8+96*(1-f/128);z=b+56;p.rect(a+12,b+8,6,104,'#2B4250',3);p.rect(a+12,min(y+4,z),6,abs(y+4-z),F.ARC,0);p.rect(a+4,y-4,22,16,'url(#capu)',4,'#7F929E')
J['point.png']=p
im('entree.png',560,44,lambda d:d.rect(1,1,558,42,'#C4D2DD',8,'#8FA4B2'))
for n,w,h in (('e',320,56),('d',136,144)):im(f'attente_{n}.png',w,h,lambda d:d.rect(1.5,1.5,w-3,h-5,'#5F8069',9,'#4B6A55',3,'fill-opacity=".22"'))
rendre(J,O);print(len(J),'images',sum(f.stat().st_size for f in O.glob('*.png'))//1024,'Kio')
