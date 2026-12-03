import json,sys
src,out=sys.argv[1],sys.argv[2]
d=json.load(open(src))
ways=[[(p['lon'],p['lat']) for p in e['geometry']] for e in d['elements'] if e['type']=='way']
bystart={}
for i,w in enumerate(ways): bystart.setdefault(w[0],[]).append(i)
used=set(); chains=[]
ends={w[-1] for w in ways}
# start from ways whose start isn't any end (open chain heads), then the rest (rings)
order=[i for i,w in enumerate(ways) if w[0] not in ends]+list(range(len(ways)))
for i in order:
    if i in used: continue
    ch=list(ways[i]); used.add(i)
    while ch[-1]!=ch[0]:
        nx=[j for j in bystart.get(ch[-1],[]) if j not in used]
        if not nx: break
        used.add(nx[0]); ch+=ways[nx[0]][1:]
    chains.append(ch)
rings=[c for c in chains if c[0]==c[-1]]; opens=[c for c in chains if c[0]!=c[-1]]
print(len(ways),'ways',len(rings),'rings',len(opens),'open',file=sys.stderr)
for c in opens: print(' open',len(c),c[0],c[-1],file=sys.stderr)
json.dump({'rings':rings,'opens':opens},open(out,'w'))
