
#include <bits/stdc++.h>
#include <cassert>
using namespace std;
typedef unsigned U;
const int N=59049;
const char*X2="5z]&gqtyfr$(we4{WP)H-Zn,[%\\3dL+Q;>U!pJS72FhOA1CB6v^=I_0/8|jsb9m<.TVac`uY*MK'X~xDl}REokN:#?G\"i@";
int m[N];char src[N+1];mt19937 rng(1);
const int OPS[8]={4,5,23,39,40,62,68,81};
static int c5[243][243];
int crz0(int a,int d){static const int t[3][3]={{1,0,0},{1,0,2},{2,2,1}};int r=0,p=1;for(int i=0;i<5;i++){r+=t[d%3][a%3]*p;a/=3;d/=3;p*=3;}return r;}
inline int crz(int a,int d){return c5[a/243][d/243]*243+c5[a%243][d%243];}
inline int rot(int d){return d/3+d%3*19683;}
int ch(int op,int a){return 33+((op-33-a)%94+94)%94;}
int A=0,C=0,D=0;
void ex(int op){ // emit one instruction at C and simulate
  int v=ch(op,C);src[C]=v;m[C]=v;
  if(op==4)C=m[D]; else if(op==39)A=m[D]=rot(m[D]);else if(op==40)D=m[D];else if(op==62)A=m[D]=crz(A,m[D]);
  if(m[C]<33||m[C]>126){printf("enc fail C=%d\n",C);exit(1);}
  m[C]=X2[m[C]-33];C++;D=(D+1)%N;
}
int main(int c,char**v){
  setbuf(stdout,0);int K=atoi(v[1]);rng.seed(atoi(v[2]));
  for(int a=0;a<243;a++)for(int d=0;d<243;d++)c5[a][d]=crz0(a,d);
  FILE*f=fopen("target.txt","r");int S;fscanf(f,"%d",&S);int n=N-S;const int S0=S;int L122=0;const int slack=atoi(v[4]);
  vector<vector<int>>T(n);for(auto&t:T){int k;fscanf(f,"%d",&k);t.resize(k);for(int&x:t)fscanf(f,"%d",&x);}fclose(f);
  string text;{ifstream g("frame.txt");stringstream ss;ss<<g.rdbuf();text=ss.str();}
  // ---- bootstrap: build pointer S-1 at cell 122
  vector<int> bc;int m0[N];
  for(;;){
    for(int a=0;a<127;a++){src[a]=ch(OPS[rng()%8],a);} src[49]=126;src[0]='(';
    for(int a=1;a<9;a++)src[a]=ch(68,a);src[9]=ch(4,9);
    for(int a=0;a<127;a++)m[a]=src[a];
    int s50=src[50],s123=src[123];
    if(s50<95||s50>119||s123<100||s123>117)continue;
    bool ok=false;
    for(int tries=0;tries<200000&&!ok;tries++){
      int w[127];memcpy(w,m,sizeof w);int a=0,d=s50+1;bc.clear();bc.push_back(40);
      for(int r=0;r<7&&!ok;r++){
        for(;d<=122;d++){int o=rng()%3;if(o==1){a=w[d]=rot(w[d]);bc.push_back(39);}else if(o==2){a=w[d]=crz(a,w[d]);bc.push_back(62);}else bc.push_back(68);}
        if(w[122]<=S0-1&&w[122]>=S0-1-slack){ok=true;L122=w[122];break;}
        bc.push_back(40);d=s123+1;
      }
    }
    if(ok)break;
  }
  S=L122+1;T.insert(T.begin(),S0-S,vector<int>());n=N-S;printf("pointer %d pad %d\n",L122,S0-S);
  A=C=D=0;memset(m,0,sizeof m);for(int a=0;a<127;a++)m[a]=src[a];
  {int op9[10]={40,68,68,68,68,68,68,68,68,4};for(int i=0;i<10;i++){char keep=src[C];ex(op9[i]);(void)keep;}}
  assert(C==127&&D==50);
  for(int o:bc)ex(o);
  assert(D==123&&m[122]==S-1&&m[0]==121);
  ex(40);while(D!=122)ex(68);ex(40);assert(D==S);
  printf("bootstrap ends C=%d\n",C);
  // ---- solve region: beam of accumulator vectors, exact per-cell reachability
  struct Nd{int A[16];int par;unsigned char init;signed char op[16];};
  const int W=atoi(v[5]);
  vector<vector<Nd>> pop(n);
  {for(int q=0;q<8;q++){Nd z;z.par=-1;z.init=ch(OPS[q],S);int x=z.init;for(int j=0;j<K;j++){x=rot(x);z.A[j]=x;z.op[j]=1;}pop[0].push_back(z);}}
  vector<char> isT(N);double fsum=0;long fcnt=0;int minpop=1e9;
  for(int i=1;i<n;i++){
    for(int t:T[i])isT[t]=1;
    auto&P=pop[i-1];int np=P.size();int M=1500;static int hard=-1,deaths=0;const int want=i<=hard?atoi(v[6])*6:atoi(v[6]);int aliveN=0,q0=0,tried=0;
    vector<vector<Nd>> R(np);unsigned base=rng();
    for(q0=0;q0<np&&aliveN<want;q0+=240){int q1=min(np,q0+240);tried=q1;
    #pragma omp parallel
    {
      static thread_local vector<int> st;static thread_local vector<double> cnt;static thread_local int stamp;
      if(st.empty()){st.assign((K+1)*N,0);cnt.assign((K+1)*N,0);stamp=0;}
      vector<vector<int>> F(K+1);
      #pragma omp for schedule(dynamic,1) reduction(+:fsum,fcnt,aliveN)
      for(int q=q0;q<q1;q++){
        mt19937 rg(base+q*7919u);stamp++;for(auto&f:F)f.clear();const int*A_=P[q].A;
        for(int z=0;z<8;z++){int x=ch(OPS[z],S+i);st[x]=stamp;F[0].push_back(x);}
        for(int j=0;j<K;j++){int*s=&st[(j+1)*N];for(int x:F[j]){int y[3]={x,rot(x),crz(A_[j],x)};for(int e:y)if(s[e]!=stamp){s[e]=stamp;F[j+1].push_back(e);}}}
        fsum+=F[K].size();fcnt++;
        double tot=0;
        for(int x:F[K]){double c_=T[i].empty()||isT[x]?1:0;cnt[K*N+x]=c_;tot+=c_;}
        if(tot==0)continue;aliveN++;
        for(int j=K-1;j>=0;j--)for(int x:F[j]){double*n_=&cnt[(j+1)*N];cnt[j*N+x]=n_[x]+n_[rot(x)]+n_[crz(A_[j],x)];}
        for(int e=0;e<max(300,min(M,8*W/np));e++){
          double s=0;for(int x:F[0])s+=cnt[x];double u=(rg()/4294967296.0)*s;int x=F[0].back();
          for(int y:F[0]){if(cnt[y]<=0)continue;x=y;if(u<cnt[y])break;u-=cnt[y];}
          Nd z;z.par=q;z.init=x;
          for(int j=0;j<K;j++){double*n_=&cnt[(j+1)*N];int y1=rot(x),y2=crz(A_[j],x);double c0=n_[x],c1=n_[y1],c2=n_[y2],w=(rg()/4294967296.0)*(c0+c1+c2);
            int o=w<c0?0:w<c0+c1?1:2;if(o==2&&c2<=0)o=c1>0?1:0;if(o==1&&c1<=0)o=c0>0?0:2;if(o==0&&c0<=0)o=c1>0?1:2;
            z.op[j]=o;z.A[j]=o==0?A_[j]:o==1?y1:y2;if(o)x=z.A[j];}
          R[q].push_back(z);
        }
      }
    }}
    for(int t:T[i])isT[t]=0;
    vector<Nd> al;int alive=0;for(auto&r:R){alive+=!r.empty();al.insert(al.end(),r.begin(),r.end());}
    minpop=min(minpop,alive);
    if(al.empty()){deaths++;printf("beam died at %d target %d; backing up (%d)\n",i,T[i][0],deaths);if(deaths>400)return 1;static int lastd=-100,rep=0;if(abs(i-lastd)<25)rep++;else rep=0;lastd=i;hard=max(hard,i+5);i=max(1,i-10-(int)(rng()%(30+25*rep)));for(int z=i;z<n;z++)pop[z].clear();i--;continue;}
    shuffle(al.begin(),al.end(),rng);if((int)al.size()>W)al.resize(W);
    pop[i]=al;
    if(i%100==0)printf("cell %d alive %d/%d minalive %d reach %.0f\n",i,alive,tried,minpop,fsum/fcnt),minpop=1e9;
  }
  vector<array<signed char,20>> ops(n);vector<int> init(n);
  for(int i=n-1,q=0;i>=0;i--){auto&z=pop[i][q];init[i]=z.init;for(int j=0;j<K;j++)ops[i][j]=z.op[j];q=z.par;}
  pop.clear();printf("solved\n");
  for(int i=0;i<n;i++)src[S+i]=m[S+i]=init[i];
  for(int j=0;j<K;j++){
    assert(D==S);
    for(int i=0;i<n;i++)ex(ops[i][j]==1?39:ops[i][j]==2?62:68);
    assert(D==0);
    if(j<K-1){ex(40);assert(D==122);ex(40);}
  }
  for(int i=0;i<n;i++)if(!T[i].empty()&&!count(T[i].begin(),T[i].end(),m[S+i])){printf("mismatch %d\n",i);return 1;}
  printf("passes end C=%d, room %d\n",C,S-C);
  // ---- print static frame: beam over (k,A), D and C advance together
  ex(68);
  struct St{int k,A,par;char op;};
  vector<vector<St>> L;L.push_back({{0,A,-1,0}});int d=D,best=-1;
  int d0=D,Lk=text.size();
  for(int t=0;;t++,d++){
    vector<St>nx;unordered_set<long> seen;auto&cu=L.back();
    for(int i=0;i<(int)cu.size();i++)if(cu[i].k==Lk){best=i;break;}
    if(best>=0)break;
    auto add=[&](int k,int a,int p,char o){long key=(long)k*N+a;if(seen.insert(key).second)nx.push_back({k,a,p,o});};
    for(int i=0;i<(int)cu.size();i++){St s=cu[i];
      if((s.A&255)==(unsigned char)text[s.k])add(s.k+1,s.A,i,5);
      if(d!=122){int a=rot(m[d]);add(s.k,a,i,39);a=crz(s.A,m[d]);add(s.k,a,i,62);}
      add(s.k,s.A,i,68);}
    shuffle(nx.begin(),nx.end(),rng);
    if(nx.size()>3000){nth_element(nx.begin(),nx.begin()+3000,nx.end(),[](const St&a,const St&b){return a.k>b.k;});nx.resize(3000);}
    L.push_back(nx);
    if(C+t>S-100){printf("print too long k=%d/%d\n",nx[0].k,Lk);return 1;}
  }
  vector<int> po;for(int t=L.size()-1,i=best;t>0;t--){po.push_back(L[t][i].op);i=L[t][i].par;}
  reverse(po.begin(),po.end());for(int o:po)ex(o);
  while(m[D]>121||m[D]<33)ex(68);
  ex(40);while(D!=122)ex(68);ex(40);assert(D==S);while(D!=S0+1)ex(68);
  printf("print %zu ops for %d chars, start jump at C=%d (<%d)\n",po.size(),Lk,C,S);
  if(C>=S)return 1;
  ex(4);
  for(int a=0;a<N;a++)if(!src[a])src[a]=ch(68,a);
  f=fopen(v[3],"w");for(int a=0;a<N;a++){fputc(src[a],f);if(a%100==99||a==N-1)fputc('\n',f);}fclose(f);
}
