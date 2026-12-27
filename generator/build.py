
import random,sys,itertools,json
from collections import deque
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
SREG=int(sys.argv[2]) if len(sys.argv)>2 else 55400
OPN=dict(J=4,OUT=5,IN=23,R=39,M=40,O=62,H=81)
def tr(n): return [n//3**i%3 for i in range(10)]
def un(t): return sum(x*3**i for i,x in enumerate(t))
C0,C1,C2=0,29524,59048
def swap01(n): return un([{0:1,1:0,2:2}[x] for x in tr(n)])
def code12(ch):   # {1,2} trits, stable under A=C0
    c=[un([1+(b>>i&1) for i in range(10)]) for b in range(1024)]
    return random.choice([x for x in c if x%256==ord(ch)])
def bits(t9_0): return un(t9_0)
# ---------- maze
def mk():
    while 1:
        E=[('v',r,c) for r in range(3) for c in range(7)]+[('h',r,c) for r in range(4) for c in range(6)]
        def mir(e): return ('v',e[1],6-e[2]) if e[0]=='v' else ('h',e[1],5-e[2])
        prs=list({frozenset((e,mir(e))) for e in E}); prs.sort(key=lambda s:sorted(s)); random.shuffle(prs)
        rem=set()
        for p in prs:
            if len(rem)+len(p)<=9: rem|=p
        if len(rem)!=9: continue
        t=set((2*r+1,2*c+1) for r in range(4) for c in range(7))
        for e in E:
            if e not in rem: t.add((2*e[1]+2,2*e[2]+1) if e[0]=='v' else (2*e[1]+1,2*e[2]+2))
        def nb(a): return [(a[0]+d,a[1]+f) for d,f in((-1,0),(0,-1),(1,0),(0,1)) if (a[0]+d,a[1]+f) in t]
        if min(len(nb(a)) for a in t)<2: continue
        s={(7,7)};q=[(7,7)]
        while q:
            for b in nb(q.pop()):
                if b not in s: s.add(b);q.append(b)
        if len(s)==64: return sorted(t)
tiles=mk(); ts=set(tiles)
DIRS=dict(u=(-1,0),l=(0,-1),d=(1,0),r=(0,1))
P0,G10,G20=(7,7),(1,1),(1,13)
blank=[P0,G10,G20,(7,6) if (7,6) in ts else (6,7)]
assert all(b in ts for b in blank)
# ---------- ids
def mkid(t7,t6,b6): return un([1+(b6>>i&1) for i in range(6)]+[t6,t7,2,2])
tid={t:mkid(2,1,i) for i,t in enumerate(tiles)}
def xm(a,b): return un([0 if x==y else 2 for x,y in zip(tr(a),tr(b))])
W0=mkid(1,2,0)
UN=[mkid(2,2,i) for i in range(10)]; TN=[mkid(2,2,10+i) for i in range(6)]
e02=[un([2*(b>>i&1) for i in range(10)]) for b in range(1024)]
pel=[x for x in e02 if x%256==46]; bla=[x for x in e02 if x%256==32]
opts=[(p,b) for p in pel for b in bla]
def xor12(v,m): return un([ (3-x if y==2 else x) for x,y in zip(tr(v),tr(m))])
cand=[]
for p,b in opts:
    for z in range(1024):
        j=un([1+(z>>i&1) for i in range(10)])
        x,y=tr(xor12(j,p)),tr(xor12(j,b))
        def okj(t): return t[9]==t[8]==2 and ((t[7],t[6])==(2,2) and (t[5],t[4])!=(1,1) and un(t)<59040 or (t[7],t[6],t[5])==(1,1,1)) and un(t)>SREG+10
        if okj(x) and okj(y): cand.append((p,b,j))
print('JT options',len(opts),len(cand)); TP,TB,J0=random.choice(cand)
EAT1=un([0 if (x,y)==(0,2) else 2 for x,y in zip(tr(TP),tr(TB))]);EAT2=un([1 if (x,y)==(2,0) else 2 for x,y in zip(tr(TP),tr(TB))])
# K0 trits 9..0 = 2 2 1 1 2 1 1 1 1 1
K0=un([1]*5+[2,1,1,2,2]); KWIN=un([0]*5+[2,1,1,2,2])
# ---------- DSL: block=list of atoms ; atom=(label or None,[words])
blocks=[];cur=None;snips={}
def block(label): 
    global cur;cur=[];blocks.append(cur);cur.append([[label],[]])
def at(*w): cur.append([[],list(w)])
def lab(l): cur.append([[l],[]])
def c(s): snips.setdefault(s,s.rstrip('0123456789_') if 0 else None);return('c',s)
def r(s): snips.setdefault(s,None);return('r',s)
def p(l): return('p',l)
X=None
def rotc(k): at(c('R'),k,r('R'))
def opc(v): at(c('O'),v,r('O'))
def out(): at(c('OUT'),X,r('OUT'))
def put(s):
    for ch in s: rotc(C0);opc(code12(ch));out()
def goto(l): at(c('M'),p(l))
def rM(): at(r('M'))
def rV(): at(r('V'),X,X,X,X)
FIELDS=['row','c1','c2','T','u','l','d','r','F']
sites={}   # sub -> list of (flag,label)
def newsite(sub,pool):
    L=sites.setdefault(sub,[]);f='F'+pool+str(len(L));l='%s_ret%d'%(sub,len(L));L.append((f,l));return f,l
def call(sub,pool,entry):
    f,l=newsite(sub,pool);at(r(f));goto(entry);lab(l);return f
def visit(var,ops,A=C1,load=True):
    if load: rotc(A)
    for o in ops: at(r('Of'+o))
    call('TAIL','A',var+'_jmp')
    for o in ops: at(r('Of'+o))
def opv(var): call(var+'_op','A',var+'_op')
def chain(sub):
    for f,l in sites[sub]: at(c(f),p(l),r(f))
late=[]
def var(name,init):
    def g():
        block(name+'_jmp');cur[-1][0].append(name+'_jmp') if 0 else None
        at(r('M'),c('V'),r('M'),c('O'),init) ; at(r('O'))
        extra[name]=1
        chain(name+'_op')
    late.append(g)
extra={}
def draw(E):
    n={'P':(1,0),'G1':(0,1),'G2':(0,0)}[E]
    for s in 'abc':
        if n[0]: at(r('FS'+s+'1'))
        if n[1]: at(r('FS'+s+'2'))
    call('DRAW','D','DRAW')
def glyph(E,ch): draw(E);rotc(C0);opc(code12(ch));out()
def erase(E): draw(E);visit(E,['T']);out()
# ---------- main
block('START');goto('READ')
block('READ');rM();put('\x1b[H')
at(c('IN'),X,r('IN'));opv('K')
def kj(): 
    f=call('KRET','A','K_jmp');return f
fk=kj();kj()
erase('P');erase('G2')
visit('P',['F'],C1);visit('P',['F'],C2);visit('P',['F'],C0)
kj()
visit('P',['F'])
for v,w in(('P','W1'),('P','W2'),('G2','W2'),('G2','G2'),('P','P')): visit(v,[]);opv(w)
kj()
call('RK','B','RK')
glyph('P','m')
def chk(w): call('WOK','A',w+'_jmp')
chk('W1')
erase('G1')
at(c('FX'),p('HUNT'));at(c('FY'),p('HUNT'));goto('HUNTED')
block('HUNT')
visit('G1',['F']);opv('W1');visit('G1',['F']);opv('G1');goto('HUNTED')
block('HUNTED');rM();glyph('G1','C');glyph('G2','S');chk('W2');chk('W1')
visit('P',['T']);opv('J');goto('J_jmp')
block('JP');rV();rotc(C1);opc(TP);opv('J')
rotc(C1);opc(EAT1);visit('P',['T'],load=False);rotc(C0);opc(EAT2);visit('P',['T'],load=False)
rotc(C1);at(r('NS'));at(r('FQ'));fu=call('NTAIL','A','U_jmp');at(r('NS'));at(r('FQ'));opv('U');goto('SHOW')
block('CARRY');rV();at(r('ND'));at(r('NS'));at(r('NS'));at(r(fu));opv('U')
rotc(C1);at(r('NS'));at(r('FQ'));ft=call('NTAIL','A','TE_jmp');at(r('NS'));at(r('FQ'));opv('TE');goto('SHOW')
block('SHOW');rM();put('\x1b[9H')
for v in('TE','U'): rotc(C0);at(r('ND'));call('NTAIL','A',v+'_jmp');at(r('ND'));out()
goto('READ')
block('JB');rV();rotc(C1);opc(TB);opv('J');goto('READ')
block('CAUGHT');put('\x1b[21HCAUGHT!');goto('END')
block('WIN');put('\x1b[21HYOU WIN!');goto('END')
block('INV');at(r('V'),X,X,X,X);at(r(fk));call('RK','B','RK');goto('READ')
block('QUIT');rV();put('\x1b[21HBYE');goto('END')
block('END');rM();put('\n');at(c('H'))
for d in DIRS: block('KEY'+d);rV();at(r('Of'+d));goto('KRET')
block('KRET');rM();chain('KRET')
block('RK');rM();rotc(C1);opv('K');rotc(C2);opv('K');rotc(C0);opv('K');rotc(C1);opc(swap01(K0));opv('K');chain('RK')
block('DRAW');rM();put('\x1b[1')
for s,f in zip('abc',FIELDS):
    if s=='b': put(';')
    # visit through selected entity
    rotc(C0);at(r('Of'+f));fl,l=newsite('TAIL','A');at(r(fl))
    at(c('FS'+s+'1'),p('P_jv'),r('FS'+s+'1'));at(c('FS'+s+'2'),p('G1_jv'),r('FS'+s+'2'));goto('G2_jmp')
    lab(l)
    # unused fallthrough leaves M toggled only through goto -> restored at X_jmp entry
    at(r('Of'+f));out()
put('H');chain('DRAW')
block('OKW');rV();chain('WOK')
block('TAIL');rM();rV()
for f in FIELDS: at(r('Of'+f))
chain('TAIL')
block('NTAIL');rM();rV();at(r('ND'));at(r('NS'));chain('NTAIL')
# tile records
dist={P0:(0,None)};q=deque([P0])
while q:
    a=q.popleft()
    for k,(y,x) in DIRS.items():
        b=(a[0]+y,a[1]+x)
        if b in ts and b not in dist: dist[b]=(dist[a][0]+1,a);q.append(b)
fixed={}
for t in tiles:
    lb='T%d_%d'%t;fixed[tid[t]+4]=p(lb);block(lb)
    col='%02d'%(t[1]+1)
    v=dict(row=code12(str(t[0]+1)),c1=code12(col[0]),c2=code12(col[1]),T=TB if t in blank else TP)
    for k,(y,x) in DIRS.items():
        b=(t[0]+y,t[1]+x);v[k]=xm(tid[t],tid[b]) if b in ts else 0
    v['F']=xm(tid[t],tid[dist[t][1]]) if dist[t][1] else 0
    for f in FIELDS: at(c('Of'+f),v[f])
    goto('TAIL')
def nodes(ids,name,last,lastl):
    for i,n in enumerate(ids):
        lb='N%s%d'%(name,i);fixed[n+4]=p(lb);block(lb)
        at(c('ND'),code12(str(i)));at(c('NS'),xm(n,ids[(i+1)%len(ids)]))
        if i==last: at(c('FQ'),p(lastl),r('FQ'))
        goto('NTAIL')
nodes(UN,'u',9,'CARRY');nodes(TN,'t',5,'WIN')
# in tens-WIN / CARRY paths M was not used by the node (FQ jumped)
for b in range(64): fixed[mkid(1,2,b)+4]=p('CAUGHTV' if b==0 else 'OKW')
fixed[xor12(J0,TP)+4]=p('JP');fixed[xor12(J0,TB)+4]=p('JB')
keys={'w':'u','a':'l','s':'d','d':'r','A':'u','B':'d','C':'r','D':'l','k':'u','j':'d','h':'l','l':'r'}
for k in range(243):
    ch=chr(k);l='KEY'+keys[ch] if ch in keys else 'QUIT' if ch=='q' else 'INV'
    fixed[KWIN+swap01(k)%243+4]=p(l)
assert len(fixed)==64+16+64+2+243,len(fixed)
block('CAUGHTV');rV();goto('CAUGHT1');block('CAUGHT1');rM();goto('CAUGHT2')
for b in blocks:
    if b[0][0]==['CAUGHT']: b[0][0]=['CAUGHT2'];b.insert(1,[[],[r('M')]])
blocks[-1:]=[] ;blocks[-1][-1][1]=[c('M'),p('CAUGHT2')]
for n,i in dict(P=tid[P0],G1=tid[G10],G2=tid[G20],W1=xor12(W0,xm(tid[P0],tid[G10])),W2=xor12(W0,xm(tid[P0],tid[G20])),K=K0,J=J0,U=UN[0],TE=TN[0]).items(): var(n,i)
for g in late: g()
# ---------- snippets
def armed0(s): return not(s.startswith('Of') or s in('ND','NS') or (s[0]=='F' and s not in('FX','FY')))
code={}
def kind(s):
    if s in('R','O','OUT','IN','H','M'): return s
    if s=='V': return 'V'
    return 'O' if s.startswith('Of') or s in('ND','NS') else 'M'
def cells(s,v):  # -> residue of first cell, list of cells
    k=kind(s)
    if k=='H': return None,['e','H']
    if k=='V': return (40-74-3)%94,['e','n','n',74,'n','n','n',70,'J']
    a=(OPN[k]-v)%94; val=v if armed0(s) else 144-v
    return (a-1)%94,['e',val,'J']
used={}
SIZE=59049
def free(a,n): return a>SREG+3 and a+n<=SIZE and all((x not in used) for x in range(a,a+n))
for a,w in fixed.items(): assert a>SREG+3,a; used[a]=w
saddr={}
for s in snips:
    ok=[]
    for v in((74,70)):
        r0,cl=cells(s,v)
        ok+=[(a,cl) for a in range(SREG+4,SIZE-10) if (r0 is None or a%94==r0) and free(a,len(cl))]
    # prefer most crowded surroundings (small holes)
    def score(o):
        a,cl=o;n=0;x=a-1
        while x not in used and n<40 and x>SREG: x-=1;n+=1
        x=a+len(cl)
        while x not in used and n<80 and x<SIZE: x+=1;n+=1
        return n
    a,cl=min(ok,key=lambda o:(score(o),random.random()))
    saddr[s]=a
    for i,x in enumerate(cl): used[a+i]=('k',x)
def words(s): return {'c':0}
def cv(s): return saddr[s]
def rv(s): return saddr[s]+(3 if s=='V' else 1)
# ---------- place blocks w/ splitting
labels={}
def gaps():
    g=[];a=SREG+4
    while a<SIZE:
        if a in used: a+=1;continue
        b=a
        while b<SIZE and b not in used: b+=1
        g.append([a,b-a]);a=b
    return g
def put_at(a,ws):
    for w in ws:
        assert a not in used
        if w is not None: used[a]=w
        else: used[a]=('x',)
        a+=1
    return a
# start block at S+1
split=0
todo=[]
for b in blocks:
    if b[0][0]==['START']: 
        a=put_at(SREG+1,[('c','M'),('p','READ')])
    else: todo.append(b)
todo.sort(key=lambda b:-sum(len(x[1]) for x in b))
G=gaps()
for b in todo:
    atoms=b;i=0;contin=None
    while i<len(atoms):
        rest=sum(len(x[1]) for x in atoms[i:]);pre=1 if contin else 0
        fit=[g for g in G if g[1]>=rest+pre]
        # never begin a continuation in the middle of nothing useful
        if fit: g=min(fit,key=lambda g:g[1])
        else:
            g=max(G,key=lambda g:g[1])
        a=g[0];end=g[0]+g[1]
        if contin: labels[contin]=a;a=put_at(a,[('r','M')])
        start=i
        while i<len(atoms):
            L,ws=atoms[i]
            need=len(ws);last=(sum(len(x[1]) for x in atoms[i:])+a<=end)
            if not last and a+need+2>end: break
            for l in L: assert l not in labels,l; labels[l]=a
            a=put_at(a,ws);i+=1
        if i<len(atoms):
            if i==start: print('no space',b[0],rest);sys.exit(1)
            split+=1;contin='split%d'%split;a=put_at(a,[('c','M'),('p',contin)])
        g[1]=end-a;g[0]=a
for n in extra: labels[n+'_op']=labels[n+'_jmp']+2;labels[n+'_jv']=labels[n+'_jmp']+1
xl=r'''5z]&gqtyfr$(we4{WP)H-Zn,[%\3dL+Q;>U!pJS72FhOA1CB6v^=I_0/8|jsb9m<.TVac`uY*MK'X~xDl}REokN:#?G"i@'''
def nx(v): return ord(xl[v-33])
def nopset(a):
    out=[]
    for v in range(33,127):
        x=v;ok=True
        while 1:
            if (x+a)%94 in(4,5,23,39,40,62,81): ok=False;break
            x=nx(x)
            if x==v: break
        if ok: out.append(v)
    return out
tgt=[None]*SIZE;n=0
for a,w in used.items():
    if isinstance(w,int): t=[w]
    elif w[0]=='c': t=[cv(w[1])]
    elif w[0]=='r': t=[rv(w[1])]
    elif w[0]=='p': t=[(labels[w[1]]-1)]
    elif w[0]=='x': t=None
    else:
        k=w[1]
        if k=='e': t=list(range(33,127))
        elif k=='n': t=nopset(a)
        elif k=='J' or k=='H': t=[33+(OPN[k]-33-a)%94]
        else: t=[k]
    tgt[a]=t;n+=t is not None
with open('target.txt','w') as f:
    f.write('%d\n'%SREG)
    for a in range(SREG,SIZE):
        t=tgt[a];f.write('0\n' if t is None else '%d %s\n'%(len(t),' '.join(map(str,t))))
g=[['#']*15 for _ in range(9)]
for t in tiles: g[t[0]][t[1]]=' ' if t in blank else '.'
json.dump(dict(tiles=tiles,maze=[''.join(x) for x in g],P=P0,G1=G10,G2=G20),open('maze.json','w'))
print('\n'.join(''.join(x) for x in g));print('constrained',n,'of',SIZE-SREG,'splits',split,'snips',len(snips))
