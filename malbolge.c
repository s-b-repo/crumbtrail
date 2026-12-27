
/* Malbolge interpreter (reference semantics) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static const char *X2="5z]&gqtyfr$(we4{WP)H-Zn,[%\\3dL+Q;>U!pJS72FhOA1CB6v^=I_0/8|jsb9m<.TVac`uY*MK'X~xDl}REokN:#?G\"i@";
static int m[59049];
static int crz(int a,int d){static const int t[3][3]={{1,0,0},{1,0,2},{2,2,1}};int r=0,p=1;for(int i=0;i<10;i++){r+=t[d%3][a%3]*p;a/=3;d/=3;p*=3;}return r;}
int main(int c_,char**v){
  int A=0,C=0,D=0;
  if(c_<2){fprintf(stderr,"usage: malbolge file.mal\n");return 2;}
  if(!strcmp(v[1],"-t")){ /* test: raw target image */
    FILE*f=fopen(v[2],"r");int s;if(fscanf(f,"%d",&s)!=1)return 2;
    for(int a=s;a<59049;a++){int n,x=0;if(fscanf(f,"%d",&n)!=1)return 2;if(!n)x=rand()%59049;for(int i=0;i<n;i++){int y;if(fscanf(f,"%d",&y)!=1)return 2;if(!i||rand()%(i+1)==0)x=y;}m[a]=x;}
    fclose(f);D=s+1;C=100;m[100]=33+((4-33-100)%94+94)%94;
  }else{
    FILE*f=fopen(v[1],"r");int ch,i=0;if(!f){perror(v[1]);return 2;}
    while((ch=getc(f))!=EOF){ if(ch==' '||(ch>=9&&ch<=13))continue;
      int k=(ch+i)%94; if(ch<33||ch>126||!(k==4||k==5||k==23||k==39||k==40||k==62||k==68||k==81)){fprintf(stderr,"invalid character at %d\n",i);return 1;}
      if(i==59049){fprintf(stderr,"source too long\n");return 1;} m[i++]=ch;}
    fclose(f); if(i<2)return 1; for(;i<59049;i++)m[i]=crz(m[i-1],m[i-2]);
  }
  for(;;){
    if(m[C]<33||m[C]>126){fflush(stdout);fprintf(stderr,"\nstuck: C=%d mem=%d D=%d\n",C,m[C],D);return 3;}
    switch((m[C]+C)%94){
      case 4:C=m[D];break; case 5:putchar(A&255);break;
      case 23:{fflush(stdout);int x=getchar();A=x==EOF?59048:x;break;}
      case 39:A=m[D]=m[D]/3+m[D]%3*19683;break; case 40:D=m[D];break;
      case 62:A=m[D]=crz(A,m[D]);break; case 81:fflush(stdout);return 0;}
    if(m[C]<33||m[C]>126){fflush(stdout);fprintf(stderr,"\nstuck: C=%d mem=%d D=%d\n",C,m[C],D);return 3;}
    m[C]=X2[m[C]-33]; C=C==59048?0:C+1; D=D==59048?0:D+1;
  }
}
