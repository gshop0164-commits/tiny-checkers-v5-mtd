# Tiny Checkers V5 "Negascout": negascout/PVS, depth 8, TT, quiescence.
# Move ordering: TT move, captures, promotion, then central landing
# squares and advancing men first (ordering only; result unchanged).
import json,os,sys,urllib.request,urllib.error
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh"
N=[]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;q=[]
 for dr,df in((1,1),(1,-1),(-1,1),(-1,-1)):
  a,b=r+dr,f+df
  q.append(a*4+(b-a%2)//2 if 0<=a<8 and 0<=b<8 and not (a+b)%2 else -1)
 N.append(q)
INF=999999
TT={}
ND=[0]
def nm(i):
 r=i//4
 return F[(i%4)*2+r%2]+str(r+1)
def mv(m):
 return "".join(nm(i) for i in m[0])
def jp(b,i,p,fo,pa,cp):
 r=[]
 for d in (0,1) if p=='b' else (2,3) if p=='w' else (0,1,2,3):
  j=N[i][d]
  if j<0:continue
  l=N[j][d]
  if l>=0 and b[j] in fo and b[l]=='.':
   n=b[:];n[i]='.';n[j]='.';n[l]=p
   if p=='b' and l>27 or p=='w' and l<4:r.append((pa+[l],cp+[j]))
   else:
    s=jp(n,l,p,fo,pa+[l],cp+[j])
    r+=s or [(pa+[l],cp+[j])]
 return r
def gen(b,s):
 fo='wW' if s=='b' else 'bB';ow='bB' if s=='b' else 'wW';cp=[]
 for i,p in enumerate(b):
  if p not in ow:continue
  cp+=jp(b,i,p,fo,[i],[])
 if cp:return cp
 st=[]
 for i,p in enumerate(b):
  if p not in ow:continue
  for d in (0,1) if p=='b' else (2,3) if p=='w' else (0,1,2,3):
   j=N[i][d]
   if j>=0 and b[j]=='.':st.append(([i,j],[]))
 return st
def ap(b,m):
 n=b[:];p=n[m[0][0]];n[m[0][0]]='.'
 for c in m[1]:n[c]='.'
 l=m[0][-1]
 if p=='b' and l>27:p='B'
 elif p=='w' and l<4:p='W'
 n[l]=p
 return n
def ev(b,s):
 n=24-b.count('.');t=0;g=5+(24-n)//4
 for i,p in enumerate(b):
  if p=='.':continue
  r=i//4;f=(i%4)*2+r%2
  if p=='b':t+=100+r*g
  elif p=='w':t-=100+(7-r)*g
  elif p=='B':t+=175+6-abs(r-3)-abs(f-3)
  else:t-=175+6-abs(r-3)-abs(f-3)
 t=t*(48-n)//24
 if s=='w':t=-t
 return t-4 if t>0 else t+4 if t<0 else t
def od(ms,b,tt):
 def k(m):
  v=10000 if m==tt else 0
  if m[1]:v+=sum(175 if b[c].isupper() else 100 for c in m[1])
  p=b[m[0][0]];l=m[0][-1]
  if p=='b' and l>27 or p=='w' and l<4:v+=500
  r=l//4;f=(l%4)*2+r%2
  v+=8-abs(f-3)-abs(r-3)
  if p=='b':v+=r
  elif p=='w':v+=7-r
  return -v
 return sorted(ms,key=k)
def qs(b,s,a,be,pl):
 ND[0]+=1
 st=ev(b,s)
 if st>=be:return st
 if st>a:a=st
 ms=gen(b,s)
 if not ms:return -INF+pl
 if not ms[0][1]:return a
 for m in od(ms,b,None):
  v=-qs(ap(b,m),'w' if s=='b' else 'b',-be,-a,pl+1)
  if v>=be:return v
  if v>a:a=v
 return a
def ab(b,s,d,a,be,pl):
 ND[0]+=1
 if d<=0:return qs(b,s,a,be,pl)
 k=(tuple(b),s);e=TT.get(k)
 if e and e[0]>=d:
  if e[1]==0:return e[2]
  if e[1]==1 and e[2]>=be:return e[2]
  if e[1]==2 and e[2]<=a:return e[2]
 ms=gen(b,s)
 if not ms:return -INF+pl
 a0=a;bs=-INF;bm=None;o='w' if s=='b' else 'b'
 ms=od(ms,b,e[3] if e else None)
 for j,m in enumerate(ms):
  if j:
   v=-ab(ap(b,m),o,d-1,-a-1,-a,pl+1)
   if a<v<be:v=-ab(ap(b,m),o,d-1,-be,-a,pl+1)
  else:v=-ab(ap(b,m),o,d-1,-be,-a,pl+1)
  if v>bs:bs=v;bm=m
  if v>a:a=v
  if a>=be:break
 TT[k]=(d,1 if bs>=be else 2 if bs<=a0 else 0,bs,bm)
 return bs
def rt(b,s,d,g):
 return ab(b,s,d,-INF,INF,0)
def ch(b,s,lg):
 TT.clear();ND[0]=0
 ms=gen(b,s)
 if not ms:return lg[0]
 if len(ms)==1:return mv(ms[0])
 g=0;bm=ms[0]
 for d in range(1,9):
  g=rt(b,s,d,g)
  e=TT.get((tuple(b),s))
  if e and e[3]:bm=e[3]
 print(f"negascout: {ND[0]} nodes, {len(TT)} tt entries",file=sys.stderr)
 return mv(bm)
def post(p,y):
 q=urllib.request.Request(E+p,data=json.dumps(y).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code}")
def main():
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   f=g["position"].split()
   g=post("/move",{"game":g["game"],"move":ch(list(f[0]),f[1],g["legal_moves"])})
  print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
if __name__=="__main__":main()
