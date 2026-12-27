
# reference model + checker.  usage: play.py seed ngames cmd...
import sys,json,subprocess,random,re
J=json.load(open('maze.json'));T={tuple(t) for t in J['tiles']};cmd=sys.argv[3:]
D=dict(w=(-1,0),a=(0,-1),s=(1,0),d=(0,1))
class Game:
    def __init__(s):
        s.P,s.G1,s.G2=map(tuple,(J['P'],J['G1'],J['G2']))
        s.pel={t for t in T if J['maze'][t[0]][t[1]]=='.'};s.n=0;s.turn=0;s.over=None
        s.F={};q=[s.P]
        for a in q:
            for k in 'wasd':
                b=(a[0]+D[k][0],a[1]+D[k][1])
                if b in T and b not in s.F and b!=s.P: s.F[b]=a;q.append(b)
        s.F[s.P]=s.P
    def mv(s,a,k):
        b=(a[0]+D[k][0],a[1]+D[k][1]);return b if b in T else a
    def step(s,k):
        o=s.P;s.P=s.mv(o,k);s.F[o]=s.P;s.G2=s.mv(s.G2,k)
        if s.P==s.G1: s.over='CAUGHT!';return
        s.turn+=1
        if s.turn%4: s.G1=s.F[s.G1]
        if s.P in(s.G1,s.G2): s.over='CAUGHT!';return
        if s.P in s.pel:
            s.pel.discard(s.P);s.n+=1
            if s.n==60: s.over='YOU WIN!'
    def clone(s):
        g=Game.__new__(Game);g.__dict__=dict(s.__dict__);g.F=dict(s.F);g.pel=set(s.pel);return g
def bot(rng,smart):
    g=Game();ks=''
    while not g.over and len(ks)<3000:
        if not smart: k=rng.choice('wasd')
        else:
            # beam search
            beam=[(g.clone(),'')]
            for _ in range(12):
                nx={}
                for x,p in beam:
                    for k in 'wasd':
                        y=x.clone();y.step(k)
                        if y.over=='CAUGHT!': continue
                        if y.over: nx['win']=(y,p+k);continue
                        key=(y.P,y.G1,y.G2,y.n)
                        if key not in nx: nx[key]=(y,p+k)
                if not nx: break
                def near(y): return min([abs(a[0]-y.P[0])+abs(a[1]-y.P[1]) for a in y.pel] or [0])
                beam=sorted(nx.values(),key=lambda z:(-z[0].n*4+near(z[0]),rng.random()))[:60]
            k=beam[0][1][0] if beam[0][1] else rng.choice('wasd')
        g.step(k);ks+=k
    return ks
def screen(out):
    s={};r=c=1;i=0
    for x in re.finditer(r'\x1b\[(\d*)(?:;(\d*))?([HJ])|\n|[^\x1b\n]',out):
        t=x.group(0)
        if x.group(3)=='H': r=int(x.group(1) or 1);c=int(x.group(2) or 1)
        elif x.group(3)=='J': s={}
        elif t=='\n': r+=1;c=1
        else: s[r,c]=t;c+=1
    return s
def check(ks,frame):
    # junk keys sprinkled
    rng=random.Random(5);sent=''.join(k+rng.choice(['','\n','x','u','~']) for k in ks)+'q'
    p=subprocess.run(cmd,input=sent.encode('latin1'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300)
    out=p.stdout.decode('latin1')
    g=Game();cap=[]
    parts=out.split('\x1b[H')
    parts=parts[1:] if not frame else parts[1:] 
    for k in ks:
        g.step(k)
        if g.over: break
    s=screen(out);msg=''.join(s.get((21,c),' ') for c in range(1,10)).strip()
    exp=g.over or 'BYE'
    ok=p.returncode==0 and msg==exp
    if not g.over:
        for t in T:
            want='S' if t==g.G2 else 'C' if t==g.G1 else 'm' if t==g.P else None
            got=s.get((t[0]+11,t[1]+1))
            if want is None: want='.' if t in g.pel else ' '
            if got!=want and (frame or got is not None): ok=False;print('tile',t,got,want)
        if g.n:
            cnt=s.get((9,1),'?')+s.get((9,2),'?')
            if cnt!='%02d'%g.n: ok=False;print('count',cnt,g.n)
    if not ok: print('FAIL',repr(ks[:60]),len(ks),msg,exp,p.returncode,p.stderr[-200:]);print(repr(out[-300:]))
    return ok,exp
if __name__=='__main__':
    rng=random.Random(int(sys.argv[1]));res={};bad=0
    for i in range(int(sys.argv[2])):
        ks=bot(rng,i%5==4);
        if i%3==0: ks=ks[:rng.randrange(1,len(ks)+1)]
        ok,e=check(ks,cmd[1]!='-t');bad+=not ok;res[e]=res.get(e,0)+1
        if bad>2: break
    print('bad',bad,res)
