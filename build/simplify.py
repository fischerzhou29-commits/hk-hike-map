import json,sys,math
d=json.load(open(sys.argv[1]))
W=1000; LON0,LON1,LAT0,LAT1=113.82,114.46,22.13,22.58
K=math.cos(math.radians(22.35)); S=W/((LON1-LON0)*K); H=round((LAT1-LAT0)*S)
def P(p): return ((p[0]-LON0)*K*S,(LAT1-p[1])*S)
def dp(pts,tol):
    keep=[False]*len(pts); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop()
        if b<=a+1: continue
        ax,ay=pts[a];bx,by=pts[b];dx,dy=bx-ax,by-ay;L=math.hypot(dx,dy) or 1e-9
        m,mi=0,-1
        for i in range(a+1,b):
            px,py=pts[i]; dd=abs((px-ax)*dy-(py-ay)*dx)/L if L>1e-8 else math.hypot(px-ax,py-ay)
            if dd>m: m,mi=dd,i
        if m>tol: keep[mi]=True; st+=[(a,mi),(mi,b)]
    return [p for p,k in zip(pts,keep) if k]
def area(r): return abs(sum(r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1] for i in range(len(r)-1)))/2
main=max(d['opens'],key=len)
main=main+[(114.8,main[-1][1]),(114.8,23.0),(113.5,23.0),(113.5,main[0][1]),main[0]]
polys=[main]+d['rings']
out=[];n=0
for r in polys:
    q=[P(p) for p in r]
    if max(x for x,y in q)<-20 or min(x for x,y in q)>W+20 or max(y for x,y in q)<-20 or min(y for x,y in q)>H+20: continue
    if area(q)<6: continue
    half=len(q)//2
    s=dp(q[:half+1],0.45)+dp(q[half:],0.45)[1:] if len(q)>8 else q
    if len(s)<4: continue
    # clamp far-away points to keep path numbers small
    s=[(min(max(x,-60),W+60),min(max(y,-60),H+60)) for x,y in s]
    n+=len(s)
    out.append('M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in s[:-1])+'Z')
print(len(out),'polys',n,'pts','H',H,file=sys.stderr)
geo={'W':W,'H':H,'LON0':LON0,'LAT1':LAT1,'K':K,'S':S,'path':''.join(out)}
open(sys.argv[2],'w').write('const GEO='+json.dumps(geo)+';\n')
