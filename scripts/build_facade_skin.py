"""Interface native « façade » de πClideaN (1.5.0).   python3 scripts/build_facade_skin.py   (écrit build/skin)
Les images viennent de src/skin (facade_assets.py, Chrome) ; ici, seulement Pillow. 1.5.1 : outils TRIG / ACCENT / FILL / SELECT, RATCHET et DECAY retirés."""
import os,copy,json,math,hashlib,shutil,zipfile
from PIL import Image,ImageDraw
from project_config import FOLDER,SKIN_IDENTIFIER,VERSION
from provenance import inputs,tree,timestamp
from facade_geo import *
P=list(PAR.values());I={k:i for i,k in enumerate(PAR)};assert list(I)==(B/'params.lock').read_text().split() and len(I)<=4096
RECEIPT=B/os.environ.get('PICN_SKIN_RECEIPT','build/skin-receipt.json');OUT=B/os.environ.get('PICN_SKIN_OUTPUT','build/skin')/FOLDER;A=OUT/'Plugin Skins'
if OUT.exists():shutil.rmtree(OUT)
A.mkdir(parents=True);defs=[];DEF={}
for f in (B/'src/skin').glob('*.png'):shutil.copyfile(f,A/f.name)
AMB,TEAL='#a5650f','#22627c'
def child(kind,data,x,y,w,h,cond=(),focus='No'):return {'version':2,'componentData':{'version':1,'name':kind,'type':kind,'data':data},'handle remapping':{'version':1,'map':[]},'bounds':dict(version=2,acceptsHWFocus=focus,showWhenDataModelInvalid='Hide',whenVisible='Always',boundsType='Absolute',bounds=f'{round(x)} {round(y)} {w} {h}',additionalInvalidatingHandles=list(cond))}
def gate(k,v,n=2):return f'IndexedEnabling/{v}/{n}/Parameter {I[k]}'
LANE=[[gate('line_select16',v,16)] for v in range(16)]
def art(fn,x,y,w,h,cond=()):assert (A/fn).exists(),fn;return child('Image',dict(version=2,imageType='Regular',colour='0',image=fn),x,y,w,h,cond)
def solid(c,x,y,w,h):return child('Image',dict(version=2,imageType='Regular',colour=c,image=''),x,y,w,h)
def strip(fn,n,x,y,w,h):return child('Image',dict(version=2,imageType='FilmStrip',colour='0',image=fn,numFrames=n,handleName='Data',animated=False),x,y,w,h)
def action(h,ev='Mouse Down'):return {'version':2,'onAction':ev,'handler':h,'handleName':'Data','additionalData':'','handle remapping':{'version':1,'map':[]}}
TOG=[action('Toggle Switch'),action('Toggle Switch','Enter Pressed')];QL=[action('Q-Link')]
def local(parts,actions=(),tag='c'):
 n=f'{tag}{len(defs)}';clear=dict(version=1,colour='0',image='')
 defs.append(dict(key=n,value=dict(version=4,actions=list(actions),backgroundData=dict(version=1,focussed=clear,unfocussed=clear),ignoreMousePresses=not actions,disableCoarseDataWheel=False,repeats=1,hideQLinkBounds=True,componentsData=parts)));return n
def once(q,f):
 if q not in DEF:DEF[q]=f()
 return DEF[q]
def place(kind,key,x,y,w,h,cond=(),focus='Yes'):c=child(kind,dict(version=1,handleName='Data'),x,y,w,h,cond,focus);c['handle remapping']['map']=[dict(key='Data',value=f'Parameter {I[key]}')];return c
def label(x,y,w,h,n,j='horizontallyCentred verticallyCentred',c='ff203745'):return child('Label',dict(version=1,textStyle=dict(version=1,font=dict(version=1,name='Titillium Web',style='Regular',height=float(n)),colour=c,justification=j,case='Original'),type='Value',handleName='Data'),x,y,w,h)
def texte(key,x,y,w,h,n=22,j='horizontallyCentred verticallyCentred',cond=()):return place(once(('t',w,h,n,j),lambda:local([label(0,0,w,h,n,j)],(),'txt')),key,x,y,w,h,cond,'No')
def ring(w,h,r=9):  # liseré de sélection, même arrondi que l'élément
 fn=f'focus_{w}_{h}_{r}.png'
 if not (A/fn).exists():
  k=4;im=Image.new('RGBA',(w*k,h*k));ImageDraw.Draw(im).rounded_rectangle((k,k,(w-1)*k-1,(h-1)*k-1),radius=r*k,outline='#15232f',width=2*k);im.resize((w,h),Image.Resampling.LANCZOS).save(A/fn)
 c=art(fn,0,0,w,h);c['bounds']['whenVisible']='WhenFocussed';return c
