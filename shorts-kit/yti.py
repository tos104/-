import json, sys, urllib.request, base64, subprocess
API="https://youtubei.googleapis.com/youtubei/v1/"
CTX={"client":{"clientName":"WEB","clientVersion":"2.20260918.00.00","hl":"ja","gl":"JP"}}
def call(ep, body):
    body=dict(body); body["context"]=CTX
    payload=json.dumps(body).encode()
    # urllib の chunked 読みがこのVMの出口で途切れる（IncompleteRead）ため curl を主経路にする（2026-12-06 実測で確定）
    p=subprocess.run(["curl","-s","-X","POST",API+ep+"?prettyPrint=false","-H","Content-Type: application/json","--data-binary","@"+"-"], input=payload, capture_output=True, timeout=60)
    if p.returncode==0 and p.stdout:
        return json.loads(p.stdout)
    r=urllib.request.Request(API+ep+"?prettyPrint=false", payload, {"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r, timeout=30))
def walk(o, key):
    if isinstance(o, dict):
        for k,v in o.items():
            if k==key: yield v
            yield from walk(v, key)
    elif isinstance(o, list):
        for v in o: yield from walk(v, key)
def resolve(url):
    d=call("navigation/resolve_url",{"url":url})
    return next(walk(d,"browseEndpoint"))["browseId"]
def txt(x):
    if not x: return ""
    if "simpleText" in x: return x["simpleText"]
    if "content" in x: return x["content"]
    return "".join(r.get("text","") for r in x.get("runs",[]))
def shorts(bid, pages=6):
    d=call("browse",{"browseId":bid,"params":"EgZzaG9ydHPyBgUKA5oBAA%3D%3D"}); out=[]
    for _ in range(pages):
        for s in walk(d,"shortsLockupViewModel"):
            om=s.get("overlayMetadata",{})
            vid=s.get("onTap",{}).get("innertubeCommand",{}).get("reelWatchEndpoint",{}).get("videoId")
            # 2026-12-10: 再生数が secondaryText から secondRow.metadataParts へ移った（旧形式も併記対応）
            vc = om.get("secondaryText",{}).get("content")
            if not vc:
                parts = om.get("secondRow",{}).get("metadataParts",[])
                vc = parts[0].get("text",{}).get("content") if parts else None
            out.append((vid, om.get("primaryText",{}).get("content"), vc))
        # 続きのページの鍵は一覧の末尾(continuationItemRenderer)にある。ほかの continuationEndpoint は並べ替えなど
        tok=[c["continuationEndpoint"]["continuationCommand"]["token"] for c in walk(d,"continuationItemRenderer")
             if "continuationCommand" in c.get("continuationEndpoint",{})]
        if not tok: break
        d=call("browse",{"continuation":tok[0]})
    return out
def views(s):
    s=(s or "").replace("回視聴","").replace(",","").strip()
    m=1
    if s.endswith("万"): m=1e4; s=s[:-1]
    elif s.endswith("億"): m=1e8; s=s[:-1]
    try: return float(s)*m
    except: return 0
