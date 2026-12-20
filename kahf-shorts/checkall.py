import json, subprocess, sys
CLI="/home/user/hyperframes/skills/hyperframes/scripts/plugin-cli.mjs"
for n in [int(x) for x in sys.argv[1:]]:
    d=f"part-{n:02d}"
    r=subprocess.run(["node",CLI,"check","--json","--safe-zone","shorts"],cwd=d,capture_output=True,text=True)
    t=r.stdout; dec=json.JSONDecoder(); i=t.find("{"); objs=[]
    while i!=-1:
        try: o,e=dec.raw_decode(t,i); objs.append(o); i=t.find("{",e)
        except Exception: i=t.find("{",i+1)
    main=[o for o in objs if "ok" in o]
    if not main: print(d,"NO JSON",r.stderr[-300:]); continue
    out=[]
    def walk(x):
        if isinstance(x,dict):
            if "severity" in x:
                c=x.get("code") or x.get("rule")
                if c in ("timeline_track_too_dense","container_overflow") or (c=="outside_safe_zone" and ("SHORTS" in str(x.get("message")) or "SERIES" in str(x.get("message")) or "Abu Mussab" in str(x.get("message")))): return
                out.append(f'   {x.get("severity")} {c} | {str(x.get("message"))[:150]} | {x.get("selector") or ""}')
            else:
                for v in x.values(): walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(main[0])
    print(d,"ok",main[0]["ok"]); print("\n".join(out))
