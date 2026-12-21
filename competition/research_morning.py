import json,numpy as np,time,sys,math
sys.path.insert(0,".")
from qtc_engine import bs_price,bs_delta
f=lambda t:time.strftime("%H:%M:%S",time.gmtime(t)); D="../data/raw/qtc/"
E_="SPY QQQ IWM EEM XLE XLF GLD TLT HYG USO AAPL MSFT NVDA AMZN META GOOGL TSLA JPM".split()
def load(p):
    R=[json.loads(x) for x in open(D+p)]
    return np.array([r["t"] for r in R]),np.array([[ (r["px"][s] if "px" in r else sum(r["q"][s][:2])/2) if s in (r.get("px") or r["q"]) else np.nan for s in E_] for r in R])
A=load("live_tape_2026-12-15.jsonl");B=load("tape_2026-12-16.jsonl")
t,P=B
print("dispersion path, every 5 min: mean |log(P/P at 10:41 snap)| and SPY,AAPL,TSLA; 5-min realised move")
i0=np.searchsorted(t,t[0]); sn=[np.argmax((t>=x)) for x in [0]]
L=np.log(P); big=np.where(np.nanmedian(np.abs(np.diff(L,axis=0)),axis=1)>.009)[0]+1
ref1=np.nanmean(L[big[0]:big[0]+6],axis=0); ref2=np.nanmean(L[big[-1]:big[-1]+6],axis=0); ref0=np.nanmean(L[:4],axis=0)
for m in np.arange(t[0],t[-1]-30,300):
    k=(t>=m)&(t<m+30)
    if not k.any(): print(f(m),"no data");continue
    x=np.nanmean(L[k],axis=0); k2=(t>=m)&(t<m+300); w=P[k2]
    # smoothed range (30s means) within 5 min
    print(f(m),"dist to: start %.2f%%  snap1 %.2f%%  snap2 %.2f%%"%tuple(100*np.mean(np.abs(x-z)) for z in (ref0,ref1,ref2)),"SPY %.1f AAPL %.1f TSLA %.1f"%tuple(np.exp(x[[0,10,16]])))
print("post-snap levels vs each other:",{s:(round(float(np.exp(a)),1),round(float(np.exp(b)),1),round(float(np.exp(c)),1)) for s,a,b,c in zip(E_,ref0,ref1,ref2)})
for b,r in ((big[0],ref0),(big[-1],ref1)):
    pre=np.nanmean(L[b-4:b],axis=0); mv=ref=np.nanmean(L[b:b+4],axis=0)-pre; gap=r-pre
    print(f(t[b]),"snap vs distance-to-prior-anchor: corr %.3f slope %.2f, sign hit %d/18"%(np.corrcoef(mv,gap)[0,1],np.polyfit(gap,mv,1)[0],(np.sign(mv)==np.sign(gap)).sum()))

IV=dict(SPY=.20,QQQ=.22,AAPL=.28,MSFT=.24,NVDA=.30); N=list(IV); ix=[E_.index(s) for s in N]
def sim(t,P,exp,fill,frac=.01,cost=2e-4,tp=.6,sl=-.5,vol=True):
    """decide on snapshot i, fill at snapshot i+fill (0 = price seen)"""
    P=P[:,ix]; n=len(t); T=lambda i:(exp-t[i])/31536000
    cash=1.;pos=np.zeros(5);bk=[None]*5;eq=[];cl=0
    V=lambda S,K,i,v:bs_price(S,K,T(i),v,"C")+bs_price(S,K,T(i),v,"P")
    for i in range(n-fill):
        j=i+fill
        for a in range(5):
            v=IV[N[a]];S,X=P[i,a],P[j,a];b=bk[a]
            if b and i%6==0:
                g=V(S,b[0],i,v)/b[2]-1
                if g>tp or g<sl: cash+=b[1]*V(X,b[0],j,v)-b[1]*.02;bk[a]=b=None;cl+=1
            if b is None and i%6==0:
                e=eq[-1] if eq else 1.;c=V(X,S,j,v);q=frac*e/c;cash-=q*c*(1+.02/c);bk[a]=b=(S,q,c)
            tg=-b[1]*sum(bs_delta(S,b[0],T(i),v,x) for x in "CP") if b else 0.
            cash-=(tg-pos[a])*X+abs(tg-pos[a])*X*cost;pos[a]=tg
        eq.append(cash+(pos*P[j]).sum()+sum(b[1]*V(P[j,a],b[0],j,IV[N[a]]) for a,b in enumerate(bk) if b))
    eq=np.array(eq);pk=np.maximum.accumulate(eq);return eq,(eq/pk-1).min(),cl
def phases(t,P,eq,fill):
    r=np.diff(np.log(eq));m=np.nanmedian(np.abs(np.diff(np.log(P),axis=0)),axis=1)[fill:fill+len(r)]
    return np.exp(r[m>.009].sum())-1,np.exp(r[m<=.009].sum())-1
for nm,(tt,PP),ex in(("15 Dec 11:15-12:30",A,1797897600.),("16 Dec 09:13-12:10",B,1797984000.)):
    for fl in(0,1,2):
        for fr in (.01,.005):
            eq,dd,cl=sim(tt,PP,ex,fl,fr);print(nm,"fill delay",fl,"size",fr,"pnl %+.1f%% dd %.2f%% closes %d"%(100*(eq[-1]-1),100*dd,cl),"jumps %+.1f%% rest %+.1f%%"%tuple(100*x for x in phases(tt,PP,eq,fl)))
eq,_,_=sim(*B,1797984000.,1)
for h in np.arange(t[0],t[-1],900):
    k=np.where((t[:len(eq)]>=h)&(t[:len(eq)]<h+900))[0]
    if len(k)>1:print(f(h)[:5],"%+.2f%%"%(100*(eq[k[-1]]/eq[max(k[0]-1,0)]-1)),end="  ")
