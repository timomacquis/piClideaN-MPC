/* Bounded musical state, editing and deterministic playback. Included once by engine.c. */
static unsigned mix32(unsigned x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;return x^(x>>16);}
static int effective_hit(const Lane *l,int step){return step<l->f[0]&&(l->values[step][0]<0?(int)((l->pattern>>step)&1):l->values[step][0]);}
static int effective_value(const Lane *l,int step,int field){static const int base[]={0,4,6,0,0};return l->values[step][field]>=0?l->values[step][field]:field==3?1:field==4?100:l->f[base[field]];}
static int effective_gate(const Lane *l,int step){return l->gates[step]>=0?l->gates[step]:l->f[7];}
static int personalized(const Lane *l,int step){if(l->gates[step]>=0)return 1;for(int i=1;i<5;i++)if(l->values[step][i]>=0)return 1;return 0;}
/* 1.5.1 : RATCHET retiré, comme dans πTToresQ. Un pas à plusieurs coups (anciens projets) joue et s'affiche en roulement
   (FILL). Accent = vélocité du pas à 127. Réglages propres affichés : probabilité, gate, ou vélocité autre que 127. */
static int step_fill(const Lane *l,int s){return (int)((l->fill>>s)&1u)||l->values[s][3]>1;}
static int lane_ratchets(const Lane *l){for(int s=0;s<32;s++)if(l->values[s][3]>1)return 1;return 0;}
static int step_kind(const Lane *l,int s){if(!effective_hit(l,s))return 0;return 1+(l->values[s][1]>=127)+(step_fill(l,s)?2:0);} /* 0 vide, 1 coup, 2 accent, 3 roulement, 4 les deux */
static int step_custom_shown(const Lane *l,int s){return l->gates[s]>=0||l->values[s][2]>=0||(l->values[s][1]>=0&&l->values[s][1]<127);}
static int edit_mode(const Engine *e){return e->edit_view?0:e->edit_tool?e->edit_tool:1;} /* 0 SELECT, 1 TRIG, 2 ACCENT, 3 FILL (état 1.5.0 lu tel quel) */
static void step_norm(Lane *l,int s){if(l->values[s][3]>1)l->fill|=1u<<s;l->values[s][3]=-1;l->values[s][4]=-1;}
static int cycle_size(const Lane *l){int n=l->f[0];return n==1?1:l->playmode==2?2*n:l->playmode==3?2*n-2:n;}
static double local_tick(const Lane *l,double tick){return floor(tick-l->origin/lane_beats(l)+1e-8);}
static int rotation_at(const Lane *l,double tick){if(!l->auto_rotate)return 0;double cycles=floor(local_tick(l,tick)/cycle_size(l));int offset=(int)fmod(floor(cycles/l->every)*l->shift,l->f[0]);return (offset+l->f[0])%l->f[0];}
static int visit_index(const Lane *l,double tick){int n=l->f[0],size=cycle_size(l),p=(int)fmod(local_tick(l,tick),size);if(p<0)p+=size;if(l->playmode==1)return n-1-p;if(l->playmode==2)return p<n?p:2*n-1-p;if(l->playmode==3)return p<n?p:2*n-2-p;if(l->playmode==4){unsigned order[32],seed=mix32(l->seed^(unsigned)fmod(fmod(floor(local_tick(l,tick)/size),4294967295.)+4294967295.,4294967295.));for(int i=0;i<n;i++)order[i]=(unsigned)i;for(int i=n-1;i>0;i--){seed=mix32(seed+0x9e3779b9u);int j=(int)(seed%(unsigned)(i+1));unsigned tmp=order[i];order[i]=order[j];order[j]=tmp;}return (int)order[p];}return p;}
static int source_index(const Lane *l,int position,double tick){return position<l->f[0]?(position-rotation_at(l,tick)+l->f[0])%l->f[0]:position;}
/* UNDO/REDO removed; published parameter keys remain inert below. */
static void init_lane(Lane *l,int i){
 memset(l,0,sizeof *l);memset(l->gates,-1,sizeof l->gates);static const int old_hits[8]={4,2,11,3,4,5,1,3};
 int d[NF]={16,i<8?old_hits[i]:0,i==1?4:0,1,i==0?112:100,0,100,50,drum_notes[i],drum_notes[i],i,11,0,0};
 memcpy(l->f,d,sizeof d);pattern(l);l->shift=l->every=1;l->fill_rate=200;l->seed=0x519b17u+i*271u;
 for(int j=0;j<32;j++)for(int k=0;k<5;k++)l->values[j][k]=-1;
}
static const char *step_fields[]={"trig","vel","prob","ratchet","decay"};
static const char *extra_keys[]={"edit_view","edit_tool","step_velocity","step_prob","step_ratchet","step_decay","play_mode","auto_rotate","auto_shift","auto_every","can_undo","can_redo","selected_step","pattern_base"};
static const char *play_fields[]={"playmode","auto","shift","every"};
static void evolution_key(int id,char *key,int size){if(id>=14+LANES*4+LANES*160){snprintf(key,size,"q%d",id-14-LANES*4-LANES*160);return;}if(id<14)snprintf(key,size,"%s",extra_keys[id]);else if((id-=14)<LANES*4)snprintf(key,size,"l%d_%s",id/4,play_fields[id%4]);else{id-=LANES*4;snprintf(key,size,"l%d_s%d_%s",id/160,(id%160)/5,step_fields[id%5]);}}
static int parse_step_key(const char *key,int *line,int *step,int *field){
 const char *p;if(!lane_prefix(key,line,&p)||*p++!='s')return 0;
 if(*p<'0'||*p>'9')return 0;int n=*p++-'0';
 if(*p>='0'&&*p<='9')n=n*10+*p++-'0';if(*p!='_'||n>=32)return 0;p++;
 for(int i=0;i<5;i++)if(!strcmp(p,step_fields[i])){*step=n;*field=i;return 1;}return 0;
}
static int *play_field(Lane *l,int field){return field==0?&l->playmode:field==1?&l->auto_rotate:field==2?&l->shift:&l->every;}
static int parse_play_key(const char *key,int *line,int *field){
 const char *suffix;if(!lane_prefix(key,line,&suffix))return 0;
 for(int i=0;i<4;i++)if(!strcmp(suffix,play_fields[i])){*field=i;return 1;}return 0;
}
/* 1.4.2 : Q-Link DIVISION sur 7 valeurs rangées par durée, triolets compris (clé interne « sel_rate »,
   non publiée) : 1/32, 1/16T, 1/16, 1/8T, 1/8, 1/4, 1/2. */
