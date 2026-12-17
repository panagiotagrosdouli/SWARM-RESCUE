import argparse,hashlib,io,json,random,urllib.request,zipfile
from pathlib import Path
from statistics import mean
from .obstacles import trial,paths
MAPS=("maze-32-32-2","maze-32-32-4","random-32-32-10")
def parse_map(data):
    lines=data.decode("ascii").splitlines()
    if len(lines)<5 or lines[3]!="map":raise ValueError("invalid MovingAI header")
    h=int(lines[1].split()[1]);w=int(lines[2].split()[1])
    if w!=h or len(lines[4:])!=h or any(len(r)!=w for r in lines[4:]):raise ValueError("expected square grid")
    free={(x,y) for y,row in enumerate(lines[4:]) for x,c in enumerate(row) if c in ".G"}
    if not free:raise ValueError("empty map")
    components=[]
    unseen=set(free)
    while unseen:
        start=min(unseen);_,dist=paths(start,w,free,set());component=set(dist)
        components.append(component);unseen-=component
    return w,max(components,key=len),len(free)
def run(seeds=10,steps=150):
    rows=[]
    for name in MAPS:
        url=f"https://movingai.com/benchmarks/mapf/{name}.map.zip"
        with urllib.request.urlopen(url,timeout=60) as f:data=f.read(2000001)
        if len(data)>2000000:raise ValueError("file too large")
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            matches=[n for n in z.namelist() if n.endswith(name+".map")]
            if len(matches)!=1:raise ValueError("map not found")
            raw=z.read(matches[0])
        size,free,total=parse_map(raw)
        trials=[]
        for seed in range(seeds):
            starts=random.Random(seed).sample(sorted(free),4)
            trials.append({"seed":seed,"starts":starts,"metrics":{p:trial(seed,steps,size,4,.4,p,free,starts)
                          for p in ("independent","gossip","coordinated")}})
        rows.append({"map":name,"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"free_cells":total,
                     "evaluated_component":len(free),"trials":trials,
                     "summary":{p:{m:mean(r["metrics"][p][m] for r in trials) for m in ("coverage","collision_events","ticks","targets_found")}
                                for p in ("independent","gossip","coordinated")}})
    return {"scope":"external MovingAI maps; synthetic starts, targets and communication, not official MAPF tasks or robot trials","rows":rows}
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,default=Path("results/external.json"))
    a=p.parse_args();r=run();a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps({"scope":r["scope"],"rows":[{k:v for k,v in x.items() if k!="trials"} for x in r["rows"]]},indent=2))
if __name__=="__main__":main()