Image.new('RGBA',(8,1024)).save(A/'touch.png')
def touch(w,h,o='Vertical'):return child('Knob',dict(version=5,knobType='FilmStrip',filmStrip='touch.png',numFrames=127,invert=False,dragOrientation=o,handleName='Data'),0,0,w,h)
def dial(d,cy,cond=(),W=136,focus='Yes'):
 key,_,cx,k,r,b=d;w,h=DW[r]
 return place(once(('dial',k,r,b,W,focus),lambda:local([strip(f'dial_{k}{r}{"b" if b else ""}.png',129,(W-w)//2,72-DY,w,h),label(0,72+r+4,W,26,22)]+([ring(W,144,12),touch(W,144)] if focus=='Yes' else []),QL if focus=='Yes' else (),'dial')),key,cx-W/2,cy-72,W,144,cond,focus)
def face(w,h,t,on=0,c='b',n=18,dd=0):fn=face_png(w,h,t,int(on),c,n,dd);assert (A/fn).exists(),('relancer facade_assets.py',w,h,t,on,c,n,dd);return fn
def press(key,faces,x,y,w,h,cond=(),plus=()):return place(local([art(f,0,0,w,h,c) for f,c in faces]+list(plus)+[ring(w,h-2)],TOG,'press'),key,x,y,w,h,cond)
def two(key,T,x,y,w,h,c='g',lit=(0,1),cond=()):return press(key,[(face(w,h,t,lit[i],c),[gate(key,i)]) for i,t in enumerate(T)],x,y,w,h,cond)

def opt(w,h,T,i,c='b',n=18,N=0,s=0):return once(('opt',w,h,T[i],N or len(T),i+s,c),lambda:local([child('Button',dict(version=2,onImage=face(w,h,T[i],1,c,n),offImage=face(w,h,T[i],0,c,n),buttonId=i+s,numButtonsInGroup=N or len(T),handleName='Data',gestureBehaviour='Instant'),0,0,w,h,(),'Yes')],QL,'opt'))
def groupe(key,T,x,y,w,h,dx,dy=0,cond=(),c='b',n=18):return [place(opt(w,h,T,i,c,n),key,x+i*dx,y+i*dy,w,h,cond) for i in range(len(T))]
def sur(c,key):c['handle remapping']['map']=[dict(key='Data',value=f'Parameter {I[key]}')];return c  # image ou texte lié à un autre paramètre
def momentane(key,t,x,y,w,h,c='y',cond=(),n=18):return press(key,[(face(w,h,t,i,c,n),[gate(key,i)]) for i in (0,1)],x,y,w,h,cond)
def couleur(c):return [int(c[i:i+2],16) for i in (1,3,5)]
def ms(p,m,s,n,x,y,w,h,g):
 for i,(k,l) in enumerate(((m,'m'),(s,'s'))):p.append(press(k,[(f'ms_{n}{l}{o}.png',[gate(k,o)]) for o in (0,1)],x+i*(w+g),y,w,h))
ETATS=[((0,0),lambda i:[gate(f'l{i}_mute',0),gate(f'lane_flash{i}',0)]),((0,1),lambda i:[gate(f'l{i}_mute',0),gate(f'lane_flash{i}',1)]),((1,0),lambda i:[gate(f'l{i}_mute',1)])]
def ligne(n,i,x,y,w,h):return press(f'edit_line{i}',[(f'l{n}{i}_{m}{a}{s}.png',c(i)+[gate(f'line_on{i}',s)]) for (m,a),c in ETATS for s in (0,1)],x,y,w,h)
# ---------- panneaux : « dialog » ouvre, « close » ferme, comme en 1.4.3 ----------
def cadre(l,op,titre,w,h,x,y,ferme='close',haut=None):
 voile=once(('voile',),lambda:local([solid('7004070d',0,0,1280,628)],TOG,'voile'));assert 0<=x and x+w<=1280 and 0<=y and y+h<=628,(titre,x,y,w,h)
 l.append(place(voile,ferme,0,0,1280,628,op,'No'))
 if haut:k,faces,a,b,c,d=haut;l.append(place(local([art(f,0,0,c,d,g) for f,g in faces],(),'haut'),k,a,b,c,d,op,'No'))
 l.append(place(once(('pan',titre,w),lambda:local([art(panel_png(w,h,titre),0,0,w,h)],QL,'panneau')),ferme,x,y,w,h,op,'No'))
def liste(p,l,opener,key,T,titre,dialog,x,y,w,h,choix='map_sound',N=11,ctx=(),cond=(),cache=()):
 """Bouton qui montre la valeur et ouvre son panneau ; les options écrivent dans `choix` (N positions)."""
 n=len(T);F=lambda o:[(face(w,h,t,o,'b',18,1),[gate(key,i,n)]) for i,t in enumerate(T) if i not in cache];vis=[i for i in range(n) if i not in cache];c,r,pw,ph=panel_size(len(vis))
 tt=local([sur(art(f,0,0,w,h,g),key) for f,g in F(0)]+[ring(w,h-2)],TOG,'liste');p.append(place(tt,opener,x,y,w,h,cond));op=[gate('dialog',dialog,8)]+list(ctx)
 px=min(max(20,x+w//2-pw//2),1260-pw);py=y+h+6 if y+h+6+ph<620 else y-6-ph
 cadre(l,op,titre,pw,ph,px,py,haut=(key,F(1),x,y,w,h))
 l+=[place(opt(170,44,T,i,'e',17,N),choix,px+24+j%c*182,py+62+j//c*56,170,44,op) for j,i in enumerate(vis)]+[press('close',[(face(160,44,'CLOSE',1,'b',17),())],px+(pw-160)//2,py+66+r*56,160,44,op)]
# ---------- pages ----------
def base(n):return [art(f'bg_{n}.png',0,0,1280,628)]
bk=lambda i:f'mod_trace1_{i}'
def p_bank():
 p,l=base('bank'),[];p+=[art('lien.png',BX(k)+150,BY(k)+47,60,8,[gate(bk(2+k),1)]) for k in range(11) if k!=5]
 for k in range(12):
  x,y=BX(k),BY(k);b=child('Button',dict(version=2,onImage=f'motif{k}1.png',offImage=f'motif{k}0.png',buttonId=k,numButtonsInGroup=12,handleName='Data',gestureBehaviour='Instant'),0,0,154,106,(),'Yes')
  p+=[place(local([b],QL,'motif'),bk(0),x,y,154,106),art('joue.png',x+10,y+10,28,28,[gate(bk(1),k,12)]),art('suivant.png',x,y,154,106,[gate(bk(13),k,13)])]
  if k<11:p.append(two(bk(2+k),['>','>'],x+158,y+24,40,56))
 p+=[texte(bk(22),760,6,490,30,22,'right verticallyCentred')]+[dial((bk(d[0]),*d[1:]),418) for d in BNK]
 p+=[momentane(bk(23),'IMPORT KIT',20,513,180,50),texte('step_label',212,513,520,50,23)]+[momentane(bk(19+i),t+' PATTERN',748+i*172,513,168,50) for i,t in enumerate(('COPY','PASTE','CLEAR'))]+[ligne('b',i,20+i*156,568,148,56) for i in range(8)]
 x,y,w,h=50,46,1180,536;op=[gate('mapping_label',1,3)];cadre(l,op,'IMPORT KIT',w,h,x,y,'name14')
 b=lambda k,t,dx,dy,bw:momentane(k,t,x+dx,y+dy,bw,44,'b' if t=='CLOSE' else 'y',op,17 if t=='CLOSE' else 18)
 ent=local([art('entree.png',0,0,560,44),label(14,0,532,44,25,'left verticallyCentred'),ring(560,44)],TOG,'entree')
 l+=[b('name9','UP',24,62,120),b('name10','USER / SD',156,62,180),b('name11','DRIVES',348,62,180),b('name14','CLOSE',w-184,62,160),texte('line_label',x+28,y+114,w-56,32,24,'left verticallyCentred',op)]
 l+=[place(ent,f'name{i}',x+24+i%2*572,y+154+i//2*56,560,44,op) for i in range(8)]+[b('name12','PREVIOUS',24,396,180),texte('target_label',x+(w-320)//2,y+396,320,44,24,cond=op),b('name13','NEXT',w-204,396,180),texte('step_label',x+28,y+462,w-56,44,24,'left verticallyCentred',op)]
 return p+l
def p_pattern():  # 1.5.1 : TRIG / ACCENT / FILL / SELECT comme πTToresQ ; SELECT = réglages du pas choisi
 p,l=base('pattern'),[];V=[[gate('edit_view',k)] for k in (0,1)];R=[gate('rand_mode',0)];K=[gate('rand_mode',1)]
 p+=[art(f'haut{k}.png',0,0,1280,184,V[k]) for k in (0,1)]+[art(f'noms{k}.png',20,PY-79,1240,40,V[k]) for k in (0,1)]
 p+=[art(f'lane{i}.png',228,5,200,30,V[0]+LANE[i]) for i in range(16)]+[art(f'tl{i}.png',526,5,240,30,V[1]+LANE[i]) for i in range(16)]
 p+=[place(local([strip('numpasd.png',32,0,0,200,30)],(),'numpasd'),'step_position',330,5,200,30,V[1],'No'),place(local([strip('numpas.png',32,0,0,200,30)],(),'numpas'),'step_position',1056,53,200,30,V[1],'No')]
 p+=[momentane('erase_values','CLEAR STEP',1076,96,160,56,'y',V[1])]
 p+=[dial(d,PY,V[0]+R) for d in LIN]
 key,_,cx,k,r,b=SEL[0];w,h=DW[r]  # STEP : la valeur montrée est le pas visible (1-32)
 p.append(place(local([strip(f'dial_{k}{r}.png',129,(136-w)//2,72-DY,w,h),sur(label(0,72+r+4,136,26,22),'step_position'),ring(136,144,12),touch(136,144)],QL,'dial'),key,cx-68,PY-72,136,144,V[1]))
 p+=[dial(d,PY,V[1]) for d in SEL[1:]]
 p+=[art('modif.png',SX[i]+o,46,12,12,V[1]+[g]) for i,o,g in ((1,48,gate('step_custom0',1)),(2,58,gate('step_custom1',1)),(3,30,gate('preview0',1,5)))]
 for i,(key,_,x,k,r,b) in enumerate(LIN):  # RAND : toucher un réglage le choisit (vert), sa valeur reste affichée
  c=local([art('choisi.png',0,0,140,134,[gate(f'rand_pick{i}',1)]),sur(strip(f'dial_{k}{r}{"b" if b else ""}.png',129,20,18,100,104),key),sur(label(0,110,140,26,22),key),ring(140,134,12)],TOG,'rand');p.append(place(c,f'rand_toggle{i}',x-70,43,140,136,V[0]+K))
 y=190;TT=[t for t,_ in sorted(OUTILS,key=lambda o:o[1])]
 p+=[place(opt(104,48,TT,v,'b',18,4),'edit_tool',20+n*110,y,104,48) for n,(_,v) in enumerate(OUTILS)]
 liste(p,l,'open_bank','play_mode',PLAY,'PLAYHEAD',3,566,y,126,48);p.append(press('auto_rotate',[(face(160,48,'AUTO ROT',i,'g'),[gate('auto_rotate',i)]) for i in (0,1)],704,y,160,48));ms(p,'sel_mute','sel_solo','l',1044,y,104,48,8)
 y=246;p+=groupe('redo',['A','B'],110,y,80,48,86)+[momentane(k,t,x,y,140,48,'y') for k,t,x in (('undo','VAR',820),('open_target','RDM 8',970))]+[press('randomize',[(face(140,48,'RAND',o,'yg'[o]),[gate('rand_mode',o)]) for o in (0,1)],1120,y,140,48)]
 p+=[art(f'bloc{i}.png',20,303,64,200,LANE[i]) for i in range(16)]
 for i in range(32):  # un seul propriétaire tactile par pas, les images suivent editcell
  e=f'editcell{i}';c=[]
  for v in range(16):q=sur(strip(f'pas{v%8}.png',42,0,0,SW,SH),e);q['bounds']['additionalInvalidatingHandles']=list(LANE[v]);c.append(q)
  c.append(sur(strip(f'num{i}.png',42,6,SH-29,30,24),e))
  q=sur(strip('choix.png',42,0,0,SW,SH),e);q['bounds']['additionalInvalidatingHandles']=list(V[1]);c.append(q);p.append(place(local(c,TOG,'pas'),f'step_press{i}',CX(i%16),SY[i//16],SW,SH))
 for i in range(16):
  x,yy=20+i%8*156,516+i//8*55;c=[]
  for (m,a),g in ETATS:c.append(child('Button',dict(version=2,onImage=f'lp{i}_{m}{a}1.png',offImage=f'lp{i}_{m}{a}0.png',buttonId=i,numButtonsInGroup=16,handleName='Data',gestureBehaviour='Instant'),0,0,148,52,g(i)))
  p+=[place(local(c,QL,'ligne'),'line_select16',x,yy,148,52),art('modif.png',x+126,yy+8,12,12,[gate(f'mod_indicator{i}',1)])]
 op=[gate('dialog',4,8)];t='RDM 8 — generate patterns 01–08';cadre(l,op,t,900,250,190,302,haut=('dialog',[(face(140,48,'RDM 8',1,'b'),())],970,y,140,48));l+=[momentane('apply_rhythm','APPLY',470,302+180,160,44,'g',op,17),momentane('close','CANCEL',650,302+180,160,44,'b',op,17)]
 op=[gate('dialog',7,8)];x,yy=210,196;X=lambda i:x+26+i%16*50+i%16//4*3
 cadre(l,op,'VARIATIONS',860,424,x,yy,haut=None);l+=groupe('redo',['A','B'],x+252,yy+14,120,44,128,cond=op)+[momentane('erase_values','COPY A > B',x+576,yy+14,260,44,'y',op,17)]
 ap=local([strip('apercu.png',42,0,0,44,36)],(),'apercu')
 for i in range(32):a,b=X(i),yy+72+i//16*42;l+=[place(ap,f'editcell{i}',a,b,44,36,op,'No'),place(once(('num',i),lambda:local([strip(f'num{i}.png',42,0,0,30,24)],(),'num')),f'editcell{i}',a+4,b+9,30,24,op,'No')]
 l+=groupe('rhythm_choice',['LIGHT','MEDIUM','FREE'],x+24,yy+172,264,44,274,cond=op,n=17)
 for i,t in enumerate(('LENGTH','HITS','ROTATE','DIVISION')):l.append(press(f'rand_toggle{i+4}',[(face(195,44,t,o,'g',17),[gate(f'rand_pick{i+4}',o)]) for o in (0,1)],x+24+i*206,yy+226,195,44,op))
 l+=[texte('can_undo',x+28,yy+280,804,34,23,cond=op),momentane('close','CLOSE',x+24,yy+362,160,44,'b',op,17),momentane('reset_phase','ALTER',x+676,yy+362,160,44,'g',op,17)];return p+l
def segments():  # 3 styles x 32 x 32 (trait, palier, zone dense), en deux moitiés de 100 px ; même codage que mod_segment()
 k=3;H=2*TH;Y=lambda v:H/2-(v/15.5-1)*(H/2-7);st=[Image.new('L',(4,TH*3072)) for _ in (0,1)]
 for s in range(3):
  for q in range(1024):
   a,b=map(Y,divmod(q,32));t=Image.new('L',(4*k,H*k));d=ImageDraw.Draw(t)
   if s==2:d.rectangle((0,min(a,b)*k,4*k,H*k),fill=48);d.rectangle((0,min(a,b)*k,4*k,max(a,b)*k),fill=150)
   elif s==1:d.rectangle((0,a*k,4*k,H*k),fill=48);d.line((0,a*k,4*k,a*k),fill=255,width=round(2.4*k));a!=b and d.line((4*k-3,a*k,4*k-3,b*k),fill=255,width=6)
   else:m=2/max(1,math.hypot(4,b-a));u,v=4*m,(b-a)*m;d.polygon([(0,H*k),(0,a*k),(4*k,b*k),(4*k,H*k)],fill=48);d.line(((-u)*k,(a-v)*k,(4+u)*k,(b+v)*k),fill=255,width=round(2.4*k))
   t=t.resize((4,H),Image.Resampling.BOX);n=(s*1024+q)*TH;st[0].paste(t.crop((0,0,4,TH)),(0,n));st[1].paste(t.crop((0,TH,4,H)),(0,n))
 for j,c in enumerate((AMB,TEAL)):
  for m in (0,1):
   q=st[m].point([round(a/17) for a in range(256)]).convert('P');q.putpalette(couleur(c)*256);q.save(A/f'seg{j}{m}.png',transparency=bytes(i*17 for i in range(16)))
def p_mod():
 segments();p,l=base('mod'),[];slot=[[gate('mod_slot',i,4)] for i in range(4)]
 p+=[press(f'mod_choose{i}',[(face(150,50,f'MOD {i+1}'),())]+[(face(150,50,f'MOD {i+1}',1),slot[i])],20+i*158,8,150,50) for i in range(4)]+[place(local([sur(art(f'pad_{a}.png',0,0,238,50,[gate('mod_pad',a,17)]),'mod_pad') for a in range(17)]+[ring(238,48)],TOG,'pad'),'open_rhythm',1022,8,238,50),dial(MIX,350,W=110)]
 for j,x in enumerate(MX):
  o=1-j;p+=[two(f'mod{j}_on',['OFF','ON'],x+92,80,100,50),texte('mod_tempo',x+300,141,222,20,17,'right verticallyCentred')]
  for m in (0,1):
   s=local([child('Knob',dict(version=5,knobType='FilmStrip',filmStrip=f'seg{j}{m}.png',numFrames=3072,invert=False,dragOrientation='Vertical',handleName='Data'),0,0,4,TH)],(),'seg');p+=[place(s,f'g{j*4+k//32}_{k%32}',x+19+4*k,162+TH*m,4,TH,(),'No') for k in range(128)]
  N=[gate(f'mod{j}_dest',7,11)];s=child('Slider',dict(version=3,sliderType='TrackAndThumb',direction='Vertical',thumbImage='seuil.png',thumbTrackVisible=False,revealedImage='transp.png',handleName='Data'),0,0,512,190)
  p+=[place(local([s,ring(512,190,8)],QL,'seuil'),f'mod{j}_threshold',x+19,167,512,190,N),art('t_seuil.png',x+26,141,100,20,N),texte(f'mod{j}_threshold',x+108,140,50,22,18,'left verticallyCentred',N)]
  liste(p,l,f'open_sound{j*4}',f'mod{j}_wave',WAVES,'WAVEFORM',2,x+204,80,330,50,ctx=[gate('can_undo',j*4,8)])
  p.append(press(f'mod{j}_sync',[(face(110,48,'SYNC',i,'g'),[gate(f'mod{j}_sync',i)]) for i in (0,1)],x+16,398,110,48))
  liste(p,l,f'open_sound{j*4+2}',f'mod{j}_rate',RATES,'RATE',2,x+134,398,120,48,ctx=[gate('can_undo',j*4+2,8)],cond=[gate(f'mod{j}_sync',1)])
  p.append(place(once('hz',lambda:local([art(face(120,48,''),0,0,120,48),label(4,0,112,44,22),ring(120,46),touch(120,48)],QL,'hz')),f'mod{j}_hz',x+134,398,120,48,[gate(f'mod{j}_sync',0)]))
  liste(p,l,f'open_sound{j*4+3}',f'mod{j}_dest',DESTS[j],'DESTINATION',2,x+284,398,250,48,ctx=[gate('can_undo',j*4+3,8)],cache=(6,))  # 1.5.1 : DECAY retiré
  C=lambda d:[gate(f'mod{o}_on',1),gate(f'mod{o}_dest',d,11)]  # point orange : réglage piloté par l'autre LFO
  p.append(art('modif.png',x+246,394,12,12,C(8)))
  for w in range(11):  # une rangée par forme d'onde : suit toujours l'onde affichée
   g=[gate(f'mod{j}_wave',w,11)];L=rangee(j,w);T=tuple(d[1] for d in L);ws=100 if len(L)==5 or w==7 else 120
   fn=f'nm_{j}_{w if w in EXTRA else None}.png';p+=[art(fn,x+16,KY-74,518,30,g)]+[dial(d,KY,g,W=ws) for d in L]+[art('modif.png',L[i][2]+32,KY-54-22,12,12,g+C(9+i-0)) for i in (0,1)]
   if w==7:p+=[place(once('point',lambda:local([strip('point.png',129,0,0,30,120),label(0,120,30,20,15),ring(30,142,6),touch(30,142)],QL,'point')),f'mod{j}_c{k}',x+294+30*k,KY-70,30,142,g) for k in range(8)]
 op=[gate('dialog',6,8)];w,h=916,222;x=344;T=[f'A{i+1:02}' for i in range(16)];cadre(l,op,'SELECT LANE',w,h,x,66,haut=('mod_pad',[(f'pad_{a}.png',[gate('mod_pad',a,17)]) for a in range(17)],1022,8,238,50))
 for i in range(16):l.append(place(local([child('Button',dict(version=2,onImage=f'lo{i}1.png',offImage=f'lo{i}0.png',buttonId=i+1,numButtonsInGroup=17,handleName='Data',gestureBehaviour='Instant'),0,0,100,44,(),'Yes')],QL,'opt'),'mod_pad',x+24+i%8*110,66+58+i//8*52,100,44,op))
 l+=[momentane('apply_rhythm','NONE',x+24,66+166,160,44,'b',op,17),press('close',[(face(160,44,'CLOSE',1,'b',17),())],x+w-184,66+166,160,44,op)];return p+l
def p_lignes(d0):
 p,l=base('lignes'),[];p+=[art(f'rangee{i}.png',24,TY(i%8)-4,912,72,[gate(f'line_on{i}',1)]) for i in range(d0,d0+8)]+[art(f'lane{i}.png',1005,5,200,30,LANE[i]) for i in range(16)]
 for i in range(d0,d0+8):
  y=TY(i%8);p.append(ligne('t',i,32,y+5,80,54));t=once(('mini',i%8),lambda:local([child('Knob',dict(version=5,knobType='FilmStrip',filmStrip=f'mini{i%8}.png',numFrames=21,invert=False,dragOrientation='Vertical',handleName='Data'),0,0,18,54)],(),'mini'))
  p+=[place(t,f'trackcell{i}_{s}',TX(s),y+5,18,54,(),'No') for s in range(32)];ms(p,f'l{i}_mute',f'l{i}_solo','s',830,y+10,48,44,4)
 liste(p,l,'open_bank','play_mode',PLAY,'PLAYHEAD',3,1060,52,188,56);p+=[press('auto_rotate',[(face(284,48,'AUTO ROT',i,'g'),[gate('auto_rotate',i)]) for i in (0,1)],964,138,284,48)]+[dial(d,262) for d in TRK]+[dial(d,460) for d in GRV]
 return p+[texte('phase_offset',1050,327,34,28,21,'left verticallyCentred'),texte('phase_cycle',1146,327,100,28,21,'left verticallyCentred'),momentane('reset_phase','RESET PHASE',964,556,284,52)]+l
def p_config():
 p,l=base('config'),[];note=local([art(face(124,56,''),0,0,124,56),label(4,0,116,52,23),ring(124,54),touch(124,56)],QL,'note')
 for i in range(16):x,y=20+i//8*440,50+i%8*70;p+=groupe(f'l{i}_hold',['GATE','HOLD'],x+118,y,80,56,84,n=17)+[place(note,f'l{i}_dnote',x+294,y,124,56)]
 liste(p,l,'choose_bank','choose_sound',SCALES,'SELECT SCALE',5,922,56,320,56,'choose_sound',16);A_=[[gate('choose_target',v,4)] for v in range(4)]
 p+=[art('attente_e.png',922,56,320,56,A_[v]) for v in (1,3)]+[art('attente_d.png',932,136,136,144,A_[v]) for v in (2,3)]+[dial(STA,208),press('apply_mapping',[(face(146,56,'APPLY',v>0,'g'),A_[v]) for v in range(4)],1096,180,146,56)]
 return p+groupe('can_redo',COUNT,922,346,320,54,0,60)+[momentane('open_mapping','RESET',922,552,320,56)]+l
PAGES=[('BANK',p_bank(),[bk(i) for i in range(14,19)]),('PATTERN',p_pattern(),[f'q{i}' for i in range(8)]),('MOD',p_mod(),['mod0_depth','mod0_offset','mod0_phase','mod0_threshold','mod1_depth','mod1_offset','mod1_phase','mod1_threshold']),('01 - 08',p_lignes(0),['line_select16','auto_shift','auto_every','mod_trace1_24','mod_trace1_25']),('09 - 16',p_lignes(8),['line_select16','auto_shift','auto_every','mod_trace1_24','mod_trace1_25']),('CONFIG',p_config(),[])]
z=zipfile.ZipFile(B/'reference/skin-base.zip');assert hashlib.sha256((B/'reference/skin-base.zip').read_bytes()).hexdigest()==(B/'reference/skin-base.zip.sha256').read_text().split()[0]
J=json.loads(z.read('Plugin Skins/TUI.json'));E=J['pageData'];E['componentDefinitions']['localComponentDefinitions']=defs
for t,c,_ in PAGES:
 for q in c:x,y,w,h=map(int,q['bounds']['bounds'].split());assert x>=0 and y>=0 and w>0 and h>0 and x+w<=1280 and y+h<=628,(t,q['componentData']['type'],x,y,w,h)
E['tabs']=[dict(version=3,tabName=t,fnKeyIndex=i,fnKeySubIndex=0,qlinkBoundsData=['0 0 0 0'],componentName=local(c,(),'page'),initialSize='0 0 1280 628',scale=1.) for i,(t,c,_) in enumerate(PAGES)]
for n in ('Q-Links.json','Q-Links - 8by1.json','Q-Links - 4by4.json'):
 q=json.loads(z.read('Plugin Skins/'+(n if 'Plugin Skins/'+n in z.namelist() else 'Q-Links - 8by1.json')));rows=[]
 for i,(_,_,keys) in enumerate(PAGES):
  r=copy.deepcopy(q['Screen Mode Q-Links']['map'][0]);r.update(Tab=i+1,SubTab=1);r['Q-Links']={f'Q-Link {k}':-1 for k in range(1,17)};rows.append(r)
  for hw,k in zip([13,9,5,1,14,10,6,2],keys):r['Q-Links'][f'Q-Link {hw}']=I[k]
 q['Screen Mode Q-Links']['map']=rows;q['Program Mode Q-Links']=dict(rows[1]['Q-Links']);(A/n).write_text(json.dumps(q,indent=2)+'\n')
(OUT/'version.xml').write_text(f'<?xml version="1.0"?>\n<plugincontent version="1.0"><identifier>{SKIN_IDENTIFIER}</identifier><version>{VERSION.split("-",1)[0]}.0</version></plugincontent>\n',encoding='utf-8')
refs=[];regular=set()
def walk(x):
 if isinstance(x,dict):
  if x.get('type')=='Image' and isinstance(x.get('data'),dict) and x['data'].get('imageType')=='Regular' and x['data']['image']:regular.add(x['data']['image'])
  for k,v in x.items():
   if isinstance(v,str) and v.endswith('.png'):refs.append((x,k))
   else:walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(J);Image.MAX_IMAGE_PIXELS=None
for n in regular:  # Gen2 : petites images agrandies vers le bas
 im=Image.open(A/n)
 if im.width*im.height<6400:im=im.convert('RGBA');c=Image.new('RGBA',(im.width,math.ceil(6400/im.width)));c.paste(im,(0,0));c.save(A/n)
by={};canon={}
for n in sorted({o[k] for o,k in refs}):canon[n]=by.setdefault(hashlib.sha256((A/n).read_bytes()).digest(),n)
for o,k in refs:o[k]=canon[o[k]]
used=set(canon.values());mem=0
for f in A.glob('*.png'):
 if f.name not in used:f.unlink()
 else:
  with Image.open(f) as im:mem+=im.width*im.height*4
(A/'TUI.json').write_text(json.dumps(J,ensure_ascii=False,separators=(',',':')))
print(f'Skin : {len(defs)} définitions, {len(used)} images, {mem/1048576:.1f} Mio RGBA, TUI {(A/"TUI.json").stat().st_size//1024} Kio')
RECEIPT.parent.mkdir(parents=True,exist_ok=True);RECEIPT.write_text(json.dumps(dict(version=VERSION,inputs=inputs(),outputs=tree(OUT),timestamp_utc=timestamp()),indent=2)+'\n')