static const int rate_division[7]={0,1,1,2,2,3,4},rate_triplet[7]={0,1,0,1,0,0,0};
static const char *const rate_names[7]={"1/32","1/16T","1/16","1/8T","1/8","1/4","1/2"};
static int lane_rate(const Lane *l){for(int r=0;r<7;r++)if(rate_division[r]==l->f[3]&&rate_triplet[r]==!!l->triplet)return r;return 2;}
static const char *q_target(Engine *e,int q){static const char *gen[]={"sel_velocity","sel_prob","sel_humanize","sel_gate","sel_steps","sel_hits","sel_rotate","sel_rate"},*edit[]={"selected_step","step_velocity","step_prob","step_gate","sel_steps","sel_hits","sel_rotate","sel_rate"};return e->edit_view?edit[q]:gen[q];}
static void q_range(Engine *e,int q,int *lo,int *hi){static const int gen_lo[]={1,0,0,10,1,0,0,0},gen_hi[]={127,100,50,95,32,32,31,6},edit_lo[]={0,1,0,10,1,0,0,0},edit_hi[]={31,127,100,95,32,32,31,6};*lo=e->edit_view?edit_lo[q]:gen_lo[q];*hi=e->edit_view?edit_hi[q]:gen_hi[q];if(!e->edit_view&&q==5)*hi=e->lane[e->selected].f[0];if(!e->edit_view&&q==6)*hi=e->lane[e->selected].f[0]-1;if(e->edit_view&&q==0)*hi=e->lane[e->selected].f[0]-1;}
/* Q-Link aliases are continuous: preserve fractional moves instead of rounding
   them to a 127-bin value before mapping a seven-value ratchet range. */
