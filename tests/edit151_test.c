/* 1.5.1 : outils TRIG / ACCENT / FILL / SELECT, CLEAR STEP, ancien RATCHET lu comme roulement. Pas d'accès matériel. */
#define main previous_mod_main
#include "mod_engine_test.c"
#undef main
static void tools(void){
 Engine *e=fresh();Lane *l=&e->lane[0];l->f[0]=8;l->f[1]=0;l->f[2]=0;pattern(l);put(e,"edit_tool",1);
 assert(e->edit_view==0&&edit_mode(e)==1);put(e,"step_press2",1);assert(effective_hit(l,2)&&step_kind(l,2)==1);put(e,"step_press2",1);assert(!effective_hit(l,2));
 put(e,"edit_tool",2);put(e,"step_press3",1);assert(effective_hit(l,3)&&l->values[3][1]==127&&step_kind(l,3)==2);put(e,"step_press3",1);assert(effective_hit(l,3)&&l->values[3][1]<0&&step_kind(l,3)==1);
 put(e,"edit_tool",3);put(e,"step_press4",1);assert(effective_hit(l,4)&&(l->fill>>4&1)&&step_kind(l,4)==3);put(e,"step_press4",1);assert(effective_hit(l,4)&&!(l->fill>>4&1));
 put(e,"edit_tool",2);put(e,"step_press5",1);put(e,"edit_tool",3);put(e,"step_press5",1);assert(step_kind(l,5)==4);
 put(e,"edit_tool",0);assert(e->edit_view==1&&edit_mode(e)==0);Lane before=*l;put(e,"step_press6",1);assert(e->step==6&&!memcmp(&before,l,sizeof before));
 put(e,"edit_view",0);assert(edit_mode(e)==1);put(e,"edit_view",1);assert(edit_mode(e)==0);
 /* CLEAR STEP : réglages remis, coup + accent + roulement gardés */
 put(e,"step_press5",1);put(e,"step_gate",80);put(e,"step_prob",40);assert(step_custom_shown(l,5));put(e,"erase_values",1);assert(l->gates[5]<0&&l->values[5][2]<0&&l->values[5][1]==127&&effective_hit(l,5)&&(l->fill>>5&1)&&!step_custom_shown(l,5));
 /* RATCHET et DECAY ignorés */
 put(e,"step_ratchet",4);put(e,"step_decay",30);assert(l->values[5][3]<0&&l->values[5][4]<0);done(e);
 puts("PASS 1.5.1 outils TRIG/ACCENT/FILL/SELECT, CLEAR STEP, RATCHET/DECAY ignorés");}
static void legacy_ratchet(void){
 Engine *e=fresh(),*t=fresh();char st[32768];Lane *l=&e->lane[0];l->f[0]=4;l->f[1]=4;pattern(l);l->values[1][3]=3;l->values[1][4]=70;
 assert(step_fill(l,1)&&step_kind(l,1)==3&&lane_ratchets(l));
 int n=write_evolution(e,st,sizeof st);assert(n>0&&read_evolution(t,st));assert(!memcmp(e->lane,t->lane,sizeof e->lane)); /* état relu tel quel */
 put(e,"edit_tool",3);put(e,"step_press1",1);assert(l->values[1][3]<0&&l->values[1][4]<0&&!(l->fill>>1&1)&&step_kind(l,1)==1); /* normalisé puis retiré */
 done(e);done(t);puts("PASS 1.5.1 ancien RATCHET relu comme roulement, normalisé à l'édition");}
static void fill_midi(void){
 Engine *e=fresh();for(int i=1;i<16;i++)e->lane[i].f[12]=1;Lane *l=&e->lane[0];l->f[0]=4;l->f[1]=4;pattern(l);
 int budget=EVENTS;ns=0;assert(span(e,0,.25,120,1,INFINITY,&budget));int plain=ns;
 put(e,"edit_tool",3);put(e,"step_press0",1);assert(l->fill&1);ns=0;budget=EVENTS;assert(span(e,0,.25,120,2,INFINITY,&budget));assert(ns>plain);
 done(e);printf("PASS 1.5.1 FILL produit un roulement (%d -> %d évènements)\n",plain,ns);}
static void groove_levels(void){  /* BANK règle les 16 lignes, la page de ligne règle la ligne choisie, BANK affiche MIXED */
 Engine *e=fresh(),*t=fresh();char b[64],st[32768];
 set_param(e,"mod_trace1_16","300");for(int i=0;i<16;i++)assert(e->lane[i].swing==300);get_param(e,"mod_trace1_16_display",b,sizeof b);assert(!strcmp(b,"30.0 %"));
 put(e,"line_select16",3);set_param(e,"mod_trace1_24","500");set_param(e,"mod_trace1_25","400");
 for(int i=0;i<16;i++){assert(e->lane[i].swing==(i==3?500:300));assert(e->lane[i].fill_rate==(i==3?400:200));}
 get_param(e,"mod_trace1_16_display",b,sizeof b);assert(!strcmp(b,"MIXED"));get_param(e,"mod_trace1_17_display",b,sizeof b);assert(!strcmp(b,"MIXED"));
 get_param(e,"mod_trace1_24_display",b,sizeof b);assert(!strcmp(b,"50.0 %"));get_param(e,"mod_trace1_25_display",b,sizeof b);assert(!strcmp(b,"4.00 x"));
 get_param(e,"mod_trace1_24",b,sizeof b);assert(!strcmp(b,"500"));
 int n=write_evolution(e,st,sizeof st);assert(n>0&&read_evolution(t,st));for(int i=0;i<16;i++)assert(t->lane[i].swing==e->lane[i].swing&&t->lane[i].fill_rate==e->lane[i].fill_rate);
 set_param(e,"mod_trace1_17","300");for(int i=0;i<16;i++)assert(e->lane[i].fill_rate==300);get_param(e,"mod_trace1_17_display",b,sizeof b);assert(!strcmp(b,"3.00 x"));
 set_param(e,"mod_trace1_23","0");assert(e->lane[3].swing==500); /* IMPORT KIT n'est pas pris par BANK */
 done(e);done(t);puts("PASS 1.5.1 SWING / FILL RATE : motif sur BANK (MIXED), ligne sur sa page");}
int main(void){tools();legacy_ratchet();fill_midi();groove_levels();return 0;}
