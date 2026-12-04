import json,sys,time,importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location("cdb","scripts/demo/check_demo_baseline.py")
m=importlib.util.module_from_spec(spec); sys.modules["cdb"]=m; spec.loader.exec_module(m)
base=m.discover_base_url("ama","ca-cutover-test-demo-api")
Q="What does Awaab's Law require for damp and mould?"
out=[]
gen=m.staff_session(base)
with gen as r:
    ctx=r._ctx
    def post(path,body):
        t=time.time()
        resp=ctx.post(base+path,data=json.dumps(body),timeout=120000,headers={"Content-Type":"application/json","X-ZF-CSRF":"1","Origin":base,"Referer":base+"/app"})
        return resp.status,(resp.json() if resp.ok else {"error":resp.text()[:200]}),round(time.time()-t,1)
    for entry,case in ((sys.argv[1],{"case":"ZF-2025-0031","home":""}[sys.argv[1]]),):
        st,th,_=post("/api/chat/threads",{"case_id":case})
        tid=th.get("id")
        st,a,secs=post(f"/api/chat/threads/{tid}/ask",{"content":Q,"skill":"quality-evidence"})
        c=a.get("consumption") or {}
        out.append(dict(entry=entry,tid=tid,status=st,secs=secs,kind=a.get("kind"),origin=a.get("answer_origin"),calls=c.get("model_calls"),tokens=(c.get("tokens") or {}).get("total_tokens"),cites=[x["id"] for x in a.get("citations",[])],reply=a.get("reply"),cons={k:v for k,v in c.items() if k!="grounding_store"},keys=sorted(a)))
print(json.dumps(out,indent=1))