static int q_set(Engine *e,const char *key,const char *value){
 int q;if(!parse_suffix(key,"q",8,&q))return 0;
 /* EDIT keeps three LINE values read-only; q3 edits the selected step GATE.
    Canonical lN_* automation remains writable independently of this UI guard. */
 if(e->dialog==1||(e->edit_view&&q>=4))return 1; /* 1.5.1 : SELECT = STEP, VELOCITY, PROBABILITY, GATE */
 char *end;errno=0;double raw=strtod(value,&end);
 if(errno||end==value||*end||!isfinite(raw))return 1;raw=fmax(0,fmin(127,raw));
 int lo,hi;q_range(e,q,&lo,&hi);if(hi<=lo)return 1;const char *target=q_target(e,q);char buf[24];int current;
 if(get_param(e,target,buf,sizeof buf)<=0||!integer(buf,&current))return 1;
 double requested=lo+raw*(hi-lo)/127.;QMove *last=&e->qmove[q];
 int valid=(e->q_valid&(1u<<q))&&last->actual==current&&last->line==e->selected&&last->step==e->step&&last->view==e->edit_view&&last->lo==lo&&last->hi==hi;
 int next;if(fabs(requested-round(requested))<=.001)next=(int)lround(requested);
 else{double direction=valid&&fabs(requested-last->requested)<.5?requested-last->requested:requested-current;next=fabs(direction)<1e-7?current:direction>0?(int)ceil(requested-.001):(int)floor(requested+.001);}
 next=clampi(next,lo,hi);*last=(QMove){requested,next,e->selected,e->step,e->edit_view,lo,hi};e->q_valid|=1u<<q;
 if(next==current)return 1;snprintf(buf,sizeof buf,"%d",next);set_param(e,target,buf);return 1;
}
static int evolution_set(Engine *e,const char *key,int v){Lane *l=&e->lane[e->selected];int line,step,field;
 if(!strcmp(key,"sel_rate")){int r=clampi(v,0,6);if(r==lane_rate(l))return 1;l->f[3]=rate_division[r];l->triplet=rate_triplet[r];e->release_pending|=1u<<e->selected;changed_lane(e,e->selected);return 1;}
 if(!strcmp(key,"step_gate")){int value=v<0?-1:clampi(v,10,95);if(l->gates[e->step]!=value){l->gates[e->step]=(signed char)value;changed_selected(e);}return 1;}

 const char *suffix;
 if(lane_prefix(key,&line,&suffix)&&!strcmp(suffix,"hold")){
  int next=clampi(v,0,1);if(e->lane[line].hold!=next){e->lane[line].hold=next;e->release_pending|=1u<<line;notify_id(e,HOLD_ID+line);e->revision++;}return 1;
 }
 if(!strncmp(key,"toggle_",7)){if(v<=0)return 1;const char *target=key+7;char buf[24];int current;
  if(strcmp(target,"auto_rotate")&&strcmp(target,"sel_mute")&&strcmp(target,"sel_solo")){int li,fi;if(!parse_lane(target,&li,&fi)||fi<12)return 1;}
  if(get_param(e,target,buf,sizeof buf)>0&&integer(buf,&current)){snprintf(buf,sizeof buf,"%d",!current);set_param(e,target,buf);}return 1;
 }
 /* 1.5.1 : edit_tool 0 SELECT, 1 TRIG, 2 ACCENT, 3 FILL ; la vue des réglages du pas (edit_view) suit SELECT. */
 if(!strcmp(key,"edit_view")||!strcmp(key,"edit_tool")){int t=key[5]=='v'?(clampi(v,0,1)?0:edit_mode(e)?edit_mode(e):1):clampi(v,0,3),w=t==0;if(e->edit_view==w&&edit_mode(e)==t)return 1;if(e->edit_view!=w){rand_clear(e);e->q_valid=0;}e->edit_view=w;e->edit_tool=t;changed_selected(e);return 1;}
 for(int f=1;f<5;f++)if(!strcmp(key,extra_keys[f+1])){if(f>=3)return 1; /* RATCHET et DECAY retirés */int value=clampi(v,f==1||f==3?1:0,f==1?127:f==2?100:f==3?8:150);if(l->values[e->step][f]==value||(l->values[e->step][f]<0&&effective_value(l,e->step,f)==value))return 1;l->values[e->step][f]=value;changed_step(e,e->selected,e->step,f);return 1;}
 if(parse_step_key(key,&line,&step,&field)){if(field>=3)return 1;int value=clampi(v,-1,field==0?1:field==1?127:field==2?100:field==3?8:150);if((field==1||field==3)&&value==0)value=1;if(e->lane[line].values[step][field]!=value){e->lane[line].values[step][field]=value;changed_step(e,line,step,field);}return 1;}
 if(parse_play_key(key,&line,&field)){int value=clampi(v,field==2?-8:field==3?1:0,field==0?4:field==1?1:field==2?8:16);if(*play_field(&e->lane[line],field)!=value){*play_field(&e->lane[line],field)=value;e->release_pending|=1u<<line;changed_lane(e,line);}return 1;}
 for(int f=0;f<4;f++)if(!strcmp(key,extra_keys[6+f])){int value=clampi(v,f==2?-8:f==3?1:0,f==0?4:f==1?1:f==2?8:16);if(*play_field(l,f)!=value){*play_field(l,f)=value;e->release_pending|=1u<<e->selected;changed_lane(e,e->selected);}return 1;}
 if(!strcmp(key,"erase_values")){/* 1.5.1 : CLEAR STEP remet les réglages du pas ; le coup, l'accent et le roulement restent */if(v>0)step_norm(l,e->step);if(v>0&&step_custom_shown(l,e->step)){int accent=l->values[e->step][1]>=127;l->gates[e->step]=-1;changed_selected(e);for(int f=1;f<5;f++){if(f==1&&accent)continue;l->values[e->step][f]=-1;changed_step(e,e->selected,e->step,f);}}return 1;}
 if(!strcmp(key,"undo")||!strcmp(key,"redo"))return 1; /* retired */
 if(!strcmp(key,"reset_phase")){if(v>0){double d=lane_beats(l);if(e->playing)e->reset_at[e->selected]=ceil((e->expected_ppq+e->lane_beat_offset-1e-8)/d)*d;else{l->origin=0;e->display_tick[e->selected]=0;e->reset_at[e->selected]=-1;}changed_selected(e);}return 1;}
 return 0;
}
static int evolution_get(Engine *e,const char *key,char *b,int size){Lane *l=&e->lane[e->selected];int n=-1,line,step,field;const char *suffix_hold;
 if(!strcmp(key,"step_gate"))return snprintf(b,size,"%d",effective_gate(l,e->step));
 if(!strcmp(key,"preview0"))return snprintf(b,size,"%d",e->visual_ready?e->visual_last[VIS_PREVIEW]:l->gates[e->step]>=0);
 if(lane_prefix(key,&line,&suffix_hold)&&!strcmp(suffix_hold,"hold"))return snprintf(b,size,"%d",e->lane[line].hold);
 if(key[0]=='q'&&key[1]>='0'&&key[1]<='7'){int q=key[1]-'0';const char *suffix=key+2,*target=q_target(e,q);char buf[24];int value=0;if(!*suffix||!strcmp(suffix,"_display")){if(get_param(e,target,buf,sizeof buf)>0)integer(buf,&value);if(!strcmp(suffix,"_display")){if(!e->edit_view&&q==7)return snprintf(b,size,"%s",rate_names[clampi(value,0,6)]);if(e->edit_view&&q==0)value++;return snprintf(b,size,"%d",value);}int lo,hi;q_range(e,q,&lo,&hi);return snprintf(b,size,"%.9g",hi>lo?127.*(value-lo)/(hi-lo):0.);}if(!strcmp(suffix,"_name")){static const char *gen[]={"VELOCITY","PROBABILITY","HUMANIZE","GATE","LENGTH","HITS","ROTATE","DIVISION"},*edit[]={"STEP","VELOCITY","PROBABILITY","GATE","-","-","-","-"};return snprintf(b,size,"%s",e->edit_view?edit[q]:gen[q]);}}
 if(!strcmp(key,"rhythm_choice_display")){static const char *names[]={"FOUR ON THE FLOOR","TRESILLO","CINQUILLO","E(12,5)","E(16,7)","E(16,11)"};return snprintf(b,size,"%s",names[e->rhythm]);}
 if(!strcmp(key,"edit_tool_display")){static const char *names[]={"SELECT","TRIG","ACCENT","FILL"};return snprintf(b,size,"%s",names[edit_mode(e)]);}
 if(!strcmp(key,"play_mode_display")){static const char *names[]={"FWD","REV","PEND1","PEND2","URN"};return snprintf(b,size,"%s",names[l->playmode]);}
 if(!strcmp(key,"sel_rate"))n=lane_rate(l);else if(!strcmp(key,"edit_view"))n=e->edit_view;else if(!strcmp(key,"edit_tool"))n=edit_mode(e);
 else if(!strcmp(key,"can_undo"))n=0;else if(!strcmp(key,"can_redo"))n=0;
 else if(parse_step_key(key,&line,&step,&field))n=e->lane[line].values[step][field];
 else if(parse_play_key(key,&line,&field))n=*play_field(&e->lane[line],field);
 else if(!strcmp(key,"step_scope"))return snprintf(b,size,"SELECTED STEP / A%02d /",e->selected+1);
 else if(!strcmp(key,"step_position")&&e->visual_ready)n=e->visual_last[VIS_POSITION];
 else if(!strcmp(key,"step_position"))n=e->step<l->f[0]?(e->step+rotation_at(l,e->display_tick[e->selected]))%l->f[0]+1:e->step+1;
 else if(parse_suffix(key,"step_custom",4,&field)&&e->visual_ready)n=e->visual_last[VIS_CUSTOM+field];
 else if(parse_suffix(key,"step_custom",4,&field))n=l->values[e->step][field+1]>=0&&!(field==0&&l->values[e->step][1]>=127);
 else if(!strcmp(key,"line_scope"))return snprintf(b,size,"LINE DEFAULTS / A%02d",e->selected+1);
 else if(!strcmp(key,"phase_cycle")&&e->visual_ready)n=e->visual_last[VIS_PHASE];
 else if(!strcmp(key,"phase_cycle"))return snprintf(b,size,"%.0f",fmax(1.,fmin(2147483647.,floor(local_tick(l,e->display_tick[e->selected])/cycle_size(l))+1)));
 else if(!strcmp(key,"phase_offset")&&e->visual_ready)n=e->visual_last[VIS_PHASE+1];
 else if(!strcmp(key,"phase_offset"))n=rotation_at(l,e->display_tick[e->selected]);
 else if(!strcmp(key,"phase_label"))return snprintf(b,size,"CYCLE %.0f / SHIFT %d",floor(local_tick(l,e->display_tick[e->selected])/cycle_size(l))+1,rotation_at(l,e->display_tick[e->selected]));
 else if(parse_suffix(key,"step_inherit",4,&field))return snprintf(b,size,"%s",l->values[e->step][field+1]<0?"LINE DEFAULT":"CUSTOM");
 else if(parse_suffix(key,"editcell",32,&step)&&e->visual_ready)n=e->visual_last[VIS_CELL+step];
 else if(parse_suffix(key,"editcell",32,&step)){int source=source_index(l,step,e->display_tick[e->selected]);n=step>=l->f[0]?16:(effective_hit(l,source)?1:0)+(source==e->step?2:0)+(e->playing&&e->head[e->selected]==step?4:0)+(personalized(l,source)?8:0);if(step>=l->f[0]&&e->step==step)n++;}
 else if(parse_suffix(key,"cell",32,&step)){int source=source_index(l,step,e->display_tick[e->selected]);n=step>=l->f[0]?8:effective_hit(l,source);if(e->step==source)n+=step>=l->f[0]?1:2;if(step<l->f[0]&&e->playing&&e->head[e->selected]==step)n+=4;}
 else if(sscanf(key,"trackcell%d_%d",&line,&step)==2&&line>=0&&line<LANES&&step>=0&&step<32){if(e->visual_ready)return snprintf(b,size,"%d",e->visual_last[VIS_TRACK+line*32+step]);Lane *t=&e->lane[line];int source=source_index(t,step,e->display_tick[line]);n=step>=t->f[0]?8:effective_hit(t,source)+(e->playing&&e->head[line]==step?2:0)+(personalized(t,source)?4:0);}
 else if(sscanf(key,"g%d_%d",&line,&step)==2&&line>=0&&line<LANES&&step>=0&&step<32){Lane *t=&e->lane[line];n=step>=t->f[0]?4:effective_hit(t,source_index(t,step,e->display_tick[line]));if(step<t->f[0]&&e->playing&&e->head[line]==step)n+=2;}
 else {for(int f=1;f<5;f++)if(!strcmp(key,extra_keys[f+1]))return snprintf(b,size,"%d",effective_value(l,e->step,f));for(int f=0;f<4;f++)if(!strcmp(key,extra_keys[f+6]))return snprintf(b,size,"%d",*play_field(l,f));return -1;}
 return snprintf(b,size,"%d",n);
}
/* PICN4 appends sixteen HOLD flags; older PICN1/2/3 load with GATE. */
/* Immutable musical snapshot: no worker, ALSA or notification state. */
typedef struct {
 BankPattern patterns[12];unsigned bank_used,bank_chain;int bank_current,bank_length,bank_rate,bank_master;
 Lane lane[LANES]; ModLane mod[MOD_SLOTS]; int mod_pad[MOD_SLOTS];
 int selected,mode,channel,bank,step,rhythm,row,edit_view,edit_tool,mod_selected;
 int scale_applied_choice,scale_applied_start,count_in_mode;
 Variation alternate[LANES]; unsigned variation_ready; unsigned char variation_bank[LANES];
} PicnSavedState;
static void capture_saved_state(const Engine *e,PicnSavedState *s){
 memcpy(s->patterns,e->patterns,sizeof s->patterns);
 s->bank_used=e->bank_used;s->bank_chain=e->bank_chain;s->bank_current=e->bank_current;
 s->bank_length=e->bank_length;s->bank_rate=e->bank_rate;s->bank_master=e->bank_master;
 memcpy(&s->lane,&e->lane,sizeof s->lane);
 memcpy(&s->mod,&e->mod,sizeof s->mod);
 memcpy(&s->mod_pad,&e->mod_pad,sizeof s->mod_pad);
 memcpy(&s->selected,&e->selected,sizeof s->selected);
 memcpy(&s->mode,&e->mode,sizeof s->mode);
 memcpy(&s->channel,&e->channel,sizeof s->channel);
 memcpy(&s->bank,&e->bank,sizeof s->bank);
 memcpy(&s->step,&e->step,sizeof s->step);
 memcpy(&s->rhythm,&e->rhythm,sizeof s->rhythm);
 memcpy(&s->row,&e->row,sizeof s->row);
 memcpy(&s->edit_view,&e->edit_view,sizeof s->edit_view);
 memcpy(&s->edit_tool,&e->edit_tool,sizeof s->edit_tool);
 memcpy(&s->mod_selected,&e->mod_selected,sizeof s->mod_selected);
 memcpy(&s->scale_applied_choice,&e->scale_applied_choice,sizeof s->scale_applied_choice);
 memcpy(&s->scale_applied_start,&e->scale_applied_start,sizeof s->scale_applied_start);
 memcpy(&s->count_in_mode,&e->count_in_mode,sizeof s->count_in_mode);
 memcpy(&s->alternate,&e->alternate,sizeof s->alternate);
 memcpy(&s->variation_ready,&e->variation_ready,sizeof s->variation_ready);
 memcpy(&s->variation_bank,&e->variation_bank,sizeof s->variation_bank);
}
/* Bank state uses hex bytes with runs of zero compressed as zNN. */
static int bank_state_flush(char *buf,int size,int *off,unsigned *run){
 static const char hex[]="0123456789abcdef";
 if(!*run)return 1;
 if(*off+3>=size)return 0;
 buf[(*off)++]='z';buf[(*off)++]=hex[*run>>4];buf[(*off)++]=hex[*run&15];*run=0;
 return 1;
}
static int bank_state_put(char *buf,int size,int *off,unsigned *run,unsigned v){
 static const char hex[]="0123456789abcdef";
 v&=255;
 if(!v){(*run)++;return *run<255||bank_state_flush(buf,size,off,run);}
 if(!bank_state_flush(buf,size,off,run)||*off+2>=size)return 0;
 buf[(*off)++]=hex[v>>4];buf[(*off)++]=hex[v&15];return 1;
}
static int write_saved_state(const PicnSavedState *e,char *b,int size){int off=0;
#define PUT(...) do{int wrote=snprintf(b+off,size-off,__VA_ARGS__);if(wrote<0||wrote>=size-off)return 0;off+=wrote;}while(0)
 PUT("%s %d %d %d %d %d %d %d 1 ",e->variation_ready?"PICN8":"PICN7",e->selected,e->mode,e->channel,e->bank,e->step,e->rhythm,e->row);
 for(int i=0;i<LANES;i++)for(int j=0;j<NF;j++)PUT("%d ",e->lane[i].f[j]);
 PUT("%d %d ",e->edit_view,e->edit_tool);
 for(int i=0;i<LANES;i++){const Lane *l=&e->lane[i];PUT("%d %d %d %d %u %.17g ",l->playmode,l->auto_rotate,l->shift,l->every,l->seed,l->origin);for(int j=0;j<32;j++)for(int k=0;k<5;k++)PUT("%d ",l->values[j][k]);}
 for(int i=0;i<LANES;i++)PUT("%d ",e->lane[i].hold);
 PUT("%d ",e->mod_selected);for(int i=0;i<MOD_SLOTS;i++){PUT("%d %d ",e->mod_pad[i]+1,e->mod[i].mix);for(int j=0;j<2;j++)for(int k=0;k<MOD_FIELDS;k++)PUT("%d ",e->mod[i].osc[j].f[k]);}
 PUT("SCALE %d %d EXTRA ",e->scale_applied_choice,e->scale_applied_start);
 for(int s=0;s<MOD_SLOTS;s++)for(int j=0;j<2;j++)for(int k=0;k<4;k++)PUT("%d ",e->mod[s].osc[j].extra[k]);
 PUT("GATES ");for(int i=0;i<LANES;i++)for(int j=0;j<32;j++)PUT("%d ",e->lane[i].gates[j]);
 if(e->count_in_mode)PUT("COUNTIN %d ",e->count_in_mode);
 /* 1.4.2 : groove MicroTonic, écrit seulement s'il diffère du défaut (états 1.4.1 inchangés). */
 {int groove=0;for(int i=0;i<LANES;i++){const Lane *l=&e->lane[i];groove|=l->swing||l->fill_rate!=200||l->triplet||l->fill;}
  if(groove){PUT("GROOVE1 ");for(int i=0;i<LANES;i++){const Lane *l=&e->lane[i];PUT("%d %d %d %u ",l->swing,l->fill_rate,l->triplet,(unsigned)l->fill);}}}
 if(e->variation_ready){static const char hex[]="0123456789abcdef";
#define ABPUT(value) do{unsigned byte=(unsigned)(value);if(byte>255||off+2>=size)return 0;b[off++]=hex[byte>>4];b[off++]=hex[byte&15];b[off]=0;}while(0)
 PUT("AB1 %u ",e->variation_ready);for(int i=0;i<LANES;i++)if(e->variation_ready&(1u<<i)){const Variation *v=&e->alternate[i];ABPUT(e->variation_bank[i]);for(int f=0;f<4;f++)ABPUT(v->geometry[f]);for(int s=0;s<32;s++)for(int f=0;f<5;f++)ABPUT(v->values[s][f]+1);for(int s=0;s<32;s++)ABPUT(v->gates[s]+1);PUT(" ");}
#undef ABPUT
 }
 if(e->bank_used){
  unsigned run=0;
#define BANK_BYTE(value) do{if(!bank_state_put(b,size,&off,&run,value))return 0;}while(0)
  PUT("BANK1 %u %u %d %d %d %d ",e->bank_used,e->bank_chain,e->bank_current,e->bank_length,e->bank_rate,e->bank_master);
  for(int slot=0;slot<12;slot++)if(slot!=e->bank_current&&(e->bank_used&(1u<<slot))){
   const BankPattern *p=&e->patterns[slot];PUT("%d %d ",p->length,p->rate);
   for(int i=0;i<LANES;i++){
    const BankLine *l=&p->line[i];
    for(int j=0;j<8;j++)BANK_BYTE(l->f[j]);
    for(int j=0;j<32;j++){for(int k=0;k<5;k++)BANK_BYTE(l->values[j][k]);BANK_BYTE(l->gates[j]);}
    BANK_BYTE(l->triplet);BANK_BYTE(l->swing>>8);BANK_BYTE(l->swing);BANK_BYTE(l->fill_rate>>8);BANK_BYTE(l->fill_rate);
    for(int j=0;j<4;j++)BANK_BYTE(l->fill>>(j*8));
   }
   BANK_BYTE(p->variation_ready);BANK_BYTE(p->variation_ready>>8);
   for(int i=0;i<LANES;i++)if(p->variation_ready&(1u<<i)){
    const Variation *v=&p->alternate[i];
    BANK_BYTE(p->variation_bank[i]);
    for(int f=0;f<4;f++)BANK_BYTE(v->geometry[f]);
    for(int j=0;j<32;j++){for(int k=0;k<5;k++)BANK_BYTE(v->values[j][k]+1);BANK_BYTE(v->gates[j]+1);}
   }
   if(!bank_state_flush(b,size,&off,&run))return 0;
   PUT(" ");
  }
#undef BANK_BYTE
 }
 PUT("END");return off;
#undef PUT
}
static int write_evolution(Engine *e,char *b,int size){PicnSavedState s;capture_saved_state(e,&s);return write_saved_state(&s,b,size);}
size_t picn_state_snapshot_bytes(void){return sizeof(PicnSavedState);}
void picn_state_capture(void *inst,void *snapshot){capture_saved_state(inst,snapshot);}
int picn_state_write(const void *snapshot,char *b,int size){return write_saved_state(snapshot,b,size);}
static int read_number(const char **p,double *n){char *end;errno=0;*n=strtod(*p,&end);if(errno||end==*p||!isfinite(*n)||(*end&&*end!=' '))return 0;*p=end;while(**p==' ')(*p)++;return 1;}
static int read_int(const char **p,int low,int high,int *n){double d;if(!read_number(p,&d)||d<low||d>high||d!=floor(d))return 0;*n=(int)d;return 1;}
/* Compact A/B payload: 197 bytes per alternate lane, hex encoded. */
static int ab_hex(char c){return c>='0'&&c<='9'?c-'0':c>='a'&&c<='f'?c-'a'+10:-1;}
static int ab_byte(const char **p,int *out){int a=ab_hex((*p)[0]),b=(*p)[0]?ab_hex((*p)[1]):-1;if(a<0||b<0)return 0;*out=a*16+b;*p+=2;return 1;}
static int ab_parse(const char **p,unsigned *ready,Variation alt[LANES],unsigned char bank[LANES]){int mask;if(strncmp(*p,"AB1 ",4))return 0;*p+=4;if(!read_int(p,0,65535,&mask))return 0;*ready=(unsigned)mask;
 for(int i=0;i<LANES;i++)if(mask&(1<<i)){int value;if(!ab_byte(p,&value)||value>1)return 0;bank[i]=value;
 for(int f=0;f<4;f++){if(!ab_byte(p,&value)||value<mins[f]||value>maxs[f])return 0;alt[i].geometry[f]=value;}
 if(alt[i].geometry[1]>alt[i].geometry[0]||alt[i].geometry[2]>=alt[i].geometry[0])return 0;
 for(int s=0;s<32;s++)for(int f=0;f<5;f++){if(!ab_byte(p,&value))return 0;value--;int hi=f==0?1:f==1?127:f==2?100:f==3?8:150;if(value< -1||value>hi||((f==1||f==3)&&value==0))return 0;alt[i].values[s][f]=value;}
 for(int s=0;s<32;s++){if(!ab_byte(p,&value))return 0;value--;if(value< -1||value>95||(value>=0&&value<10))return 0;alt[i].gates[s]=(signed char)value;}
 if(**p!=' ')return 0;(*p)++;
 }return 1;
}
static int bank_state_byte(const char **p,int *run,int *value){
 if(!*run&&**p=='z'){
  (*p)++;
  if(!ab_byte(p,run)||!*run)return 0;
 }
 if(*run){(*run)--;*value=0;return 1;}
 return ab_byte(p,value);
}
static int read_pattern_bank(const char **p,BankPattern out[12],int *used,int *chain,int *current,int *length,int *rate,int *master){
 if(strncmp(*p,"BANK1 ",6))return 1;
 *p+=6;
 if(!read_int(p,1,4095,used)||!read_int(p,0,2047,chain)||!read_int(p,0,11,current)||
    !(*used&(1u<<*current))||!read_int(p,1,32,length)||!read_int(p,0,6,rate)||!read_int(p,-100,0,master))return 0;
 for(int slot=0;slot<12;slot++)if(slot!=*current&&(*used&(1u<<slot))){
  BankPattern *pat=&out[slot];int run=0;
  if(!read_int(p,1,32,&pat->length)||!read_int(p,0,6,&pat->rate))return 0;
  for(int i=0;i<LANES;i++){
   BankLine *l=&pat->line[i];int v,hi,lo;
   for(int j=0;j<8;j++){if(!bank_state_byte(p,&run,&v)||v<mins[j]||v>maxs[j])return 0;l->f[j]=v;}
   if(l->f[1]>l->f[0]||l->f[2]>=l->f[0])return 0;
   for(int j=0;j<32;j++){
    static const int max[]={2,128,101,9,151};
    for(int k=0;k<5;k++){if(!bank_state_byte(p,&run,&v)||v>max[k]||((k==1||k==3)&&v==1))return 0;l->values[j][k]=v;}
    if(!bank_state_byte(p,&run,&v)||v>96||(v>0&&v<11))return 0;l->gates[j]=v;
   }
   if(!bank_state_byte(p,&run,&v)||v>1||(v&&(l->f[3]<1||l->f[3]>2)))return 0;l->triplet=v;
   if(!bank_state_byte(p,&run,&hi)||!bank_state_byte(p,&run,&lo)||256*hi+lo>1000)return 0;l->swing=256*hi+lo;
   if(!bank_state_byte(p,&run,&hi)||!bank_state_byte(p,&run,&lo)||256*hi+lo<200||256*hi+lo>800)return 0;l->fill_rate=256*hi+lo;
   for(int j=0;j<4;j++){if(!bank_state_byte(p,&run,&v))return 0;l->fill|=(uint32_t)v<<(j*8);}
  }
  int hi,lo,v;
  if(!bank_state_byte(p,&run,&lo)||!bank_state_byte(p,&run,&hi))return 0;
  pat->variation_ready=(unsigned)(hi*256+lo);
  for(int i=0;i<LANES;i++)if(pat->variation_ready&(1u<<i)){
   Variation *a=&pat->alternate[i];
   if(!bank_state_byte(p,&run,&v)||v>1)return 0;pat->variation_bank[i]=v;
   for(int f=0;f<4;f++){if(!bank_state_byte(p,&run,&v)||v<mins[f]||v>maxs[f])return 0;a->geometry[f]=v;}
   if(a->geometry[1]>a->geometry[0]||a->geometry[2]>=a->geometry[0])return 0;
   for(int j=0;j<32;j++){
    static const int max[]={2,128,101,9,151};
    for(int k=0;k<5;k++){if(!bank_state_byte(p,&run,&v)||v>max[k]||((k==1||k==3)&&v==1))return 0;a->values[j][k]=v-1;}
    if(!bank_state_byte(p,&run,&v)||v>96||(v>0&&v<11))return 0;a->gates[j]=(signed char)(v-1);
   }
  }
  if(run||**p!=' ')return 0;(*p)++;
 }
 return 1;
}
static int read_evolution(Engine *e,const char *value){const char *p=value+6;int ab_format=!strncmp(value,"PICN8 ",6);int extended=ab_format||!strncmp(value,"PICN7 ",6);int slot_format=extended||!strncmp(value,"PICN6 ",6);if(!strncmp(value,"PICN5 ",6))return 0;int has_mod=slot_format;int has_hold=has_mod||!strncmp(value,"PICN4 ",6);ModLane mods[MOD_SLOTS];int pads[MOD_SLOTS]={-1,-1,-1,-1},selected_mod=0;for(int i=0;i<MOD_SLOTS;i++)mod_defaults(&mods[i]);int count=(has_hold||!strncmp(value,"PICN3 ",6))?LANES:8;int h[8],view,tool;Lane lanes[LANES];for(int i=0;i<LANES;i++)init_lane(&lanes[i],i);int highs[]={count-1,1,15,7,31,5,count-1,1};
 for(int i=0;i<8;i++)if(!read_int(&p,0,highs[i],&h[i]))return 0;if(h[7]!=1)return 0;
 for(int i=0;i<count;i++){for(int j=0;j<NF;j++)if(!read_int(&p,mins[j],maxs[j],&lanes[i].f[j]))return 0;if(lanes[i].f[1]>lanes[i].f[0]||lanes[i].f[2]>=lanes[i].f[0])return 0;pattern(&lanes[i]);}
 if(!read_int(&p,0,1,&view)||!read_int(&p,0,3,&tool))return 0;
 for(int i=0;i<count;i++){Lane *l=&lanes[i];int seed;if(!read_int(&p,0,4,&l->playmode)||!read_int(&p,0,1,&l->auto_rotate)||!read_int(&p,-8,8,&l->shift)||!read_int(&p,1,16,&l->every)||!read_int(&p,1,INT_MAX,&seed)||!read_number(&p,&l->origin)||l->origin<0||l->origin>1e9)return 0;l->seed=(unsigned)seed;
  for(int j=0;j<32;j++)for(int k=0;k<5;k++){if(!read_int(&p,-1,k==0?1:k==1?127:k==2?100:k==3?8:150,&l->values[j][k]))return 0;if((k==1||k==3)&&l->values[j][k]==0)return 0;}}
 if(has_hold)for(int i=0;i<LANES;i++)if(!read_int(&p,0,1,&lanes[i].hold))return 0;
 if(slot_format){if(!read_int(&p,0,MOD_SLOTS-1,&selected_mod))return 0;for(int i=0;i<MOD_SLOTS;i++){int pad;if(!read_int(&p,0,LANES,&pad))return 0;pads[i]=pad-1;for(int n=0;n<i;n++)if(pads[i]>=0&&pads[n]==pads[i])return 0;if(!read_int(&p,-100,100,&mods[i].mix))return 0;for(int j=0;j<2;j++)for(int k=0;k<MOD_FIELDS;k++)if(!read_int(&p,mod_lo[k],mod_hi[k],&mods[i].osc[j].f[k]))return 0;}}
 int saved_scale=0,saved_start=36,scale_metadata=!strncmp(p,"SCALE ",6);if(scale_metadata){p+=6;if(!read_int(&p,0,15,&saved_scale)||!read_int(&p,0,127,&saved_start))return 0;}
 if(extended){if(strncmp(p,"EXTRA ",6))return 0;p+=6;for(int s=0;s<MOD_SLOTS;s++)for(int j=0;j<2;j++)for(int k=0;k<4;k++)if(!read_int(&p,-100,100,&mods[s].osc[j].extra[k]))return 0;}
 if(!strncmp(p,"GATES ",6)){p+=6;for(int i=0;i<LANES;i++)for(int j=0;j<32;j++){int g;if(!read_int(&p,-1,95,&g)||(g>=0&&g<10))return 0;lanes[i].gates[j]=(signed char)g;}}
 int saved_count_in=0;if(!strncmp(p,"COUNTIN ",8)){p+=8;if(!read_int(&p,0,2,&saved_count_in))return 0;}
 if(!strncmp(p,"GROOVE1 ",8)){p+=8;for(int i=0;i<LANES;i++){Lane *l=&lanes[i];double mask;
  if(!read_int(&p,0,1000,&l->swing)||!read_int(&p,200,800,&l->fill_rate)||!read_int(&p,0,1,&l->triplet)||!read_number(&p,&mask)||mask<0||mask>4294967295.||mask!=floor(mask))return 0;
  if(l->triplet&&(l->f[3]<1||l->f[3]>2))return 0;l->fill=(uint32_t)mask;}}
 Variation alternate[LANES]={0};unsigned char banks[LANES]={0};unsigned ready=0;if(ab_format&&!ab_parse(&p,&ready,alternate,banks))return 0;
 BankPattern patterns[12]={0};
 int used=0,chain=0,current=0,length=0,rate=0,master=0;
 if(!read_pattern_bank(&p,patterns,&used,&chain,&current,&length,&rate,&master)||strcmp(p,"END"))return 0;
 memcpy(e->patterns,patterns,sizeof patterns);
 e->bank_used=used;e->bank_chain=chain;e->bank_current=current;e->bank_length=length;
 e->bank_rate=rate;e->bank_master=master;e->bank_pending=0;e->bank_end=0;e->bank_clip_valid=0;
 e->bank_dirty=((1u<<26)-1)&~(1u<<23);
 if(!scale_metadata&&count==LANES){int candidate[LANES];for(int sc=0;sc<16;sc++){int first=sc?lanes[0].f[h[1]?9:8]:36;if(!scale_notes(sc,first,candidate))continue;int match=1;for(int i=0;i<LANES;i++)if(candidate[i]!=lanes[i].f[h[1]?9:8])match=0;if(match){saved_scale=sc;saved_start=first;break;}}}
 for(int i=count;i<LANES;i++)lanes[i].f[9]=drum_notes[h[3]*16+i];variation_reset(e);memcpy(e->alternate,alternate,sizeof alternate);memcpy(e->variation_bank,banks,sizeof banks);e->variation_ready=ready;e->count_in_mode=saved_count_in;count_in_reset(&e->count_in);e->scale_choice=e->scale_applied_choice=saved_scale;e->scale_start=e->scale_applied_start=saved_start;e->scale_ui_pending=7;e->selected=h[0];e->mode=h[1];e->channel=0;e->bank=h[3];e->step=h[4];e->rhythm=h[5];e->row=h[6];e->edit_view=view;e->edit_tool=tool;memcpy(e->lane,lanes,sizeof lanes);normalize_config(e);mod_init(e);memcpy(e->mod,mods,sizeof mods);memcpy(e->mod_pad,pads,sizeof pads);e->mod_selected=selected_mod;for(int i=0;i<MOD_SLOTS;i++)mod_coefficients(e,i);e->dialog=0;e->q_valid=0;e->panic=1;e->valid=0;e->visual_ready=0;e->playing=0;for(int i=0;i<LANES;i++){e->reset_at[i]=-1;e->head[i]=-1;e->display_tick[i]=0;e->ui_offset[i]=0;}changed_all(e);return 1;
}
