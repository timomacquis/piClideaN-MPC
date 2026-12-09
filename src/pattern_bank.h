/* BANK stores the rhythm of each line; routing, mutes and MOD remain global. */
static const char *const bank_keys[]={
 "mod_trace1_0","mod_trace1_1","mod_trace1_2","mod_trace1_3","mod_trace1_4",
 "mod_trace1_5","mod_trace1_6","mod_trace1_7","mod_trace1_8","mod_trace1_9",
 "mod_trace1_10","mod_trace1_11","mod_trace1_12","mod_trace1_13","mod_trace1_14",
 "mod_trace1_15","mod_trace1_16","mod_trace1_17","mod_trace1_18","mod_trace1_19",
 "mod_trace1_20","mod_trace1_21","mod_trace1_22","mod_trace1_23",
 "mod_trace1_24","mod_trace1_25" /* 1.5.1 : SWING et FILL RATE de la ligne choisie (poignées LFO inactives) */
};
enum { BK_SELECT,BK_PLAYING,BK_CHAIN,BK_NEXT=13,BK_LENGTH=14,BK_RATE,BK_SWING,BK_FILL,BK_MASTER,
 BK_COPY,BK_PASTE,BK_CLEAR,BK_STATUS,BK_IMPORT=23,BK_LSWING=24,BK_LFILL=25 };
