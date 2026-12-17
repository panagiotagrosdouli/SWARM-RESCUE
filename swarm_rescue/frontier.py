import random
from collections import deque
from statistics import mean
from . import neighbors

def components(positions,online,radio_range):
    pending=set(range(len(positions)))
    out=[]
    while pending:
        root=min(pending);pending.remove(root)
        group=[root]
        for i in group:
            for j in sorted(pending):
                if online[i] and online[j] and sum(abs(a-b) for a,b in zip(positions[i],positions[j]))<=radio_range:
                    pending.remove(j);group.append(j)
        out.append(group)
    return out

def routes(start,size,blocked=()):
    blocked=set(blocked)
    q=deque([start]);paths={start:[start]}
    while q:
        p=q.popleft()
        for n in neighbors(p,size):
            if n not in paths and n not in blocked:
                paths[n]=paths[p]+[n];q.append(n)
    return paths

def explore(seed=0,steps=80,size=12,agents=4,dropout=0.4,radio_range=5,policy="coordinated"):
    if size<2 or not 1<=agents<=size*size or steps<0 or not 0<=dropout<=1 or radio_range<0:
        raise ValueError("invalid scenario")
    if policy not in ("independent","gossip","coordinated"): raise ValueError("unknown policy")
    rng=random.Random(seed)
    cells=[(x,y) for x in range(size) for y in range(size)]
    targets=set(rng.sample(cells,min(5,len(cells))))
    schedule=[[rng.random()>=dropout for _ in range(agents)] for _ in range(steps)]
    tie_rng=random.Random(seed+100000)
    priorities=[{p:tie_rng.random() for p in cells} for _ in range(agents)]
    positions=[(i%size,i//size) for i in range(agents)]
    memories=[{p} for p in positions]
    visited=set(positions)
    revisits=messages=blocked_moves=0
    history=[tuple(positions)]
    for tick,online in enumerate(schedule):
        groups=components(positions,online,radio_range) if policy!="independent" else [[i] for i in range(agents)]
        proposals=list(positions)
        for group in groups:
            if len(group)>1:
                shared=set().union(*(memories[i] for i in group))
                for i in group: memories[i].update(shared)
                messages+=len(group)*(len(group)-1)
            reserved=set()
            for i in group:
                paths=routes(positions[i],size,set(positions)-{positions[i]})
                options=[p for p in paths if p not in memories[i] and p not in reserved]
                if not options: options=[p for p in paths if p not in memories[i]]
                if not options: continue
                goal=min(options,key=lambda p:(len(paths[p]),priorities[i][p],p))
                if policy=="coordinated": reserved.add(goal)
                proposals[i]=paths[goal][1]
        occupied=set(positions)
        chosen=set()
        for i in [(tick+j)%agents for j in range(agents)]:
            n=proposals[i]
            if n==positions[i]: continue
            if n in occupied or n in chosen:
                blocked_moves+=1
                continue
            occupied.remove(positions[i]);occupied.add(n);chosen.add(n)
            positions[i]=n
            revisits+=n in visited
            visited.add(n);memories[i].add(n)
        history.append(tuple(positions))
        if len(visited)==len(cells): break
    return {"coverage":len(visited)/len(cells),"targets_found":len(targets&visited),
            "revisits":revisits,"messages":messages,"blocked_moves":blocked_moves,
            "ticks":len(history)-1,"collision_free":all(len(set(h))==agents for h in history)}

def benchmark(seeds=30,steps=80):
    if seeds<1: raise ValueError("invalid seed count")
    policies=("independent","gossip","coordinated")
    rows=[{"seed":s,"dropout":d,"metrics":{p:explore(s,steps,dropout=d,policy=p) for p in policies}}
          for d in (0.,0.4,0.8,1.) for s in range(seeds)]
    return {"rows":rows,"summary":{str(d):{p:{m:mean(r["metrics"][p][m] for r in rows if r["dropout"]==d)
        for m in ("coverage","targets_found","revisits","messages","blocked_moves","ticks")}
        for p in policies} for d in (0.,0.4,0.8,1.)}}

if __name__=="__main__":
    import argparse
    import json
    from pathlib import Path
    parser=argparse.ArgumentParser(description="Multi-seed synthetic benchmark")
    parser.add_argument("--seeds",type=int,default=30)
    parser.add_argument("--steps",type=int,default=100)
    parser.add_argument("--output",type=Path,default=Path("results/advanced.json"))
    args=parser.parse_args()
    result=benchmark(args.seeds,args.steps)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["summary"],indent=2))
