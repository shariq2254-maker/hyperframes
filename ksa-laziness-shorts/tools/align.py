import json,re,sys
S=sys.argv[1]
W=json.load(open(S+'/work/words_translate_final.json'))
K=json.load(open(S+'/specs/keywords.json'))
for i in range(1,11):
    p=f'{S}/specs/part-{i:02d}.json'; sp=json.load(open(p))
    words=W[str(i)]; prev=sp['start']+2.8-0.9
    print('== P',i)
    for c,(kw,fd) in zip(sp['captions'],K[str(i)]):
        c['kw_en']=kw; c.pop('ks',None)
        if not kw: continue
        lo,hi=c['s']-3,c['e']+3
        hit=None
        for w in words:
            t=w[0]; tok=w[2].lower()
            if lo<=t<=hi and t>=prev+1.1 and re.search(fd,tok):
                hit=t;break
        if hit is None:
            # first word onset at/after caption start
            cand=[w[0] for w in words if c['s']-0.5<=w[0]<=c['e'] and w[0]>=prev+1.1]
            hit=cand[0] if cand else max(c['s'],prev+1.1); src='onset'
        else: src='match'
        ks=round(hit-0.2,2); c['ks']=ks; prev=ks
        print(f"  {kw:24s} cap {c['s']:.1f} -> {ks:.1f} ({src})")
    json.dump(sp,open(p,'w'),ensure_ascii=False,indent=1)
