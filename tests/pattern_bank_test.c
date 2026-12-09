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

typedef struct {double beat;int vel;} Ev;
/* Note-ons of lane 0, in beats from the first event (120 bpm : 2 beats per second). */
static int capture(Engine *e,int frames,double beats,Ev *out,int cap){
 ns=removed=0;double span=frames*120/60./48000;for(double p=0;p<beats;p+=span)song_pos(e,p,120,1,frames);
 int n=0;double t0=-1;
 for(int k=0;k<ns&&n<cap;k++){const snd_seq_event_t *v=&sent[k];if(v->type!=SND_SEQ_EVENT_NOTEON||!v->data.note.velocity)continue;
  double t=v->time.time.tv_sec+v->time.time.tv_nsec*1e-9;if(t0<0)t0=t;out[n].beat=(t-t0)*2;out[n].vel=v->data.note.velocity;n++;}
 return n;
}
static void import_two_patterns(Engine *e){
 char input[8192];
 int n=snprintf(input,sizeof input,"MicroTonicPresetV3: { Pattern = a StepRate = 1/16 Swing = 0 FillRate = 2.5 Patterns: {");
 for(int k=0;k<2;k++){
  n+=snprintf(input+n,sizeof input-n,"%c: { Length = 4 Chained = %s ",'a'+k,k?"false":"true");
  for(int row=1;row<=8;row++)
   n+=snprintf(input+n,sizeof input-n,"%d: { Triggers = %s Accents = %s Fills = ---- } ",row,row==1?"#---":"----",k?"#---":"----");
  n+=snprintf(input+n,sizeof input-n,"} ");
 }
 snprintf(input+n,sizeof input-n,"} }");
 assert(mt_parse_sequence(input,strlen(input),&e->mti_sequence));
 assert(e->mti_sequence.pattern[0].chained&&!e->mti_sequence.pattern[1].chained);
 e->bank_import=1;e->mti_dialog=2;put(e,"name15",1);
 assert(e->bank_used==3&&e->bank_chain==1&&e->bank_current==0);
 assert(e->lane[0].f[4]==64&&e->patterns[1].line[0].values[0][1]==128);
}
int main(void){
 static char state[196608],roundtrip[196608];
 Engine *e=fresh();import_two_patterns(e);
 int note0=note(e,0);e->lane[0].auto_rotate=1;e->lane[0].shift=2;
 variation_copy(e);assert(e->variation_ready&1);
 put(e,bank_keys[BK_SELECT],1);assert(e->bank_current==1&&e->lane[0].values[0][1]==127&&!(e->variation_ready&1));
 assert(note(e,0)==note0&&e->lane[0].auto_rotate&&e->lane[0].shift==2);
 put(e,bank_keys[BK_SELECT],0);assert(e->bank_current==0&&(e->variation_ready&1));
 put(e,bank_keys[BK_COPY],1);put(e,bank_keys[BK_SELECT],2);put(e,bank_keys[BK_PASTE],1);
 assert(e->bank_used==7&&e->lane[0].values[0][0]==1);
 put(e,bank_keys[BK_CLEAR],1);assert(e->lane[0].values[0][0]==-1&&e->lane[0].f[1]==0);
 put(e,bank_keys[BK_SELECT],0);
 assert(write_evolution(e,state,sizeof state)>0&&strstr(state,"BANK1 "));
 Engine *u=fresh();assert(read_evolution(u,state));
 assert(write_evolution(u,roundtrip,sizeof roundtrip)>0&&!strcmp(state,roundtrip));
 strcpy(roundtrip,state);strstr(roundtrip,"BANK1 ")[6]='9';assert(!read_evolution(u,roundtrip));
 assert(u->bank_current==0&&u->bank_used==7);
 done(u);done(e);

 e=fresh();import_two_patterns(e);picn_engine_context(e,0,0,0,48000);
 snd_seq_queue_status_malloc(&e->queue_status);
 { /* 1.5.0 : chaîne A>B de 1 temps par motif ; le prochain motif s'allume sur la première moitié du temps */
  int seen[2][13]={{0}};double span=240*120/60./48000;
  for(double p=0;p<4;p+=span){song_pos(e,p,120,1,240);char v[16];get_param(e,bank_keys[BK_NEXT],v,sizeof v);seen[e->bank_current][atoi(v)]=1;}
  assert(seen[0][1]&&seen[0][12]&&!seen[0][0]&&seen[1][0]&&seen[1][12]&&!seen[1][1]);
  song_pos(e,4,120,0,240);assert(e->bank_next_shown==12);put(e,bank_keys[BK_NEXT],1);assert(e->bank_chain==1);
  snd_seq_queue_status_free(e->queue_status);e->queue_status=NULL;done(e);e=fresh();import_two_patterns(e);picn_engine_context(e,0,0,0,48000);snd_seq_queue_status_malloc(&e->queue_status);
 }
 Ev got[16];int count=capture(e,240,2.1,got,16);
 assert(count>=3&&got[0].vel==64&&got[1].vel==127&&got[2].vel==64);
 assert(fabs(got[1].beat-1)<1e-6&&fabs(got[2].beat-2)<1e-6);
 snd_seq_queue_status_free(e->queue_status);e->queue_status=NULL;done(e);
 puts("PASS BANK import, chain playback timestamps, A/B, copy/paste/clear, routing, rotation and atomic project round trip");
 return 0;
}
