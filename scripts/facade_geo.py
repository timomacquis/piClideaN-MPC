"""Positions communes aux images (facade_assets.py) et à l'interface (build_facade_skin.py). Repère 1280 x 628."""
import hashlib,json
from pathlib import Path
B=Path(__file__).resolve().parents[1];PAR={p['key']:p for p in json.loads((B/'params.json').read_text())}
VOIX=['#B7593F','#C79F45','#6A6A90','#B75574','#8D5C97','#8BA045','#B05250','#9E6E9B']
DY=50;DW={38:(100,104)}                                # image d'un potard : centre à y = 50
CX=lambda i:round(92+i*71.4+i//4*8)                    # colonnes des 16 pas
# BANK
BX=lambda i:34+i%6*203
BY=lambda i:52+i//6*114
BNK=[(k,t,22+968*(i+.5)/4,'navy',38,0) for i,(k,t) in enumerate(((14,'LENGTH'),(15,'STEP RATE'),(16,'SWING'),(17,'FILL RATE')))]+[(18,'VELOCITY',1129,'navy',38,0)]
# PATTERN
PY,SW,SH,SY=111,66,96,(304,406)                       # 1.5.1 : deux rangées d'outils, pas moins hauts
PX=[(20 if i<4 else 645)+615*(i%4+.5)/4 for i in range(8)]
def rang(L):return [(k,t,x,c,38,0) for x,(k,t,c) in zip(PX,L)]
LIN=rang([('sel_velocity','VELOCITY','navy'),('sel_prob','PROBABILITY','navy'),('sel_humanize','HUMANIZE','cop'),('sel_gate','GATE','navy'),('sel_steps','LENGTH','navy'),('sel_hits','HITS','navy'),('sel_rotate','ROTATE','ivo'),('sel_division','DIVISION','navy')])
SX=[20+1022*(i+.5)/4 for i in range(4)]                # SELECT : réglages du pas choisi (Q1-Q4)
SEL=[(k,t,x,c,38,0) for x,(k,t,c) in zip(SX,(('selected_step','STEP','ivo'),('step_velocity','VELOCITY','navy'),('step_prob','PROBABILITY','navy'),('q3','GATE','navy')))]
OUTILS=(('TRIG',1),('ACCENT',2),('FILL',3),('SELECT',0))    # ordre à l'écran, valeur de edit_tool
# MOD : écran, tracé de 128 x 4 px en deux moitiés de 100 px ; rangées de potards selon la forme d'onde
MX=(20,710);TH=100;KY=540
MODK=[('depth','DEPTH','cop',1),('offset','OFFSET','ivo',1),('phase','PHASE','navy',0)]
EXTRA={4:['WIDTH'],7:[],8:['STEP SIZE'],9:['LENGTH','EVOLVE'],10:['GRAVITY','BOUNCE']}
def rangee(j,w):  # w : forme d'onde à réglages propres, ou None
 L=[(f'mod{j}_{k}',t,c,b) for k,t,c,b in MODK]+[(f'mod{j}_c{i}',t,'navy',0) for i,t in enumerate(EXTRA.get(w,[]))]
 p=92 if w==7 else 518/(5 if len(L)==5 else len(L));return [(k,t,MX[j]+16+p*(i+.5),c,38,b) for i,(k,t,c,b) in enumerate(L)]
MIX=('mod_mix','MIX',640,'ivo',38,1)
# 01 - 08, 09 - 16
TX=lambda i:round(124+i*20.6+i//4*5)
TY=lambda q:18+q*75
TRK=[('auto_shift','SHIFT',1035,'ivo',38,1),('auto_every','EVERY',1177,'ivo',38,0)]
GRV=[('mod_trace1_24','SWING',1035,'navy',38,0),('mod_trace1_25','FILL RATE',1177,'navy',38,0)]   # 1.5.1 : groove propre à la ligne
STA=('edit_row','START',1000,'navy',38,0)
DIALS=sorted({(d[3],d[4],d[5]) for d in BNK+LIN+SEL+rangee(0,10)+[MIX,STA]+TRK+GRV})
def face_png(*q):return 'f'+hashlib.sha256(repr(q).encode()).hexdigest()[:12]+'.png'
def panel_png(*q):return 'p'+hashlib.sha256(repr(q).encode()).hexdigest()[:12]+'.png'
def panel_size(n):c=5 if n==5 else 4;r=-(-n//c);return c,r,48+c*170+(c-1)*12,66+r*56+62
WAVES,RATES,SCALES=[PAR[k]['options'] for k in ('mod0_wave','mod0_rate','choose_sound')];DESTS=[PAR[f'mod{j}_dest']['options'] for j in (0,1)];PLAY=['FWD','REV','PEND1','PEND2','URN'];COUNT=PAR['can_redo']['options']
xml=lambda t:t.replace('&','&amp;').replace('>','&gt;')
LISTES=[(330,50,WAVES,'WAVEFORM'),(120,48,RATES,'RATE'),(250,48,DESTS[0],'DESTINATION'),(250,48,DESTS[1],'DESTINATION'),(188,56,PLAY,'PLAYHEAD'),(126,48,PLAY,'PLAYHEAD'),(320,56,SCALES,'SELECT SCALE')]
FACES=[(w,h,t,o,'b',18,1) for w,h,L,_ in LISTES for t in L for o in (0,1)]+[(170,44,t,o,'e',17,0) for *_,L,_ in LISTES for t in L for o in (0,1)]
FACES+=[(w,h,t,o,f,n,0) for w,h,f,n,T in ((40,56,'g',18,('>',)),(180,50,'y',18,('IMPORT KIT',)),(168,50,'y',18,('COPY PATTERN','PASTE PATTERN','CLEAR PATTERN')),(104,48,'b',18,tuple(t for t,_ in OUTILS)),(140,48,'y',18,('VAR','RDM 8','RAND')),(140,48,'b',18,('VAR','RDM 8')),(140,48,'g',18,('RAND',)),(80,48,'b',18,('A','B')),(160,48,'g',18,('AUTO ROT',)),(160,56,'y',18,('CLEAR STEP',)),
 (150,50,'b',18,('MOD 1','MOD 2','MOD 3','MOD 4')),(100,50,'g',18,('ON','OFF')),(110,48,'g',18,('SYNC',)),(284,48,'g',18,('AUTO ROT',)),(284,52,'y',18,('RESET PHASE',)),(80,56,'b',17,('GATE','HOLD')),(146,56,'g',18,('APPLY',)),(320,54,'b',18,COUNT),(320,56,'y',18,('RESET',)),
 (124,56,'b',18,('',)),(120,48,'b',18,('',)),(160,44,'b',17,('CLOSE','NONE','CANCEL')),(160,44,'g',17,('APPLY','ALTER')),(120,44,'b',18,('A','B')),(260,44,'y',17,('COPY A > B',)),(264,44,'b',17,('LIGHT','MEDIUM','FREE')),(195,44,'g',17,('LENGTH','HITS','ROTATE','DIVISION')),
 (120,44,'y',18,('UP',)),(180,44,'y',18,('USER / SD','DRIVES','PREVIOUS','NEXT'))) for t in T for o in (0,1)]
FACES=sorted(set(FACES));PANELS=sorted({(*panel_size(len(L))[2:],t) for *_,L,t in LISTES}|{(1180,536,'IMPORT KIT'),(916,222,'SELECT LANE'),(900,250,'RDM 8 — generate patterns 01–08'),(860,424,'VARIATIONS')})