#define BANK_DIRTY_ALL (((1u<<26)-1)&~(1u<<BK_IMPORT)) /* IMPORT KIT reste à mt_import.h */
static void bank_notify(Engine *e){e->bank_dirty=BANK_DIRTY_ALL;}
/* 1.5.1 : valeur commune des 16 lignes, ou -1 si elles diffèrent (BANK affiche MIXED) */
static int bank_common(const Engine *e,int fill){int v=fill?e->lane[0].fill_rate:e->lane[0].swing;for(int i=1;i<LANES;i++)if((fill?e->lane[i].fill_rate:e->lane[i].swing)!=v)return -1;return v;}
/* 1.5.0 : motif qui vient ensuite, même règle que bank_boundary ; 12 = le même reprend. Affichage seulement. */
static int bank_next(const Engine *e){
 int next=e->bank_current;
 if(!e->playing||!e->bank_used)return 12;
 if(e->bank_pending)next=e->bank_pending-1;
 else if(next<11&&e->bank_chain&(1u<<next))next++;
 else while(next&&e->bank_chain&(1u<<(next-1)))next--;
 return next==e->bank_current?12:next;
}
static void bank_blink(Engine *e,double beat){
 int n=beat-floor(beat)<.5?bank_next(e):12;
 if(n!=e->bank_next_shown){e->bank_next_shown=n;e->bank_dirty|=1u<<BK_NEXT;}
}
static void bank_capture(Engine *e,BankPattern *p){
 for(int i=0;i<LANES;i++){
  const Lane *l=&e->lane[i];BankLine *b=&p->line[i];
  for(int j=0;j<8;j++)b->f[j]=(uint8_t)l->f[j];
  for(int j=0;j<32;j++){
   for(int k=0;k<5;k++)b->values[j][k]=(uint8_t)(l->values[j][k]+1);
   b->gates[j]=(uint8_t)(l->gates[j]+1);
  }
  b->swing=l->swing;b->fill_rate=l->fill_rate;b->triplet=l->triplet;b->fill=l->fill;
 }
 p->length=e->bank_length;p->rate=e->bank_rate;
 memcpy(p->alternate,e->alternate,sizeof p->alternate);
 memcpy(p->variation_bank,e->variation_bank,sizeof p->variation_bank);p->variation_ready=e->variation_ready;
}
static void bank_install(Engine *e,const BankPattern *p,double beat){
 for(int i=0;i<LANES;i++){
  Lane *l=&e->lane[i];const BankLine *b=&p->line[i];
  for(int j=0;j<8;j++)l->f[j]=b->f[j];
  for(int j=0;j<32;j++){
   for(int k=0;k<5;k++)l->values[j][k]=(int)b->values[j][k]-1;
   l->gates[j]=(signed char)((int)b->gates[j]-1);
  }
  l->swing=b->swing;l->fill_rate=b->fill_rate;l->triplet=b->triplet;l->fill=b->fill;
  l->origin=beat;pattern(l);e->reset_at[i]=-1;e->head[i]=-1;e->ui_offset[i]=0;
 }
 e->bank_length=p->length;e->bank_rate=p->rate;
 e->step=clampi(e->step,0,e->lane[e->selected].f[0]-1);
 variation_reset(e);
 memcpy(e->alternate,p->alternate,sizeof p->alternate);
 memcpy(e->variation_bank,p->variation_bank,sizeof p->variation_bank);e->variation_ready=p->variation_ready;
 e->q_valid=0;e->visual_ready=0;
}
static void bank_switch(Engine *e,int next,double beat){
 bank_capture(e,&e->patterns[e->bank_current]);
 if(!(e->bank_used&(1u<<next))){
  e->patterns[next]=e->patterns[e->bank_current];
  e->patterns[next].variation_ready=0;
  for(int i=0;i<LANES;i++){
   BankLine *b=&e->patterns[next].line[i];
   b->f[1]=0;b->fill=0;memset(b->values,0,sizeof b->values);memset(b->gates,0,sizeof b->gates);
  }
  e->bank_used|=1u<<next;
 }
 e->bank_current=next;e->bank_pending=0;
 bank_install(e,&e->patterns[next],beat);
 e->bank_end=0;bank_notify(e);changed_all(e);
}
static double bank_duration(const Engine *e){
 static const double beats[]={.125,1./6.,.25,1./3.,.5,1.,2.};
 return e->bank_length*beats[e->bank_rate];
}
static void bank_clear_live(Engine *e){
 for(int i=0;i<LANES;i++){
  Lane *l=&e->lane[i];l->f[1]=0;l->fill=0;
  for(int j=0;j<32;j++){
   l->gates[j]=-1;
   for(int k=0;k<5;k++)l->values[j][k]=-1;
  }
  pattern(l);
 }
 variation_reset(e);e->release_pending=UINT16_MAX;e->visual_ready=0;changed_all(e);
}
static int bank_key(const char *key){
 int i;
 for(i=0;i<26;i++)if(i!=BK_IMPORT&&!strcmp(key,bank_keys[i]))return i;
 return -1;
}
static int bank_get(Engine *e,const char *key,char *b,int size){
 int disp=0;char bare[32];size_t n=strlen(key);
 if(n<sizeof bare&&n>8&&!strcmp(key+n-8,"_display")){
  n-=8;memcpy(bare,key,n);bare[n]=0;key=bare;disp=1;
 }
 int id=bank_key(key);if(id<0)return -1;
 int current=e->bank_current,selected=e->bank_pending?e->bank_pending-1:current;
 if(id==BK_STATUS){
  int a=current,c=current;while(a&&e->bank_chain&(1u<<(a-1)))a--;
  while(c<11&&e->bank_chain&(1u<<c))c++;
  if(e->bank_pending)return snprintf(b,size,"NEXT : %c",'A'+selected);
  if(a!=c)return snprintf(b,size,"CHAIN %c>%c",'A'+a,'A'+c);
  return snprintf(b,size,"PATTERN %c",'A'+current);
 }
 if(id==BK_SELECT||id==BK_PLAYING)return snprintf(b,size,"%d",id==BK_SELECT?selected:current);
 if(id==BK_NEXT)return snprintf(b,size,"%d",e->bank_next_shown);
 if(id>=BK_CHAIN&&id<BK_NEXT)return snprintf(b,size,"%d",!!(e->bank_chain&(1u<<(id-BK_CHAIN))));
 if(id==BK_LENGTH)return snprintf(b,size,disp?"%d STEPS":"%d",e->bank_length?e->bank_length:16);
 if(id==BK_RATE){static const char *const names[]={"1/32","1/16T","1/16","1/8T","1/8","1/4","1/2"};int rate=e->bank_length?e->bank_rate:2;return disp?snprintf(b,size,"%s",names[rate]):snprintf(b,size,"%d",rate);}
 if(id==BK_SWING||id==BK_FILL||id==BK_LSWING||id==BK_LFILL){
  int fill=id==BK_FILL||id==BK_LFILL,v=fill?e->lane[e->selected].fill_rate:e->lane[e->selected].swing;
  if(!disp)return snprintf(b,size,"%d",v);
  if(id<=BK_FILL&&bank_common(e,fill)<0)return snprintf(b,size,"MIXED");
  return fill?snprintf(b,size,"%.2f x",v/100.):snprintf(b,size,"%.1f %%",v/10.);
 }
 if(id==BK_MASTER)return disp?snprintf(b,size,"%d %%",100+e->bank_master):snprintf(b,size,"%d",e->bank_master);
 return snprintf(b,size,"0");
}
static int bank_set(Engine *e,const char *key,int v){
 int id=bank_key(key);if(id<0)return 0;
 if(id==BK_PLAYING||id==BK_STATUS||id==BK_NEXT)return 1;
 if(id>=BK_COPY&&v<=0)return 1;
 if(!e->bank_length){e->bank_length=16;e->bank_rate=2;}
 e->bank_used|=1u<<e->bank_current;
 if(id==BK_SELECT){
  int next=clampi(v,0,11);
  if(e->playing)e->bank_pending=next==e->bank_current?0:next+1;
  else if(next!=e->bank_current){bank_switch(e,next,0);}
 }else if(id>=BK_CHAIN&&id<BK_NEXT){
  unsigned bit=1u<<(id-BK_CHAIN);
  e->bank_chain=(e->bank_chain&~bit)|(v?bit:0);
 }else if(id==BK_LENGTH){
  e->bank_length=clampi(v,1,32);
  for(int i=0;i<LANES;i++){e->lane[i].f[0]=e->bank_length;sanitize(&e->lane[i],1);}
  e->step=clampi(e->step,0,e->bank_length-1);changed_all(e);
 }else if(id==BK_RATE){
  static const int division[]={0,1,1,2,2,3,4};
  e->bank_rate=clampi(v,0,6);
  for(int i=0;i<LANES;i++){e->lane[i].f[3]=division[e->bank_rate];e->lane[i].triplet=e->bank_rate==1||e->bank_rate==3;}
  changed_all(e);
 }else if(id==BK_SWING||id==BK_FILL){
  /* 1.5.1 : sur BANK, réglage du motif : les 16 lignes prennent la valeur */
  for(int i=0;i<LANES;i++){Lane *l=&e->lane[i];if(id==BK_SWING)l->swing=clampi(v,0,1000);else l->fill_rate=clampi(v,200,800);}
 }else if(id==BK_LSWING||id==BK_LFILL){
  /* 1.5.1 : sur la page de la ligne, réglage propre à la ligne choisie ; la dernière valeur touchée compte */
  Lane *l=&e->lane[e->selected];if(id==BK_LSWING)l->swing=clampi(v,0,1000);else l->fill_rate=clampi(v,200,800);
 }else if(id==BK_MASTER)e->bank_master=clampi(v,-100,0);
 else if(id==BK_COPY){bank_capture(e,&e->bank_clip);e->bank_clip_valid=1;}
 else if(id==BK_PASTE&&e->bank_clip_valid){bank_install(e,&e->bank_clip,e->playing?e->lane_next_beat:0);e->release_pending=UINT16_MAX;changed_all(e);}
 else if(id==BK_CLEAR)bank_clear_live(e);
 bank_notify(e);return 1;
}
static void bank_boundary(Engine *e,double beat,double event_time){
 int next=e->bank_pending?e->bank_pending-1:e->bank_current;
 if(!e->bank_pending){
  if(e->bank_chain&(1u<<next))next++;
  else while(next&&e->bank_chain&(1u<<(next-1)))next--;
 }
 if(next!=e->bank_current){
  for(int i=0;i<LANES;i++){
   if(e->active_note[i]>=0&&e->lane[i].hold){
    if(!send_event(e,i,0,e->active_note[i],e->active_ch[i],0,event_time))e->release_pending|=1u<<i;
    else e->active_note[i]=-1;
   }
   e->mod_latch_valid[i]=0;e->mod_owner[i]=-1;e->mod_armed[i][0]=e->mod_armed[i][1]=0;
  }
  bank_switch(e,next,beat);
 }
 e->bank_end=beat+bank_duration(e);
}
