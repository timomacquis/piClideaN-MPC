/* πClideaN 1.4.2 : groove MicroTonic (vélocité 64, swing, FILL exact, triolets), à travers song_pos réel.
 * Référence indépendante : règles mesurées de πToresQ (πToniC Seq/SPECIFICATION.md 3.2, engine.c seq_step) :
 *   pas s (base 0) au temps (s + (s impair ? Swing/200 : 0)) pas ; durée réelle 1 -/+ Swing/200 ;
 *   FILL = ceil(FillRate) coups espacés de durée/FillRate, vélocités floor(v0 - k.64/FillRate) ; v0 = 64 ou 127.
 * Aussi : indépendance à la taille des blocs, lecteur .mtpreset (triolets, Swing, FillRate, Fills, paires),
 * état projet (GROOVE1, anciens états, rejet atomique), Q-Link DIVISION à 7 valeurs. Original, MIT. */
#define snd_seq_get_queue_status groove_queue_status
#define snd_seq_queue_status_get_real_time groove_queue_time
#define main original_mod_test_main
#include "mod_engine_test.c"
#undef main
#undef snd_seq_get_queue_status
#undef snd_seq_queue_status_get_real_time
static snd_seq_real_time_t groove_time={10,0};
int groove_queue_status(snd_seq_t *s,int q,snd_seq_queue_status_t *status){(void)s;(void)q;(void)status;return 0;}
const snd_seq_real_time_t *groove_queue_time(const snd_seq_queue_status_t *s){(void)s;return &groove_time;}

static int fails;
#define CHECK(c,...) do{if(!(c)){fails++;printf("FAIL line %d: ",__LINE__);printf(__VA_ARGS__);printf("\n");}}while(0)

