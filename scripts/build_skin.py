"""Generate six native MPC pages for the sixteen-lane sequencer."""
from pathlib import Path
import os,json,zipfile,copy,hashlib,math,shutil,sys,re
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from project_config import FOLDER, SKIN_IDENTIFIER, VERSION
from provenance import inputs,tree,timestamp
B=Path(__file__).resolve().parents[1];P=json.loads((B/'params.json').read_text());I={p['key']:i for i,p in enumerate(P)}
assert max(I.values())<4096, 'Force native parameter handles must fit indices 0..4095'
SKIN_ROOT=B/os.environ.get('PICN_SKIN_OUTPUT','build/skin')
RECEIPT=B/os.environ.get('PICN_SKIN_RECEIPT','build/skin-receipt.json')
OUT=SKIN_ROOT/FOLDER;A=OUT/'Plugin Skins'
if OUT.exists():shutil.rmtree(OUT)
A.mkdir(parents=True)
z=zipfile.ZipFile(B/'reference/skin-base.zip');assert hashlib.sha256((B/'reference/skin-base.zip').read_bytes()).hexdigest()==(B/'reference/skin-base.zip.sha256').read_text().split()[0]
J=json.loads(z.read('Plugin Skins/TUI.json'));D=J['pageData'];D['componentDefinitions']['localComponentDefinitions']=[];defs=D['componentDefinitions']['localComponentDefinitions']
BLUE='#518397'  # 1.3.8 charte : sélecteur sans valeur neutre = liseré bleu.
C={'bg':'#b6c4cf','panel':'#c4d2dd','oled':'#d2dde5','text':'#203745','muted':'#475e6d','red':'#78384e','amber_bg':'#9bb6c3','amber_text':'#203745','amber_edge':'#518397','edge':'#78909f'}

# Voice colors from the piTToresQ palette, in the same lane order as the mockup.
LANE_COLORS=('#b5614b','#c39f4b','#6d7190','#b16483','#8e6299','#859b4d','#ab5856','#9c7198')
def blend_color(a,b,weight):
 return tuple(round(int(a[i:i+2],16)*(1-weight)+int(b[i:i+2],16)*weight) for i in (1,3,5))
def lane_colors(i,selected=False,muted=False,flash=False):
 color=LANE_COLORS[i%8]
 weight=.22 if selected else (.56 if i<8 else .70)
 if flash:weight=min(.85,weight+.20)
 if muted:weight=min(.97,weight+.12)
 return blend_color(color,C['bg'],weight),'#172934' if selected else blend_color(color,'#203745',.24)

VALUE_FONT=16  # Same native font height as the four-bar MOD tempo caption.
PATTERN_VALUE_FONT=30  # Match πToniC rotary values; labels remain Titillium Web Regular 18.
PICKER_FONT=22
CAPTION_FONT=18
BUTTON_FONT=23
READ_ONLY_TEXT='#6b767d'
CORNER_RADIUS=9  # Native 1280px coordinates; artwork only, hit areas unchanged.
def rounded(d,box,fill=None,outline=None,width=1,radius=CORNER_RADIUS):
 d.rounded_rectangle(box,radius=radius,fill=fill,outline=outline,width=width)
@lru_cache(maxsize=64)
def surface_template(w,h,fill,edge,width=1):
 scale=4
 im=Image.new('RGBA',(w*scale,h*scale))
 ImageDraw.Draw(im).rounded_rectangle((scale,scale,(w-1)*scale-1,(h-1)*scale-1),
  radius=CORNER_RADIUS*scale,fill=fill,outline=edge,width=width*scale)
 return im.resize((w,h),Image.Resampling.LANCZOS)

def rounded_surface(w,h,fill,edge,width=1):
 # Share the blank template only: drawing a caption mutates a private surface.
 return surface_template(w,h,fill,edge,width).copy()

def surface_draw(w,h,fill,edge,width=1):
 im=rounded_surface(w,h,fill,edge,width)
 return im,ImageDraw.Draw(im)

def button_ink(d,w,h,caption,ink=None):
 text(d,(w/2,h/2),caption,19 if w<140 or h<=36 else 23,ink,'mm')

DIAL_SIZE=44
def transparent_dial(size=DIAL_SIZE,ink=None):
 ink=ink or C['text']
 fn=f'dial_transparent_{size}_{ink[1:]}.png'
 if not (A/fn).exists():
  im=Image.new('RGBA',(size,size*128))
  d=ImageDraw.Draw(im);center=size//2;radius=round(size*.43);arm=round(size*.345)
  for v in range(128):
   y=v*size+center;angle=math.radians(-135+270*v/127)
   d.ellipse((center-radius,y-radius,center+radius,y+radius),outline=ink,width=2)
   d.line((center,y,center+math.sin(angle)*arm,y-math.cos(angle)*arm),fill=ink,width=3)
  save(fn,im)
 return fn

def dial_face(x,y,ink=None,handle='Data'):
 c=child('Image',dict(version=2,imageType='FilmStrip',colour='0',image=transparent_dial(ink=ink),
                      numFrames=128,handleName=handle,animated=False),x,y,DIAL_SIZE,DIAL_SIZE)
 c['bounds']['acceptsHWFocus']='No'
 return c

def lock_dots(draw,x,y,on_dark=False,radius=2,spacing=7):
 for dx in (0,spacing):
  draw.ellipse((x+dx-radius,y-radius,x+dx+radius,y+radius),
   fill='#172934',outline='#afbdc9' if on_dark else None)
@lru_cache(maxsize=32)
def font(n):return ImageFont.truetype(str(B/'reference/fonts/TitilliumWeb-Regular.ttf'),n)
def text(d,xy,t,n=23,c=None,anchor=None):d.text(xy,t,font=font(n),fill=c or C['text'],anchor=anchor)
def image(w,h,bg=None):im=Image.new('RGB',(w,h),bg or C['bg']);return im,ImageDraw.Draw(im)
def save(name,im):im.save(A/name)
def bounds(x,y,w,h,extra=None):return dict(version=2,acceptsHWFocus='Yes',showWhenDataModelInvalid='Hide',whenVisible='Always',boundsType='Absolute',bounds=f'{x} {y} {w} {h}',additionalInvalidatingHandles=extra or [])
def child(kind,data,x,y,w,h,name='Control'):
 return {'version':2,'componentData':{'version':1,'name':name,'type':kind,'data':data},'handle remapping':{'version':1,'map':[]},'bounds':bounds(x,y,w,h)}
def action(handler):return {'version':2,'onAction':'Mouse Down','handler':handler,'handleName':'Data','additionalData':'','handle remapping':{'version':1,'map':[]}}
def local(name,children,actions=None,focus=False):
 clear={'version':1,'colour':'0','image':''};v=dict(version=4,actions=actions or [],backgroundData=dict(version=1,focussed=clear,unfocussed=clear),ignoreMousePresses=not bool(actions),disableCoarseDataWheel=False,repeats=1,hideQLinkBounds=True,componentsData=children)
 if focus:
  boxes=[list(map(int,c['bounds']['bounds'].split())) for c in children];w=max(x+cw for x,y,cw,ch in boxes);h=max(y+ch for x,y,cw,ch in boxes)
  # Passive transparent focus artwork: retain native focus visibility and actions.
  fn=f'focus_rounded_{w}_{h}.png'
  if not (A/fn).exists():
   im=Image.new('RGBA',(w,h),(0,0,0,0));rounded(ImageDraw.Draw(im),(2,2,w-3,h-3),outline='#172934',width=1);save(fn,im)
  c=art(fn,0,0,w,h);c['componentData']['name']='Focus';c['bounds']['whenVisible']='WhenFocussed';children.append(c)
 defs.append({'key':name,'value':v});return name
def placed(kind,key,x,y,w,h,extra=None,maps=None):
 c=child(kind,dict(version=1,handleName='Data'),x,y,w,h,key);c['handle remapping']['map']=[{'key':'Data','value':f'Parameter {I[key]}'}]+(maps or []);c['bounds']['additionalInvalidatingHandles']=extra or [];return c
def gate(key,val,n):return f'IndexedEnabling/{val}/{8 if key=="dialog" else n}/Parameter {I[key]}'
def art(name,x,y,w,h):
 c=child('Image',dict(version=2,imageType='Regular',colour='0',image=name),x,y,w,h);c['bounds']['acceptsHWFocus']='No';return c
def label(x,y,w,h,n=VALUE_FONT,handle='Data',kind='Value',colour='ff203745',justification='left verticallyCentred'):
 c=child('Label',dict(version=1,textStyle=dict(version=1,font=dict(version=1,name='Titillium Web',style='Regular',height=float(n)),colour=colour,justification=justification,case='Original'),type=kind,handleName=handle),x,y,w,h);c['bounds']['acceptsHWFocus']='No';return c
def readout(key,x,y,w,h,n=VALUE_FONT):
 k=local(f'read_{key}_{x}_{y}',[label(0,0,w,h,n)]);c=placed(k,key,x,y,w,h);c['bounds']['acceptsHWFocus']='No';return c