typedef struct {double beat;int vel;} Ev;
static Engine *lane0(int division,int triplet,int swing,int fill_rate,uint32_t fill,uint32_t accents,int steps){
 Engine *e=fresh();
 for(int i=1;i<LANES;i++)e->lane[i].f[12]=1;
 Lane *l=&e->lane[0];l->f[0]=steps;l->f[1]=0;l->f[2]=0;l->f[3]=division;l->f[4]=64;l->f[5]=0;l->f[6]=100;l->f[7]=50;pattern(l);
 for(int k=0;k<steps;k++){l->values[k][0]=1;if((accents>>k)&1u)l->values[k][1]=127;}
 l->triplet=triplet;l->swing=swing;l->fill_rate=fill_rate;l->fill=fill;
 picn_engine_context(e,0,0,0,48000);return e;
}
/* Note-ons of lane 0, in beats from the first event (120 bpm : 2 beats per second). */
static int capture(Engine *e,int frames,double beats,Ev *out,int cap){
 ns=removed=0;double span=frames*120/60./48000;for(double p=0;p<beats;p+=span)song_pos(e,p,120,1,frames);
 int n=0;double t0=-1;
 for(int k=0;k<ns&&n<cap;k++){const snd_seq_event_t *v=&sent[k];if(v->type!=SND_SEQ_EVENT_NOTEON||!v->data.note.velocity)continue;
  double t=v->time.time.tv_sec+v->time.time.tv_nsec*1e-9;if(t0<0)t0=t;out[n].beat=(t-t0)*2;out[n].vel=v->data.note.velocity;n++;}
 return n;
}
static int reference(double d,int swing,int fill_rate,uint32_t fill,uint32_t accents,int steps,double beats,Ev *out,int cap){
 double sw=swing/2000.,fr=fill_rate/100.;int n=0;
 for(long s=0;(double)s*d<beats+2*d;s++){int pos=(int)(s%steps),odd=(int)(s&1);double t=(s+(odd?sw:0))*d,dur=d*(1+(odd?-sw:sw));int v0=(accents>>pos)&1u?127:64;
  if(!((fill>>pos)&1u)){if(t<beats-1e-9&&n<cap)out[n++]=(Ev){t,v0};continue;}
  int hits=(int)ceil(fr-1e-9);for(int k=0;k<hits;k++){double tk=t+k*dur/fr;int vk=(int)floor(v0-k*64./fr);if(vk>=1&&tk<beats-1e-9&&n<cap)out[n++]=(Ev){tk,vk};}}
 /* sort by time (rolls may spill over the next step) */
 for(int i=1;i<n;i++){Ev x=out[i];int j=i;while(j>0&&out[j-1].beat>x.beat){out[j]=out[j-1];j--;}out[j]=x;}
 return n;
}
static void scheduler_case(const char *name,int division,int triplet,int swing,int fill_rate,uint32_t fill,uint32_t accents,int steps){
 static Ev got[4096],want[4096],other[4096];const double beats=24;
 Engine *e=lane0(division,triplet,swing,fill_rate,fill,accents,steps);
 snd_seq_queue_status_malloc(&e->queue_status);
 int n=capture(e,240,beats,got,4096);
 double d=step_beats[division]*(triplet?2./3.:1.);int m=reference(d,swing,fill_rate,fill,accents,steps,beats-0.05,want,4096);
 CHECK(!e->errors&&!e->overlap_rejections,"%s: errors %u overlaps %u",name,e->errors,e->overlap_rejections);
 CHECK(n>=m&&m>0,"%s: %d events, reference %d",name,n,m);
 int bad=0;for(int k=0;k<m&&k<n;k++)if(fabs(got[k].beat-want[k].beat)>1e-6||got[k].vel!=want[k].vel){if(!bad)printf("  %s #%d: got %.6f/%d want %.6f/%d\n",name,k,got[k].beat,got[k].vel,want[k].beat,want[k].vel);bad++;}
 CHECK(!bad,"%s: %d mismatches",name,bad);
 snd_seq_queue_status_free(e->queue_status);e->queue_status=NULL;done(e);
 /* Same stream with another block size (block boundaries never lose nor repeat a hit). */
 Engine *f=lane0(division,triplet,swing,fill_rate,fill,accents,steps);snd_seq_queue_status_malloc(&f->queue_status);
 int n2=capture(f,97,beats,other,4096);int same=1;
 for(int k=0;k<m;k++)if(k>=n2||fabs(other[k].beat-got[k].beat)>1e-6||other[k].vel!=got[k].vel)same=0;
 CHECK(same&&!f->errors&&!f->overlap_rejections,"%s: block size 97 differs (%d events)",name,n2);
 snd_seq_queue_status_free(f->queue_status);f->queue_status=NULL;done(f);
}
static void reader(void){
 static char text[65536];MTSequence q;MTPattern m;
 const char *rates[]={"1/8","1/8T","1/16","1/16T","1/32"};int div[]={2,2,1,1,0},tri[]={0,1,0,1,0};
 for(int r=0;r<5;r++){
  int n=snprintf(text,sizeof text,"MicroTonicPresetV3: {\n\tPattern = a\n\tStepRate = %s\n\tSwing = %s\n\tFillRate = %s\n\tMutes: { Off, Off, Off, Off, Off, Off, Off, Off }\n\tPatterns: {\n",rates[r],r==1?"20%":"12.54",r==2?"3x":"2.5301");
  for(int k=0;k<2;k++){n+=snprintf(text+n,sizeof text-n,"\t\t%c: {\n\t\t\tChained = %s\n\t\t\tLength = 16\n",'a'+k,k?"false":"true");
   for(int v=1;v<=8;v++)n+=snprintf(text+n,sizeof text-n,"\t\t\t%d: {\n\t\t\t\tAccents = #---------------\n\t\t\t\tFills = %s\n\t\t\t\tTriggers = #-#-------------\n\t\t\t}\n",v,k?"--#-------------":"#-#-#-----------");
   n+=snprintf(text+n,sizeof text-n,"\t\t}\n");}
  snprintf(text+n,sizeof text-n,"\t}\n}\n");
  CHECK(mt_parse_sequence(text,strlen(text),&q),"parse %s: %s",rates[r],q.message);
  CHECK(q.division==div[r]&&q.triplet==tri[r],"StepRate %s -> %d/%d",rates[r],q.division,q.triplet);
  CHECK(q.swing==(r==1?200:125)&&q.fill_rate==(r==2?300:253),"Swing/FillRate %d %d",q.swing,q.fill_rate);
  CHECK(mt_choice(&q,12,&m)&&m.steps==32,"A+B");
  CHECK(m.fill[0]==(0x15u|(0x4u<<16))&&m.trig[0]==(0x5u|(0x5u<<16)),"fills A+B %x trig %x",m.fill[0],m.trig[0]);
 }
 /* Import : fill only where a trigger is set (step 5 of A has a fill without trigger). */
 Engine *e=fresh();e->mti_sequence=q;mti_apply(e,&m);Lane *l=&e->lane[0];
 CHECK(l->fill==(0x5u|(0x4u<<16))&&l->f[4]==64&&l->swing==125&&l->fill_rate==253&&l->f[3]==0&&!l->triplet,"import lane fill %x vel %d",l->fill,l->f[4]);
 done(e);
}
static void state(void){
 static char s[32768],t[32768];Engine *e=fresh(),*u=fresh();
 for(int i=0;i<LANES;i++){Lane *l=&e->lane[i];l->swing=i*60;l->fill_rate=200+i*37;l->triplet=i&1;l->f[3]=1+(i&1);l->fill=0xffffffffu>>i;}
 /* every step value set on 16 lanes (A/B variants: see variations134 test, 17534 bytes + GROOVE1 < 400) */
 for(int i=0;i<LANES;i++)for(int k=0;k<32;k++){e->lane[i].values[k][1]=127;e->lane[i].values[k][2]=100;e->lane[i].values[k][3]=8;e->lane[i].values[k][4]=150;e->lane[i].gates[k]=95;}
 int len=write_evolution(e,s,sizeof s);CHECK(len>0&&strstr(s,"GROOVE1 "),"write groove (%d)",len);
 CHECK(read_evolution(u,s),"read groove");
 int same=1;for(int i=0;i<LANES;i++){Lane *a=&e->lane[i],*b=&u->lane[i];same&=a->swing==b->swing&&a->fill_rate==b->fill_rate&&a->triplet==b->triplet&&a->fill==b->fill&&a->f[3]==b->f[3];}
 CHECK(same,"groove round-trip");
 printf("  state with GROOVE1 on 16 lanes: %d bytes (chunk 32768)\n",len);
 /* A 1.4.1 state (no GROOVE1) loads with the defaults. */
 Engine *g=fresh();int n=write_evolution(g,t,sizeof t);CHECK(n>0&&!strstr(t,"GROOVE1"),"default state has no GROOVE1");
 CHECK(read_evolution(u,t)&&u->lane[3].swing==0&&u->lane[3].fill_rate==200&&!u->lane[3].triplet&&!u->lane[3].fill,"old state defaults");
 /* Malformed : atomic rejection. */
 char *p=strstr(s,"GROOVE1 ");CHECK(p!=NULL,"marker");Lane before=u->lane[0];
 memcpy(t,s,sizeof t);p=strstr(t,"GROOVE1 ")+8;p[0]='9';p[1]='9';p[2]='9';p[3]='9'; /* swing > 1000 */
 CHECK(!read_evolution(u,t)&&!memcmp(&before,&u->lane[0],sizeof before),"malformed groove rejected atomically");
 done(e);done(u);done(g);
}
static void qlink(void){
 Engine *e=fresh();char b[64];put(e,"edit_view",0);
 static const char *names[7]={"1/32","1/16T","1/16","1/8T","1/8","1/4","1/2"};
 for(int r=0;r<7;r++){put(e,"sel_rate",r);get_param(e,"q7_display",b,sizeof b);CHECK(!strcmp(b,names[r]),"q7 %d shows %s",r,b);}
 put(e,"sel_rate",3);CHECK(e->lane[0].f[3]==2&&e->lane[0].triplet==1,"1/8T");
 put(e,"sel_division",1);CHECK(e->lane[0].f[3]==1&&!e->lane[0].triplet,"DIVISION change clears triplet");
 put(e,"sel_rate",1);put(e,"sel_division",1);CHECK(e->lane[0].triplet==1,"same DIVISION value keeps triplet");
 set_param(e,"q7","127");get_param(e,"q7_display",b,sizeof b);CHECK(!strcmp(b,"1/2"),"q7 max %s",b);
 done(e);
}
int main(void){
 /* Velocity 64 / 127, no groove : same as before but 64. */
 scheduler_case("plain 1/16",1,0,0,200,0,0x1111u,16);
 scheduler_case("swing 25% 1/16",1,0,250,200,0,0x0101u,16);
 scheduler_case("swing 100% 1/8",2,0,1000,200,0,0,16);
 scheduler_case("fill 2.53 1/16",1,0,0,253,0x2222u,0x0202u,16);
 scheduler_case("fill 2.1 + swing 30%",1,0,300,210,0xffffu,0x00ffu,16);
 scheduler_case("fill 8 swing 87.8% 1/32",0,0,878,800,0xaaaau,0x5555u,16);
 scheduler_case("1/8T fill 3.7 swing 14%",2,1,140,370,0x0f0fu,0x3333u,12);
 scheduler_case("1/16T fill 6.2, 10 steps",1,1,55,620,0x155u,0x2au,10);
 scheduler_case("32 steps fill 4 swing 8.8%",1,0,88,400,0x80402010u,0x01010101u,32);
 reader();state();qlink();
 printf("%s πClideaN 1.4.2 groove : vélocité 64/127, swing, FILL exact, triolets, blocs 240/97, lecteur, état GROOVE1, Q-Link DIVISION (%d échec%s)\n",fails?"FAIL":"PASS",fails,fails>1?"s":"");
 return fails!=0;
}