def button(key,title,x,y,w,h,momentary=True,id=1,count=2,extra=None,tag=None,native_touch=False):
 tag=tag or f'btn_{key}_{x}_{y}_{id}'
 for state in [0,1]:
  im=rounded_surface(w,h,C['amber_bg'] if state else C['panel'],C['amber_edge'] if state else C['edge']);d=ImageDraw.Draw(im);button_ink(d,w,h,title,C['amber_text'] if state else C['text']);save(tag+f'_{state}.png',im)
 if native_touch:
  # A single touch owner, matching the working step-pad triggers. A nested
  # Momentary Button can retain its pressed gesture until focus moves away.
  # The wrapper already sends the trigger's release; artwork follows Data.
  children=[]
  for state in [0,1]:
   c=art(tag+f'_{state}.png',0,0,w,h)
   c['bounds']['additionalInvalidatingHandles']=[gate(key,state,2)]
   children.append(c)
  k=local(tag,children,[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')],focus=True)
 else:
  k=local(tag,[child('Button',dict(version=2,onImage=tag+'_1.png',offImage=tag+'_0.png',buttonId=id,numButtonsInGroup=count,handleName='Data',gestureBehaviour='Momentary' if momentary else 'Instant'),0,0,w,h)],[action('Q-Link'),dict(action('Toggle Switch'),onAction='Enter Pressed')],focus=True)
 if not momentary:
  for element in defs[-1]['value']['componentsData']:
   if element['componentData']['name']=='Focus':element['bounds']['additionalInvalidatingHandles']=[gate(key,id,count)]
 return placed(k,key,x,y,w,h,extra)
def toggle(key,title,x,y,w,h):
 # One native Toggle Switch owns touch/Enter and binds the actual state.
 # No momentary proxy and no child Button that could toggle a second time.
 children=[]
 for current in [0,1]:
  tag=f'toggle_{key}_{x}_{y}_{current}'
  ink=C['amber_text'] if current else C['text']
  mark='#dcdfd8' if title in ('M','MUTE') else '#c8584a' if title in ('S','SOLO') else None
  if mark:
   fill,edge=(mark,mark) if current else ('#374957',mark)
   ink=C['text'] if current else '#ff9c8b' if title in ('S','SOLO') else mark
  elif title in ('>','AUTO ROT'):
   fill,edge=('#a6baad' if current else C['panel'],'#6e8c77')
  else:
   fill,edge=(C['amber_bg'],C['amber_edge']) if current else (C['panel'],C['edge'])
  im,d=surface_draw(w,h,fill,edge,2 if mark or title=='>' else 1)
  caption=('ON' if current else 'OFF') if re.fullmatch(r'mod[01]_on',key) else ('HOLD' if current else 'GATE') if key.endswith('_hold') else 'AUTO ROT · '+('ON' if current else 'OFF') if key=='auto_rotate' else title
  button_ink(d,w,h,caption,ink);save(tag+'.png',im)
  c=art(tag+'.png',0,0,w,h);c['bounds']['additionalInvalidatingHandles']=[gate(key,current,2)];children.append(c)
 actions=[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')]
 return [placed(local(f'toggle_native_{key}_{x}_{y}',children,actions,focus=True),key,x,y,w,h)]
def knob_touch_surface(w,h,orientation='Vertical'):
 fn='knob_touch_surface.png'
 if not (A/fn).exists():save(fn,Image.new('RGBA',(8,8*128)))
 knob=child('Knob',dict(version=5,knobType='FilmStrip',filmStrip=fn,numFrames=127,invert=False,dragOrientation=orientation,handleName='Data'),0,0,w,h)
 knob['bounds']['acceptsHWFocus']='No'
 return knob

def field(key,x,y,w,h,n=VALUE_FONT,amber=False,palette=None,tag=None):
 fill,edge,ink=palette or (C['panel'],C['edge'],C['text'])
 tag=tag or f'field_{key}'
 suffix=f'{w}_{h}_{fill[1:]}_{edge[1:]}'
 fn='field_face_'+suffix+'.png'
 if not (A/fn).exists():save(fn,rounded_surface(w,h,fill,edge))
 parts=[art(fn,0,0,w,h)]
 if amber:
  active=fn.replace('.png','_active.png')
  if not (A/active).exists():save(active,rounded_surface(w,h,C['amber_bg'],C['amber_edge']))
  parts[0]['bounds']['additionalInvalidatingHandles']=[gate(key,0,3)]
  for state in (1,2):
   face=art(active,0,0,w,h);face['bounds']['additionalInvalidatingHandles']=[gate(key,state,3)]
   parts.append(face)
 parts += [label(12,0,w-24,h,n,colour='ff'+ink[1:]),knob_touch_surface(w,h)]
 return placed(local(tag,parts,[action('Q-Link')],focus=True),key,x,y,w,h)
def rand_button(x,y,w,h):
 children=[]
 for armed in [0,1]:
  im,d=surface_draw(w,h,'#a6baad' if armed else C['panel'],'#6e8c77' if armed else C['edge'])
  if armed:
   # Shear the glyph mask to italic without requiring an additional font file.
   mask=Image.new('RGBA',(80,30),(0,0,0,0));md=ImageDraw.Draw(mask)
   text(md,(8,0),'RAND',BUTTON_FONT,'#274636')
   mask=mask.transform(mask.size,Image.Transform.AFFINE,(1,-.18,4,0,1,0),resample=Image.Resampling.BICUBIC)
   im.paste(mask,((w-80)//2,(h-30)//2),mask)
   d.ellipse((w-17,9,w-13,13),fill='#172934')
  else:text(d,(w//2,h//2),'RAND',BUTTON_FONT,C['text'],'mm')
  fn=f'rand_mode{armed}.png';save(fn,im)
  c=art(fn,0,0,w,h);c['bounds']['additionalInvalidatingHandles']=[gate('rand_mode',armed,2)];children.append(c)
 # One Toggle Switch owns the press; wrapper releases the momentary action.
 actions=[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')]
 return placed(local('rand_two_stage',children,actions,focus=True),'randomize',x,y,w,h)
# Native 1280 x 628 content: MPC owns the header and bottom tabs.
im,dr=image(1280,628);save('pattern.png',im)
parts=[art('pattern.png',0,0,1280,628)]
for i in range(16):
 x=20+(i%8)*156;w=148;h=46;tag=f'lane_select_{i}';children=[]
 # Exactly one native selection owner is visible per lane. Explicit Mute
 # overrides activity immediately; Solo exclusions retain the usual artwork.
 for muted,flash in [(0,0),(0,1),(1,0)]:
  for selected in [0,1]:
   bg,edge=lane_colors(i,selected,muted,flash)
   ink='#4e606a' if muted else C['text']
   im,d=surface_draw(w,h,bg,edge,2 if selected else 1)
   button_ink(d,w,h,f'A{i+1:02}',ink);save(tag+f'_m{muted}_f{flash}_{selected}.png',im)
  native=child('Button',dict(version=2,onImage=tag+f'_m{muted}_f{flash}_1.png',offImage=tag+f'_m{muted}_f{flash}_0.png',buttonId=i,numButtonsInGroup=16,handleName='Data',gestureBehaviour='Instant'),0,0,w,h)
  conditions=[gate(f'l{i}_mute',muted,2)]
  if not muted:conditions.append(gate(f'lane_flash{i}',flash,2))
  native['bounds']['acceptsHWFocus']='No';native['bounds']['additionalInvalidatingHandles']=conditions;children.append(native)
 kind=local(tag,children,[action('Q-Link')]);parts.append(placed(kind,'line_select16',x,12+(i//8)*52,w,h))
parts += [button('edit_view','LINE',20,410,148,46,False,0,2),button('edit_view','EDIT',176,410,148,46,False,1,2)]
parts += toggle('sel_mute','MUTE',332,410,148,46)+toggle('sel_solo','SOLO',488,410,148,46)
for control in [button('half','1/2',644,410,70,46,native_touch=True),button('double','x2',722,410,70,46,native_touch=True),button('undo','VAR',800,410,148,46,native_touch=True),button('open_target','RDM 8',956,410,148,46,native_touch=True),rand_button(1112,410,148,46)]:
 control['bounds']['additionalInvalidatingHandles'].append(gate('edit_view',0,2));parts.append(control)
parts += [button('edit_tool','SELECT',800,410,148,46,False,0,2,extra=[gate('edit_view',1,2)]),button('edit_tool','TRIG',956,410,148,46,False,1,2,extra=[gate('edit_view',1,2)]),button('erase_values','CLEAR',1112,410,148,46,extra=[gate('edit_view',1,2)])]
# piToniC card geometry, without an outer scope frame. Captions are cached
# artwork, not host-polled labels; all existing musical handles/actions remain.
CARD_W,CARD_H=304,122
for fn,fill,edge in [('parameter_box.png',C['oled'],C['edge']),('parameter_box_read_only.png','#c4d2dd','#78909f')]:
 save(fn,rounded_surface(CARD_W,CARD_H,fill,edge))
lock_art=Image.new('RGBA',(24,18))
lock_dots(ImageDraw.Draw(lock_art),7,8)
save('step_lock_dots.png',lock_art)
def pattern_caption(title,ink):
 fn='parameter_caption_'+hashlib.sha256((title+ink).encode()).hexdigest()[:14]+'.png'
 if not (A/fn).exists():
  im=Image.new('RGBA',(CARD_W-48,25))
  text(ImageDraw.Draw(im),(im.width/2,im.height/2),title,CAPTION_FONT,'#'+ink[-6:],'mm')
  save(fn,im)
 return art(fn,24,10,CARD_W-48,25)

def pattern_value(ink='ff203745',handle='Data'):
 return label(24,87,CARD_W-48,26,PATTERN_VALUE_FONT,handle=handle,colour=ink,
              justification='horizontallyCentred verticallyCentred')

PATTERN_DIAL_X=(CARD_W-DIAL_SIZE)//2
PATTERN_DIAL_Y=(CARD_H-DIAL_SIZE)//2
for view,keys in [(0,['sel_'+k for k in ['velocity','prob','humanize','gate','steps','hits','rotate','division']]),(1,['sel_velocity','sel_prob','sel_humanize','q3','step_velocity','step_prob','step_ratchet','step_decay'])]:
 for title,y in [('LINE',112),('STEP' if view else 'STEPS',256)]:
  im,d=image(720,18);text(d,(0,0),title,14,READ_ONLY_TEXT if view and y==112 else C['muted']);fn=f'scope_v{view}_{y}.png';save(fn,im);c=art(fn,20,y,720,18);c['bounds']['additionalInvalidatingHandles']=[gate('edit_view',view,2)];parts.append(c)
 titles=['VELOCITY','PROBABILITY','HUMANIZE','GATE','VELOCITY','PROBABILITY','RATCHET','DECAY'] if view else ['VELOCITY','PROBABILITY','HUMANIZE','GATE','LENGTH','HITS','ROTATE','DIVISION']
 for n,key in enumerate(keys):
  x=20+(n%4)*312;y=132+(n//4)*144
  read_only=bool(view and n<3)
  colour='ff'+READ_ONLY_TEXT[1:] if read_only else 'ff203745'
  custom_key=('preview0' if n==3 else f'step_custom{n-4}') if view and n>=3 else None
  dial=dial_face(PATTERN_DIAL_X,PATTERN_DIAL_Y,READ_ONLY_TEXT if read_only else None)
  children=[art('parameter_box_read_only.png' if read_only else 'parameter_box.png',0,0,CARD_W,CARD_H),
            pattern_caption(titles[n],colour),dial,pattern_value(colour)]
  if not read_only:
   touch=knob_touch_surface(58,58)
   touch['bounds']['bounds']=f'{(CARD_W-58)//2} {(CARD_H-58)//2} 58 58'
   children.append(touch)
  if custom_key:
   mark=art('step_lock_dots.png',CARD_W-32,5,24,18)
   mark['bounds']['additionalInvalidatingHandles']=[gate(custom_key,1,5 if custom_key=='preview0' else 2)]
   children.append(mark)
  if read_only:
   for component in children:component['bounds']['acceptsHWFocus']='No'
  kind=local(f'knob_v{view}_{n}',children,None if read_only else [action('Q-Link')],focus=not read_only)
  conditions=[gate('edit_view',view,2)]+([gate('rand_mode',0,2)] if not view else [])
  component=placed(kind,key,x,y,CARD_W,CARD_H,conditions)
  if read_only:component['bounds']['acceptsHWFocus']='No'
  parts.append(component)
  if not view:
   picked=[]
   for chosen in [0,1]:
    im,d=surface_draw(CARD_W,CARD_H,'#a6baad' if chosen else C['oled'],'#6e8c77' if chosen else C['edge'],2 if chosen else 1);fn=f'rand_pick_box{chosen}.png';save(fn,im)
    c=art(fn,0,0,CARD_W,CARD_H);c['bounds']['additionalInvalidatingHandles']=[gate(f'rand_pick{n}',chosen,2)];picked.append(c)
   for chosen in (0,1):
    dial=dial_face(PATTERN_DIAL_X,PATTERN_DIAL_Y,'#274636' if chosen else None,handle='Value')
    dial['bounds']['additionalInvalidatingHandles']=[gate(f'rand_pick{n}',chosen,2)]
    picked.append(dial)
   picked += [pattern_caption(titles[n],'ff203745'),pattern_value(handle='Value')]
   actions=[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')]
   k=local(f'rand_target{n}',picked,actions,focus=True)
   parts.append(placed(k,f'rand_toggle{n}',x,y,CARD_W,CARD_H,[gate('edit_view',0,2),gate('rand_mode',1,2)],maps=[{'key':'Value','value':f'Parameter {I[key]}'}]))
# One colored background per lane, shared across the 32 step controls.
step_lane_backgrounds=[]
for lane in range(16):
 color=LANE_COLORS[lane%8]
 fill=blend_color(color,'#203745',.40 if lane<8 else .31)
 im=rounded_surface(70,54,fill,blend_color(color,'#203745',.60))
 name=f'step_lane_{lane}.png'
 save(name,im)
 backdrop=art(name,0,0,70,54)
 backdrop['bounds']['additionalInvalidatingHandles']=[gate('line_select16',lane,16)]
 step_lane_backgrounds.append(backdrop)
step_backdrop=local('step_lane_backdrop',step_lane_backgrounds)
# Each pad has ONE native touch owner containing its passive state artwork.
# A sibling display above a separate Button can intercept physical touch on MPC.
for i in range(32):
 x=20+(i%16)*78;y=470+(i//16)*64;w=70;h=54
 states=[]
 for state in range(1,16,2):
  background=child(step_backdrop,dict(version=1,handleName='Data'),0,0,w,h)
  background['bounds']['acceptsHWFocus']='No'
  background['bounds']['additionalInvalidatingHandles']=[gate(f'editcell{i}',state,18)]
  states.append(background)
 for state in range(18):
  outside=state>=16;active=not outside and state&1;selected=(not outside and state&2) or state==17;head=not outside and state&4;custom=not outside and state&8
  bg=C['panel'];ink='#ffffff' if active else '#526774' if outside else C['text']
  if active:
   im=Image.new('RGBA',(w,h))
   d=ImageDraw.Draw(im)
   if selected:rounded(d,(1,1,w-2,h-2),outline=C['text'],width=2)
  else:
   im,d=surface_draw(w,h,bg,'#172934' if selected else C['edge'],2 if selected else 1)
  if head:
   rounded(d,(3,3,w-4,h-4),outline='#d2dde5' if active else C['text'],width=2,radius=7)
   if active:rounded(d,(5,5,w-6,h-6),outline=C['text'],width=2,radius=6)
  if custom:lock_dots(d,w-22,12,bool(active))
  text(d,(w//2,h//2),f'{i+1:02}',24,ink,'mm');fn=f'step{i}_state{state}.png';save(fn,im)
  c=art(fn,0,0,w,h);c['bounds']['additionalInvalidatingHandles']=[gate(f'editcell{i}',state,18)];
  states.append(c)
 # Native action, as for the working M/S switches: no overlaid sibling and
 # no nested Button that could consume the touch or fire the action twice.
 actions=[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')]
 k=local(f'pad_touch{i}',states,actions)
 c=placed(k,f'step_press{i}',x,y,w,h);parts.append(c)

# TRACKS: one passive 128-frame tile per step, shared across all 512 cells.
# Frames retain exactly the previous static tile pixels and MIDI state indices.
tiny_kinds=[]
for i in range(8):
 tiny_tiles=[]
 tiny_atlas=Image.new('RGBA',(12,42*128))
 for state in range(9):
  # Miniature PATTERN tiles: preserve all nine existing state values and geometry.
  # Playback outlines the tile without hiding its note/custom colour.
  outside=state==8
  active=not outside and bool(state&1)
  custom=not outside and bool(state&4)
  head=not outside and bool(state&2)
  bg=C['bg'] if outside else LANE_COLORS[i] if active else C['panel']
  edge='#a3b2bd' if outside else LANE_COLORS[i] if active else C['edge']
  im=Image.new('RGBA',(12,42));dr=ImageDraw.Draw(im)
  rounded(dr,(1,1,10,40),fill=bg,outline=edge,radius=2)
  if custom:lock_dots(dr,5,7,radius=0,spacing=2)
  if head:rounded(dr,(0,0,11,41),outline=C['text'],radius=3)
  tiny_tiles.append(im)
 # Native numFrames is the frame COUNT here, not the last frame index.
 # Plateaus also tolerate floor/nearest rounding of normalized MIDI states.
 for frame in range(128):tiny_atlas.paste(tiny_tiles[round(frame*8/127)],(0,frame*42))
 save(f'track_states_{i}_128.png',tiny_atlas)
 tiny=child('Knob',dict(version=5,knobType='FilmStrip',filmStrip=f'track_states_{i}_128.png',numFrames=128,invert=False,dragOrientation='Horizontal',handleName='Data'),0,0,12,42)
 tiny['bounds']['acceptsHWFocus']='No'
 tiny_kinds.append(local(f'track_preview_tile_{i}',[tiny]))
def track_static_field(key,x,y,w,h,n=VALUE_FONT):
 # Q-Link owns editing; the identical 128 background frames carried no value.
 fn=f'track_field_{w}_{h}.png'
 if not (A/fn).exists():
  im,d=surface_draw(w,h,C['panel'],C['edge']);save(fn,im)
 kind=local(f'track_field_{key}',[art(fn,0,0,w,h),label(12,0,w-24,h,n)],[action('Q-Link')],focus=True)
 return placed(kind,key,x,y,w,h)
def track_mode_picker():
 fn='track_mode_pick.png';im,d=surface_draw(360,48,C['panel'],BLUE);save(fn,im)
 kind=local('track_mode_picker',[art(fn,0,0,360,48),label(12,0,336,48,PICKER_FONT,handle='Caption')],[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')],focus=True)
 return placed(kind,'open_bank',880,116,360,48,maps=[{'key':'Caption','value':f"Parameter {I['play_mode']}"}])
track_pages=[]
for start in [0,8]:
 im,dr=image(1280,628)
 for title,x,y in [('PLAYHEAD',880,86),('SHIFT / STEPS',880,260),('EVERY / CYCLES',1070,260),('SHIFT',880,340),('CYCLE',1070,340)]:text(dr,(x,y),title,CAPTION_FONT,C['muted'])
 fn=f'tracks_{start}.png';save(fn,im);tracks=[art(fn,0,0,1280,628)]
 for row in range(8):
  i=start+row;y=88+row*58
  selection=button(f'edit_line{i}',f'A{i+1:02}',20,y,70,42,native_touch=True)
  # Repaint the two existing assets without changing the selection trigger.
  for state in (0,1):
   fill,edge=lane_colors(i,bool(state))
   im,d=surface_draw(70,42,fill,edge,2 if state else 1)
   button_ink(d,70,42,f'A{i+1:02}')
   save(f'btn_edit_line{i}_20_{y}_1_{state}.png',im)
  # Selection follows the same native lane gate.
  for state,c in enumerate(defs[-1]['value']['componentsData'][:2]):
   c['bounds']['additionalInvalidatingHandles']=[gate(f'line_on{i}',state,2)]
  tracks.append(selection)
  for j in range(32):
   c=placed(tiny_kinds[i%8],f'trackcell{i}_{j}',154+j*15,y,12,42);c['bounds']['acceptsHWFocus']='No';tracks.append(c)
  tracks += toggle(f'l{i}_mute','M',697,y,62,42)+toggle(f'l{i}_solo','S',775,y,62,42)
 tracks += [track_mode_picker(),*toggle('auto_rotate','AUTO ROT',880,190,360,46),track_static_field('auto_shift',880,292,168,48,PICKER_FONT),track_static_field('auto_every',1070,292,170,48,PICKER_FONT),readout('phase_offset',880,362,168,38,VALUE_FONT),readout('phase_cycle',1070,362,170,38,VALUE_FONT),button('reset_phase','RESET PHASE',880,430,360,48)]
 for key,x,title in [('phase_offset',880,'SHIFT'),('phase_cycle',1070,'CYCLE')]:
  item=next(c for c in tracks if c['componentData']['name']==key)
  width=math.ceil(font(CAPTION_FONT).getlength(title))
  item['bounds']['bounds']=f'{x} 362 {width} 38'
  definition=next(d['value'] for d in defs if d['key']==item['componentData']['type'])
  lab=definition['componentsData'][0]
  lab['bounds']['bounds']=f'0 0 {width} 38'
  lab['componentData']['data']['textStyle']['justification']='horizontallyCentred verticallyCentred'
 track_pages.append(tracks)
# CONFIG: sixteen fixed pad labels, one unified note field per lane.
im,dr=image(1280,628);save('config.png',im)
config=[art('config.png',0,0,1280,628)]
# Identical native font and label height to PATTERN parameter names.
# Reuse existing read-only label handles; preserve all parameter indices.
for i in range(16):
 y=32+i*36
 im,d=image(100,32);d.rounded_rectangle((0,3,3,28),radius=1,fill=LANE_COLORS[i%8]);text(d,(11,16),f'A{i+1:02}',22,anchor='lm');fn=f'config_pad{i}.png';save(fn,im);config.append(art(fn,20,y,100,32))
 config+=toggle(f'l{i}_hold','',145,y,290,32)
 config.append(field(f'l{i}_dnote',510,y,208,32,PICKER_FONT))
# CONFIG placement follows the user reference download.png (28 October 2026).
# Coordinates exclude MPC's 111px native header.
for title,x,y in [('SCALES',875,86),('START',875,186)]:
 im,d=image(360,28);text(d,(0,0),title,CAPTION_FONT,C['muted']);fn='config_'+title.lower()+'.png';save(fn,im);config.append(art(fn,x,y,360,28))
# All pending colours follow a read-only 2-bit handle; no animation or polling.
for pending in range(4):
 for key,x,y,w,h in [('choose_bank',875,116,360,46),('edit_row',875,216,174,46),('apply_mapping',1061,216,174,46)]:
  green=bool(pending & (1 if key=='choose_bank' else 2)) if key!='apply_mapping' else bool(pending)
  fill='#a6baad' if green else C['panel'];edge='#6e8c77' if green else C['edge'];ink='#274636' if green else C['text']
  tag=f'config_pending_{key}_{pending}'
  if key=='edit_row':
   c=field(key,x,y,w,h,PICKER_FONT,palette=(fill,edge,ink),tag=tag)
  else:
   im,d=surface_draw(w,h,fill,edge)
   if key=='apply_mapping':
    button_ink(d,w,h,'APPLY',ink)
    if green:d.ellipse((w-17,9,w-13,13),fill='#172934')
   fn=tag+'.png';save(fn,im);children=[art(fn,0,0,w,h)];maps=[]
   if key=='choose_bank':
    children.append(label(12,0,w-24,h,PICKER_FONT,handle='Caption',colour='ff'+ink[1:]));maps=[{'key':'Caption','value':f"Parameter {I['choose_sound']}"}]
   kind=local(tag,children,[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')],focus=True);c=placed(kind,key,x,y,w,h,maps=maps)
  c['bounds']['additionalInvalidatingHandles']=[gate('choose_target',pending,4)];config.append(c)
config.append(button('open_mapping','RESET',875,302,360,46,native_touch=True))
# COUNT-IN is an explicit match to MPC; never guessed from stopped PPQ.
im,d=image(360,28);text(d,(0,0),'COUNT-IN',CAPTION_FONT,C['muted']);save('config_countin.png',im);config.append(art('config_countin.png',875,382,360,28))
config.append(field('can_redo',875,412,360,46,PICKER_FONT,amber=True))
# Compact panel contract: only controls INSIDE these panels are 36px high.
PANEL_H=36;panel_layouts=[]
def anchor_control(page,key):
 return next(c for c in page if any(m['key']=='Data' and m['value']==f'Parameter {I[key]}' for m in c['handle remapping']['map']))
def compact_base(page,dialog,title,w,h,opener,caption=None,static=None,context=None,center_title=False):
 x=(1280-w)//2;y=(628-h)//2;cond=[gate('dialog',dialog,8)]+(context or [])
 fn='compact_scrim.png'
 if not (A/fn).exists():save(fn,Image.new('RGBA',(1280,628),(4,7,13,155)))
 blocker=local(f'compact_blocker_{dialog}_{len(defs)}',[art(fn,0,0,1280,628)],[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')])
 cs=[placed(blocker,'close',0,0,1280,628)]
 source=anchor_control(page,opener);xx,yy,ww,hh=map(int,source['bounds']['bounds'].split())
 # Keep the yellow opener visible when a compact placement allows it.
 if x<xx+ww and x+w>xx and y<yy+hh and y+h>yy:
  if yy-h-12>=0:y=yy-h-12
  elif yy+hh+12+h<=628:y=yy+hh+12
  elif xx-w-12>=0:x=xx-w-12
  elif xx+ww+12+w<=1280:x=xx+ww+12
 im,d=surface_draw(ww,hh,C['amber_bg'],C['amber_edge'])
 if static:button_ink(d,ww,hh,static,C['amber_text'])
 fn=f'compact_opener_{dialog}_{len(defs)}.png';save(fn,im);children=[art(fn,0,0,ww,hh)]
 if caption:
  v=label(12,0,ww-24,hh,PICKER_FONT,colour='ff'+C['amber_text'][1:],justification='horizontallyCentred verticallyCentred');children.append(v)
 kind=local(f'compact_raised_{dialog}_{len(defs)}',children);c=placed(kind,caption or 'dialog',xx,yy,ww,hh);c['bounds']['acceptsHWFocus']='No';cs.append(c)
 im,d=surface_draw(w,h,C['oled'],C['edge']);text(d,(w/2,32 if title=='VARIATIONS' else 42) if center_title else (24,16),title,24 if center_title else 22,anchor='mm' if center_title else None);fn=f'compact_panel_{dialog}_{len(defs)}.png';save(fn,im)
 surface=local(f'compact_surface_{dialog}_{len(defs)}',[art(fn,0,0,w,h)],[action('Q-Link')]);cs.append(placed(surface,'close',x,y,w,h))
 panel_layouts.append(dict(dialog=dialog,title=title,panel=[x,y,w,h],opener_key=opener,opener_bounds=[xx,yy,ww,hh],conditions=cond))
 return cs,x,y,cond
def finish_panel(page,cs,cond):
 for c in cs:c['bounds']['additionalInvalidatingHandles'].extend(cond);page.append(c)
def selection_panel(page,dialog,title,options,key,count,opener,caption=None,context=None,start_id=0,none=False,tag='choice'):
 cols=4 if len(options)>=10 else 3 if len(options)>=5 else min(2,len(options));rows=math.ceil(len(options)/cols)
 bw=max(110,math.ceil(max(font(21).getlength(t) for t in options))+32);w=max(420,48+cols*bw+(cols-1)*12);bw=(w-48-(cols-1)*12)//cols
 footer=70+rows*36+(rows-1)*12+22;h=footer+60
 cs,x,y,cond=compact_base(page,dialog,title,w,h,opener,caption,context=context)
 for i,title in enumerate(options):cs.append(button(key,title,x+24+(i%cols)*(bw+12),y+70+(i//cols)*48,bw,36,False,i+start_id,count,tag=f'compact_{tag}_{i}'))
 if none:cs.append(button('apply_rhythm','NONE',x+24,y+footer,160,36,native_touch=True));cx=x+w-184
 else:cx=x+(w-160)//2
 cs.append(button('close','CLOSE',cx,y+footer,160,36,native_touch=True));finish_panel(page,cs,cond)
# E01 MOD panel. All fields retain one native touch/focus owner.
# Activity indicators are passive and cannot intercept a lane press.
mod_parts=[art('pattern.png',0,0,1280,628)]
for container in [parts]:
 for i in range(16):
  for muted,flash in [(0,0),(0,1),(1,0)]:
   for selected in [0,1]:
    ink=('#5d4150' if selected else '#4e606a') if muted else '#3d6c85' if flash else C['red'] if selected else C['text']
    im=Image.new('RGBA',(8,8),(0,0,0,0));ImageDraw.Draw(im).ellipse((2,2,5,5),fill=ink);fn=f'mod_dot_{muted}_{flash}_{selected}.png';save(fn,im)
    c=art(fn,20+(i%8)*156+132,12+(i//8)*52+8,8,8)
    conditions=[gate(f'mod_indicator{i}',1,2),gate(f'line_on{i}',selected,2),gate(f'l{i}_mute',muted,2)]
    if not muted:conditions.append(gate(f'lane_flash{i}',flash,2))
    c['bounds']['additionalInvalidatingHandles']=conditions;container.append(c)
# Four slot selectors; one native touch owner per button. Selection artwork
# follows mod_slot, not the transient trigger, so repeated taps remain reliable.
for i in range(4):
 x=20+i*244;children=[]
 for selected in [0,1]:
  im,d=surface_draw(232,48,'#a6a8bd' if selected else C['panel'],'#172934' if selected else C['edge'],2 if selected else 1);button_ink(d,232,48,f'MOD {i+1}',C['red'] if selected else C['text']);fn=f'mod_slot_{i}_{selected}.png';save(fn,im);c=art(fn,0,0,232,48);c['bounds']['additionalInvalidatingHandles']=[gate('mod_slot',i,4)] if selected else [];children.append(c)
 # Use one of four visible-state owners, with explicit exclusion gates.
 children[0]['bounds']['additionalInvalidatingHandles']=[]
 children[0]['bounds']['whenVisible']='Always'
 # Draw normal artwork then selected artwork on top; both passive.
 kind=local(f'mod_choose_native{i}',children,[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')],focus=True)
 mod_parts.append(placed(kind,f'mod_choose{i}',x,20,232,48))
# The pad assignment uses the color of the selected lane.
children=[]
for assigned in range(17):
 fill,edge=lane_colors(assigned-1,True) if assigned else (C['panel'],C['edge'])
 im,d=surface_draw(260,48,fill,edge);button_ink(d,260,48,f'A{assigned:02}' if assigned else 'NONE');fn=f'mod_pad_{assigned}.png';save(fn,im);c=art(fn,0,0,260,48);c['bounds']['additionalInvalidatingHandles']=[gate('mod_pad',assigned,17)];children.append(c)
kind=local('mod_pad_open',children,[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')],focus=True);mod_parts.append(placed(kind,'open_rhythm',1000,20,260,48))
im,dr=image(1280,550);dr.line((640,8,640,152),fill=C['edge']);dr.line((640,332,640,470),fill=C['edge']);save('mod_panel.png',im);mod_parts.append(art('mod_panel.png',0,78,1280,550))
def mod_slider(key,x,y,w=180,h=58):
 rail_h=22
 fn=f'mod_rail_{w}.png'
 if not (A/fn).exists():
  im=Image.new('RGBA',(w,rail_h*128));d=ImageDraw.Draw(im)
  for v in range(128):
   yy=v*rail_h
   d.rounded_rectangle((4,yy+11,w-5,yy+17),radius=3,fill='#9aaeb9')
   xx=7+int(v*(w-15)/127)
   d.line((7,yy+14,xx,yy+14),fill=BLUE,width=5);d.ellipse((xx-5,yy+8,xx+5,yy+20),fill=BLUE)
  save(fn,im)
 rail=child('Image',dict(version=2,imageType='FilmStrip',colour='0',image=fn,numFrames=128,handleName='Data',animated=False),0,0,w,rail_h)
 rail['bounds']['acceptsHWFocus']='No'
 value=label(8,20,w-16,h-20,20,justification='horizontallyCentred verticallyCentred')
 name=f'slider_{key}_{w}_{h}'
 if not any(row['key']==name for row in defs):
  local(name,[rail,value,knob_touch_surface(w,h,'Horizontal')],[action('Q-Link')],focus=True)
 return placed(name,key,x,y,w,h)
def mod_picker(key,pick,x,y,w,h,n=PICKER_FONT):
 fn=f'mod_pick_{pick}.png';im,d=surface_draw(w,h,C['panel'],C['edge'] if pick%4==3 else BLUE);save(fn,im)
 children=[art(fn,0,0,w,h)]
 if pick%4==3:
  amber_fn=f'mod_pick_amber_{pick}.png';im,d=surface_draw(w,h,C['amber_bg'],C['amber_edge']);save(amber_fn,im)
  for dest in range(1,8):
   c=art(amber_fn,0,0,w,h);c['bounds']['additionalInvalidatingHandles']=[gate(key,dest,11)];children.append(c)
  active_fn=f'mod_pick_chain_{pick}.png';im,d=surface_draw(w,h,'#c2b9cb','#7e618a');save(active_fn,im)
  for dest in [8,9,10]:
   c=art(active_fn,0,0,w,h);c['bounds']['additionalInvalidatingHandles']=[gate(key,dest,11)];children.append(c)
 children.append(label(14,0,w-28,h,n,handle='Caption'))
 kind=local(f'mod_pick_touch_{pick}',children,[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')],focus=True)
 return placed(kind,f'open_sound{pick}',x,y,w,h,maps=[{'key':'Caption','value':f'Parameter {I[key]}'}])
# Two plot heights, each shared by both oscillators. Keep the existing
# endpoint encoding and render only the trace in narrow transparent strips.
MOD_PLOT_Y=180
MOD_EXTRA_SHIFT=54
MOD_GRAPH_HEIGHTS=(210,148)
MOD_PLOT_LEVELS=24
MOD_PLOT_FRAMES=3*MOD_PLOT_LEVELS**2

def trace_pixel(value,trace_h):
 return trace_h/2-value*(trace_h/2-7)

def save_mod_art(height):
 trace_h=height-28
 plot=rounded_surface(560,height,C['oled'],C['edge'])
 d=ImageDraw.Draw(plot)
 for line in range(5):
  y=22+round((trace_h-1)*line/4)
  d.line((24,y,535,y),fill=C['edge'] if line==2 else '#a9bdca')
 for gx in (128,256,384):
  for gy in range(22,22+trace_h,8):
   d.line((24+gx,gy,24+gx,min(gy+3,22+trace_h-1)),fill='#8196a3')
 save(f'mod_plot_{height}.png',plot)
 width,scale=4,4
 atlas=Image.new('RGBA',(width,trace_h*MOD_PLOT_FRAMES))
 for style in range(3):
  for pair in range(MOD_PLOT_LEVELS**2):
   a,b=divmod(pair,MOD_PLOT_LEVELS)
   ya,yb=(round(trace_pixel(v/(MOD_PLOT_LEVELS-1)*2-1,trace_h)*scale) for v in (a,b))
   tile=Image.new('RGBA',(width*scale,trace_h*scale))
   d=ImageDraw.Draw(tile)
   if style==2:d.rectangle((0,min(ya,yb),width*scale-1,max(ya,yb)),fill='#6c8c91')
   elif style==1:d.line((0,ya,width*scale-1,ya,width*scale-1,yb),fill='#3d6c85',width=2*scale)
   else:d.line((0,ya,width*scale,yb),fill='#3d6c85',width=2*scale)
   atlas.paste(tile.resize((width,trace_h),Image.Resampling.LANCZOS),(0,(style*MOD_PLOT_LEVELS**2+pair)*trace_h))
 save(f'mod_segment_{height}.png',atlas)
 threshold=Image.new('RGBA',(17,trace_h*201));d=ImageDraw.Draw(threshold)
 for v in range(201):
  yy=v*trace_h+round(trace_pixel((v-100)/100,trace_h))
  d.line((0,yy,6,yy),fill=C['amber_text'],width=2)
  d.line((11,yy,16,yy),fill=C['amber_text'],width=2)
 save(f'mod_threshold_{height}.png',threshold)

for height in MOD_GRAPH_HEIGHTS:save_mod_art(height)

def mod_graph_widgets(height):
 trace_h=height-28
 segment=child('Knob',dict(version=5,knobType='FilmStrip',
       filmStrip=f'mod_segment_{height}.png',numFrames=MOD_PLOT_FRAMES-1,
       invert=False,dragOrientation='Horizontal',handleName='Data'),0,0,4,trace_h)
 segment['bounds']['acceptsHWFocus']='No'
 trace=local(f'mod_trace_{height}',[segment])
 threshold=[]
 for k in range(31):
  line=child('Knob',dict(version=5,knobType='FilmStrip',filmStrip=f'mod_threshold_{height}.png',
             numFrames=200,invert=False,dragOrientation='Horizontal',handleName='Data'),k*17,0,17,trace_h)
  line['bounds']['acceptsHWFocus']='No'
  threshold.append(line)
 return trace,local(f'mod_threshold_overlay_{height}',threshold)

MOD_GRAPH_WIDGETS={height:mod_graph_widgets(height) for height in MOD_GRAPH_HEIGHTS}

def mod_graph(j,height):
 trace_h=height-28
 trace,threshold=MOD_GRAPH_WIDGETS[height]
 graph=[art(f'mod_plot_{height}.png',0,0,560,height)]
 for k in range(128):
  c=placed(trace,f'g{j*4+k//32}_{k%32}',24+k*4,22,4,trace_h)
  c['bounds']['acceptsHWFocus']='No';graph.append(c)
 c=placed(threshold,f'mod{j}_threshold',16,22,527,trace_h,[gate(f'mod{j}_dest',7,11)])
 c['bounds']['acceptsHWFocus']='No';graph.append(c)
 return local(f'mod_graph{j}_{height}',graph)

def mod_dial(key,title,x,y):
 w,h=180,91
 fn=f'mod_dial_{title.lower()}.png'
 if not (A/fn).exists():
  im,d=surface_draw(w,h,C['oled'],C['edge'])
  text(d,(w/2,15),title,16,anchor='mm');save(fn,im)
 children=[art(fn,0,0,w,h),dial_face((w-DIAL_SIZE)//2,24),
           label(8,64,w-16,26,22,justification='horizontallyCentred verticallyCentred'),
           knob_touch_surface(w,h)]
 return placed(local(f'mod_dial_{key}',children,[action('Q-Link')],focus=True),key,x,y,w,h)
for j,x in [(0,20),(1,700)]:
 im,d=image(560,46);text(d,(8,23),f'LFO {j+1}',24,anchor='lm');save(f'mod_header{j}.png',im);mod_parts.append(art(f'mod_header{j}.png',x,75,560,46));mod_parts+=toggle(f'mod{j}_on','ON',x+90,75,96,46)
 mod_parts.append(mod_picker(f'mod{j}_wave',j*4,x+200,75,360,46))
 layout_key=f'mod_trace0_{27+j}'
 for compact,height in enumerate(MOD_GRAPH_HEIGHTS):
  graph=placed(mod_graph(j,height),layout_key,x,MOD_PLOT_Y,560,height,[gate(layout_key,compact,2)])
  graph['bounds']['acceptsHWFocus']='No';mod_parts.append(graph)
 mod_parts.append(readout('mod_tempo',x+325,MOD_PLOT_Y,219,22,16))
 mod_parts.append(mod_picker(f'mod{j}_sync',j*4+1,x,342+MOD_EXTRA_SHIFT,180,44));rate=mod_picker(f'mod{j}_rate',j*4+2,x+196,342+MOD_EXTRA_SHIFT,364,44);rate['bounds']['additionalInvalidatingHandles']=[gate(f'mod{j}_sync',1,2)];mod_parts.append(rate)
 hz=mod_slider(f'mod{j}_hz',x+196,342+MOD_EXTRA_SHIFT,364,44);hz['bounds']['additionalInvalidatingHandles']=[gate(f'mod{j}_sync',0,2)];mod_parts.append(hz)
 for k,(key,title) in enumerate([('depth','DEPTH'),('offset','OFFSET'),('phase','PHASE')]):
  mod_parts.append(mod_dial(f'mod{j}_{key}',title,x+k*190,459))
 im,d=image(560,22);text(d,(0,0),'DESTINATION',18,C['muted']);fn=f'mod_destination{j}.png';save(fn,im)
 mod_parts += [art(fn,x,558,560,22),mod_picker(f'mod{j}_dest',j*4+3,x,585,560,40)]
 threshold=mod_slider(f'mod{j}_threshold',x+196,628,180,48);threshold['bounds']['additionalInvalidatingHandles']=[gate(f'mod{j}_dest',7,11)];mod_parts.append(threshold)
 im,d=image(180,30);text(d,(0,4),'THRESHOLD',18,C['muted']);fn=f'mod_threshold{j}.png';save(fn,im)
 c=art(fn,x,632,180,30);c['bounds']['additionalInvalidatingHandles']=[gate(f'mod{j}_dest',7,11)];mod_parts.append(c)
 # Eight vertical faders replace the unintelligible numeric point buttons.
 fn='mod_curve_fader.png'
 if not (A/fn).exists():
  im=Image.new('RGB',(66,40*128),C['oled']);d=ImageDraw.Draw(im)
  for v in range(128):
   yy=v*40;d.line((18,yy+3,18,yy+35),fill='#78909f',width=3);y=yy+35-round(v*32/127);d.rounded_rectangle((9,y-2,27,y+2),radius=2,fill=C['amber_text'])
  save(fn,im)
 for k in range(8):
  children=[child('Knob',dict(version=5,knobType='FilmStrip',filmStrip=fn,numFrames=127,invert=False,dragOrientation='Vertical',handleName='Data'),0,0,66,40),label(30,7,35,25,VALUE_FONT)]
  kind=local(f'free_point_slider{j}_{k}',children,[action('Q-Link')],focus=True);c=placed(kind,f'mod{j}_c{k}',x+k*70,282+MOD_EXTRA_SHIFT,66,40,[gate(f'mod{j}_wave',7,11)]);mod_parts.append(c)
# Small MIX dial, passive value only; no second slider or animated meter.
# Shape-specific controls reuse contextual curve handles; FREE CURVE points
# remain separately stored. No new parameter indices or animated readouts.
for j,x in [(0,20),(1,700)]:
 for wave,names in [(4,['WIDTH']),(8,['STEP SIZE']),(9,['LENGTH','EVOLVE']),(10,['GRAVITY','BOUNCE'])]:
  for k,title in enumerate(names):
   xx=x+k*280;im,d=image(260,22);text(d,(0,0),title,16,C['muted']);fn=f'mod_extra_{j}_{wave}_{k}.png';save(fn,im)
   for c in [art(fn,xx,282+MOD_EXTRA_SHIFT,260,22),mod_slider(f'mod{j}_c{k}',xx,306+MOD_EXTRA_SHIFT,260,44)]:
    c['bounds']['additionalInvalidatingHandles']=[gate(f'mod{j}_wave',wave,11)];mod_parts.append(c)
# Move rate fields below contextual controls, retaining the static graph and
# THRESHOLD. Standard forms use the same layout to avoid moving touch targets.
for c in mod_parts:
 rect=list(map(int,c['bounds']['bounds'].split()))
 if rect[1]==342+MOD_EXTRA_SHIFT:rect[1]=352+MOD_EXTRA_SHIFT;c['bounds']['bounds']=' '.join(map(str,rect))
# Passive small round marker on a parameter receiving the other LFO.
for j,x in [(0,20),(1,700)]:
 for dest,xx,yy in [(8,x+540,358+MOD_EXTRA_SHIFT),(9,x+166,464),(10,x+356,464)]:
  im=Image.new('RGBA',(8,8),(0,0,0,0));ImageDraw.Draw(im).ellipse((2,2,5,5),fill=C['text']);fn=f'mod_chain_dot_{j}_{dest}.png';save(fn,im)
  c=art(fn,xx,yy,8,8);c['bounds']['additionalInvalidatingHandles']=[gate(f'mod{1-j}_on',1,2),gate(f'mod{1-j}_dest',dest,11)];mod_parts.append(c)
im,d=image(72,28);text(d,(36,14),'MIX',20,anchor='mm');save('mod_mix_title.png',im);mod_parts.append(art('mod_mix_title.png',604,298,72,28))
mix_touch=knob_touch_surface(58,58)
kind=local('mod_mix_dial',[dial_face(7,7),mix_touch],[action('Q-Link')],focus=True)
mod_parts += [placed(kind,'mod_mix',611,330,58,58),readout('mod_mix',616,396,48,28,VALUE_FONT)]
defs[-1]['value']['componentsData'][0]['componentData']['data']['textStyle']['justification']='horizontallyCentred verticallyCentred'
# One header row saves 50 native pixels on both sides. Move every lower
# control together, preserving spacing, hit regions, centre line and MIX axis.
for c in mod_parts:
 rect=list(map(int,c['bounds']['bounds'].split()))
 if rect[1]>=130:rect[1]-=50;c['bounds']['bounds']=' '.join(map(str,rect))
# Native dialog and selection action indices are preserved exactly.
selection_panel(mod_parts,6,'SELECT PAD',[f'A{i+1:02}' for i in range(16)],'mod_pad',17,'open_rhythm','mod_pad',start_id=1,none=True,tag='pad')
scale_names=next(p['options'] for p in P if p['key']=='choose_sound')
selection_panel(config,5,'SELECT SCALE',scale_names,'choose_sound',16,'choose_bank','choose_sound',tag='scale')
cs,x,y,cond=compact_base(parts,4,'RDM 8 — generate patterns 01–08',940,240,'open_target',static='RDM 8',center_title=True)
im,d=image(892,90,C['oled']);text(d,(446,0),'Notes and MUTE stay. Lanes 09–16 are unchanged.',22,anchor='mt');text(d,(446,36),'01–08: LINE, step edits, A/B, HOLD, play modes and assigned MOD reset.',20,C['muted'],'mt');save('compact_rdm8_message.png',im);cs.append(art('compact_rdm8_message.png',x+24,y+84,892,80))
cs += [button('apply_rhythm','APPLY',x+270,y+180,180,36,native_touch=True),button('close','CANCEL',x+490,y+180,180,36,native_touch=True)];finish_panel(parts,cs,cond)
variation_layer,x,y,cond=compact_base(parts,7,'VARIATIONS',860,396,'undo',static='VAR',center_title=True)
variation_layer += [button('redo','A',x+24,y+56,120,36,False,0,2),button('redo','B',x+156,y+56,120,36,False,1,2),button('erase_values','COPY A → B',x+476,y+56,360,36,native_touch=True)]
variation_step_left=x+(860-(15*48+40))//2
for i in range(32):
 tiles=[Image.open(A/f'step{i}_state{state}.png').resize((40,32),Image.Resampling.LANCZOS) for state in range(18)]
 atlas=Image.new('RGBA',(40,32*128))
 for frame in range(128):
  state=round(frame*17/127);tile=tiles[state].convert('RGBA')
  if state<16 and state&1:
   face=rounded_surface(40,32,'#597084',C['edge'])
   face.alpha_composite(tile);tile=face
  atlas.paste(tile,(0,frame*32))
 fn=f'variation_step_atlas{i}.png';save(fn,atlas)
 knob=child('Knob',dict(version=5,knobType='FilmStrip',filmStrip=fn,numFrames=128,invert=False,dragOrientation='Vertical',handleName='Data'),0,0,40,32)
 knob['bounds']['acceptsHWFocus']='No';kind=local(f'variation_preview{i}',[knob]);c=placed(kind,f'editcell{i}',variation_step_left+(i%16)*48,y+110+(i//16)*44,40,32);c['bounds']['acceptsHWFocus']='No';variation_layer.append(c)
for strength,title in enumerate(['LIGHT','MEDIUM','FREE']):variation_layer.append(button('rhythm_choice',title,x+24+strength*274,y+200,264,36,False,strength,3))
for i,title in enumerate(['LENGTH','HITS','ROTATE','DIVISION']):
 for selected in [0,1]:
  tag=f'compact_var_field{i}_{selected}';c=button(f'rand_toggle{i+4}',title,x+24+i*206,y+248,194,36,native_touch=True,tag=tag)
  if selected:
   for state in [0,1]:
    im,d=surface_draw(194,36,C['amber_bg'],C['amber_edge']);button_ink(d,194,36,title,C['amber_text']);save(tag+f'_{state}.png',im)
  c['bounds']['additionalInvalidatingHandles']=[gate(f'rand_pick{i+4}',selected,2)];variation_layer.append(c)
variation_layer += [readout('can_undo',x+24,y+296,812,28,PICKER_FONT),button('reset_phase','ALTER',x+616,y+336,220,36,native_touch=True),button('close','CLOSE',x+24,y+336,220,36,native_touch=True)]
finish_panel(parts,variation_layer,cond)
for value,title in [(0,'A'),(1,'B')]:
 im,d=image(32,18);text(d,(0,0),title,14,C['amber_text']);fn=f'line_bank{value}.png';save(fn,im);c=art(fn,70,112,32,18);c['bounds']['additionalInvalidatingHandles']=[gate('redo',value,2),gate('edit_view',0,2)];parts.append(c)
mod_lists=[[next(p['options'] for p in P if p['key']==f'mod{j}_'+name) for name in ['wave','sync','rate','dest']] for j in range(2)]
for pick in range(8):
 caption=f'mod{pick//4}_'+['wave','sync','rate','dest'][pick%4]
 selection_panel(mod_parts,2,['WAVEFORM','CLOCK MODE','RATE','DESTINATION'][pick%4],mod_lists[pick//4][pick%4],'map_sound',11,f'open_sound{pick}',caption,context=[gate('can_undo',pick,8)],tag=f'mod_{pick}')
for i,page in enumerate(track_pages):selection_panel(page,3,'PLAYHEAD',['FWD','REV','PEND1','PEND2','URN'],'map_sound',11,'open_bank','play_mode',tag=f'mode_{i}')
# Patternarium browser belongs to BANK, with direct file selection.
def bank_file_browser():
 x,y,w,h=50,90,1180,448
 cond=[gate('mapping_label',1,3)]
 if not (A/'compact_scrim.png').exists():save('compact_scrim.png',Image.new('RGBA',(1280,628),(4,7,13,155)))
 blocker=local('bank_browser_blocker',[art('compact_scrim.png',0,0,1280,628)],[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')])
 cs=[placed(blocker,'name14',0,0,1280,628)]
 im=rounded_surface(w,h,C['oled'],C['edge']);text(ImageDraw.Draw(im),(24,16),'IMPORT KIT — Patternarium',22);save('bank_browser.png',im)
 cs.append(placed(local('bank_browser_surface',[art('bank_browser.png',0,0,w,h)],[action('Q-Link')]),'name14',x,y,w,h))
 for key,title,dx,bw in [('name9','UP',24,120),('name10','USER / SD',156,180),('name11','DRIVES',348,180),('name14','CLOSE',996,160)]:
  cs.append(button(key,title,x+dx,y+54,bw,36,native_touch=True,tag=f'bank_browser_{key}'))
 cs.append(readout('line_label',x+24,y+100,1132,36,PICKER_FONT))
 save('bank_browser_entry.png',rounded_surface(560,36,C['panel'],C['edge']))
 for i in range(8):
  kind=local(f'bank_browser_entry{i}',[art('bank_browser_entry.png',0,0,560,36),label(12,2,536,32,PICKER_FONT)],[action('Toggle Switch'),dict(action('Toggle Switch'),onAction='Enter Pressed')],focus=True)
  cs.append(placed(kind,f'name{i}',x+24+(i%2)*572,y+148+(i//2)*48,560,36))
 cs += [button('name12','PREVIOUS',x+24,y+354,180,36,native_touch=True),
        readout('target_label',x+460,y+354,260,36,PICKER_FONT),
        button('name13','NEXT',x+976,y+354,180,36,native_touch=True),
        readout('step_label',x+24,y+400,1132,36,PICKER_FONT)]
 return cs,cond

# BANK uses the same content grid as piTToresQ. Status and playing ring are passive.
bank_parts=[art('pattern.png',0,0,1280,628)]
bank_key=lambda i:f'mod_trace1_{i}'
for i in range(12):
 x=20+(i%6)*208;y=20+(i//6)*124
 tag=f'bank_motif_{i}'
 bank_parts.append(button(bank_key(0),chr(65+i),x,y,196,110,False,i,12,tag=tag))
 for state in (0,1):
  im,d=surface_draw(196,110,'#aaa795' if state else C['panel'],'#938866' if state else C['edge'])
  button_ink(d,196,110,chr(65+i));save(f'{tag}_{state}.png',im)
 if not (A/'bank_playing_ring.png').exists():
  im=Image.new('RGBA',(196,110));rounded(ImageDraw.Draw(im),(1,1,194,108),outline=C['text'],width=2);save('bank_playing_ring.png',im)
 ring=art('bank_playing_ring.png',x,y,196,110);ring['bounds']['additionalInvalidatingHandles']=[gate(bank_key(1),i,12)];bank_parts.append(ring)
 if i<11:bank_parts+=toggle(bank_key(2+i),'>',x+144,y+64,44,38)

for i,title in enumerate(['LENGTH','STEP RATE','SWING','FILL RATE','MASTER']):
 x=20+i*248;key=bank_key(14+i)
 fn=f'bank_dial_{i}.png';im,d=surface_draw(240,116,C['oled'],C['edge'])
 text(d,(120,19),title,18,anchor='mm');save(fn,im)
 dial=dial_face((240-DIAL_SIZE)//2,(116-DIAL_SIZE)//2)
 knob=knob_touch_surface(58,58);knob['bounds']['bounds']='91 29 58 58'
 children=[art(fn,0,0,240,116),dial,label(0,84,240,26,18,justification='horizontallyCentred verticallyCentred'),knob]
 bank_parts.append(placed(local(f'bank_dial_{i}',children,[action('Q-Link')],focus=True),key,x,310,240,116))
bank_parts.append(readout(bank_key(22),20,448,1240,44,18))
bank_parts.append(button(bank_key(23),'IMPORT KIT',20,510,280,48))
bank_parts.append(readout('step_label',316,510,456,48,18))
for j,title in enumerate(['COPY PAT','PASTE PAT','CLEAR PAT']):
 bank_parts.append(button(bank_key(19+j),title,786+j*156,510,148,48,native_touch=True))
for i in range(8):
 x=20+i*156;y=568
 selection=button(f'edit_line{i}',f'A{i+1:02}',x,y,148,54,native_touch=True)
 for state,c in enumerate(defs[-1]['value']['componentsData'][:2]):
  c['bounds']['additionalInvalidatingHandles']=[gate(f'line_on{i}',state,2)]
  fill,edge=lane_colors(i,bool(state))
  im,d=surface_draw(148,54,fill,edge,2)
  button_ink(d,148,54,f'A{i+1:02}');save(f'btn_edit_line{i}_{x}_{y}_1_{state}.png',im)
 bank_parts.append(selection)
cs,cond=bank_file_browser()
finish_panel(bank_parts,cs,cond)
(B/'Validation/UI-Compact-Panels/layout.json').write_text(json.dumps(panel_layouts,ensure_ascii=False,indent=2)+'\n')
pages=[('BANK',bank_parts),('PATTERN' ,parts),('MOD',mod_parts),('01 - 08',track_pages[0]),('09 - 16',track_pages[1]),('CONFIG',config)]
for name,children in pages:
 for control in children:
  x,y,w,h=map(int,control['bounds']['bounds'].split())
  if x<0 or y<0 or w<=0 or h<=0 or x+w>1280 or y+h>628:raise ValueError('Control outside native content: '+control['componentData']['name'])
 local(name,children)
D['tabs']=[dict(version=3,tabName=name,fnKeyIndex=i,fnKeySubIndex=0,qlinkBoundsData=['0 0 0 0'],componentName=name,initialSize='0 0 1280 628',scale=1.) for i,(name,_) in enumerate(pages)]
# Share identical referenced artwork, and do not package unused PNGs.
def png_refs(value):
 if isinstance(value,dict):
  for key,item in value.items():
   if isinstance(item,str) and item.endswith('.png') and (A/item).is_file():
    yield value,key
   else:yield from png_refs(item)
 elif isinstance(value,list):
  for item in value:yield from png_refs(item)

refs=list(png_refs(J))
used={obj[key] for obj,key in refs}
by_hash={};canonical={}
for name in sorted(used):
 digest=hashlib.sha256((A/name).read_bytes()).digest()
 canonical[name]=by_hash.setdefault(digest,name)
for obj,key in refs:obj[key]=canonical[obj[key]]
unique=set(canonical.values())
for path in A.glob('*.png'):
 if path.name not in unique:path.unlink()
print('Skin cache:',len(unique),'distinct referenced PNGs;',len(used)-len(unique),'shared names')
# Gen2 (MPC Live III) draws an Image component as a blank box when its bitmap is smaller than about 5400 px of area
# (measured 2026-10-28: 5120 px fails, 5520 px draws; Button images are not affected). MPC clips an oversized Image to
# its bounds instead of scaling it, so such images are grown to a canvas of at least PICN_SKIN_MIN_IMAGE_AREA px with
# the artwork kept at the top left. Off by default so the Gen1/Force skin stays byte-identical.
MIN_IMAGE_AREA=int(os.environ.get('PICN_SKIN_MIN_IMAGE_AREA','0'))
if MIN_IMAGE_AREA:
 grown={}
 def grow(name):
  if name not in grown:
   im=Image.open(A/name);w,h=im.size
   if w*h>=MIN_IMAGE_AREA:grown[name]=name
   else:
    pw=max(w,80);ph=max(h,-(-MIN_IMAGE_AREA//pw));fill=(0,0,0,0) if im.mode=='RGBA' else im.getpixel((0,0))
    canvas=Image.new(im.mode,(pw,ph),fill);canvas.paste(im,(0,0));grown[name]='g_'+name;canvas.save(A/grown[name])
  return grown[name]
 for _d in defs:
  for _c in _d['value']['componentsData']:
   _cd=_c['componentData']
   if _cd['type']=='Image' and _cd['data'].get('image'):_cd['data']['image']=grow(_cd['data']['image'])
 _json=json.dumps(J,indent=2)
 for _old,_new in grown.items():
  if _old!=_new and f'"{_old}"' not in _json:(A/_old).unlink()
 print('Grew',sum(1 for o,n in grown.items() if o!=n),'small Image bitmaps to',MIN_IMAGE_AREA,'px minimum')
decoded=0
for path in sorted(A.glob('*.png')):
 with Image.open(path) as src:
  decoded+=src.width*src.height*4
  im=src.copy()
 im.save(path,optimize=True)
print(f'Estimated decoded PNG volume: {decoded/1048576:.2f} MiB')
(A/'TUI.json').write_text(json.dumps(J,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
for filename in ['Q-Links.json','Q-Links - 8by1.json','Q-Links - 4by4.json']:
 template_file=filename if 'Plugin Skins/'+filename in z.namelist() else 'Q-Links - 8by1.json'
 q=json.loads(z.read('Plugin Skins/'+template_file));template=q['Screen Mode Q-Links']['map'][0];rows=[]
 for tab in range(1,7):
  row=copy.deepcopy(template);row['Tab']=tab;row['SubTab']=1;row['Q-Links']={f'Q-Link {i}':-1 for i in range(1,17)}
  keys=[f'q{i}' for i in range(8)] if tab==2 else ['mod0_depth','mod0_offset','mod0_phase','mod0_threshold','mod1_depth','mod1_offset','mod1_phase','mod1_threshold'] if tab==3 else ['line_select16','auto_shift','auto_every'] if tab in (4,5) else [bank_key(i) for i in range(14,19)] if tab==1 else []
  for hw,k in zip([13,9,5,1,14,10,6,2],keys):row['Q-Links'][f'Q-Link {hw}']=I[k]
  rows.append(row)
 q['Screen Mode Q-Links']['map']=rows
 q['Program Mode Q-Links']=dict(rows[1]['Q-Links'])  # Explicit PATTERN aliases; never inherit unrelated template indices.
 (A/filename).write_text(json.dumps(q,indent=2)+'\n')
(OUT/'version.xml').write_text(f'<?xml version="1.0"?>\n<plugincontent version="1.0"><identifier>{SKIN_IDENTIFIER}</identifier><version>{VERSION.split("-",1)[0]}.0</version></plugincontent>\n',encoding='utf-8')
print('Native skin:',len(defs),'definitions;',len(list(A.glob('*.png'))),'PNG assets; six MPC pages')

receipt={"version":VERSION,"inputs":inputs(),"outputs":tree(OUT),"timestamp_utc":timestamp()}
RECEIPT.write_text(json.dumps(receipt,indent=2)+"\n")
