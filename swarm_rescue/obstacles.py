import random
from collections import deque
from statistics import mean
from .frontier import components
from . import neighbors

def world(seed,size):
    rng=random.Random(seed)
    cells={(x,y) for x in range(size) for y in range(size) if y==0 or rng.random()>.2}
    q=deque([(0,0)]);seen={(0,0)}
    while q:
        for n in neighbors(q.popleft(),size):
            if n in cells and n not in seen: seen.add(n);q.append(n)
    return seen

def paths(start,size,free,blocked):
    prev={start:None};dist={start:0};q=deque([start])
    while q:
        p=q.popleft()
        for n in neighbors(p,size):
            if n in free and n not in blocked and n not in prev:
                prev[n]=p;dist[n]=dist[p]+1;q.append(n)
    return prev,dist

def trial(seed,steps=100,size=12,agents=4,dropout=.4,policy="coordinated",free_cells=None,starts=None,include_trace=False):
    if size<2 or not 1<=agents<=size or steps<1 or not 0<=dropout<=1 or policy not in ("independent","gossip","coordinated"):
        raise ValueError("invalid scenario")
    free=world(seed,size) if free_cells is None else set(free_cells)
    if len(free)<agents:raise ValueError('not enough traversable cells')
    rng=random.Random(seed+1)
    schedule=[[rng.random()>=dropout for _ in range(agents)] for _ in range(steps)]
    priorities=[{p:rng.random() for p in sorted(free)} for _ in range(agents)]
    targets=set(rng.sample(sorted(free),min(5,len(free))))
    pos=[(i,0) for i in range(agents)] if starts is None else list(starts)
    if len(pos)!=agents or len(set(pos))!=agents or not set(pos)<=free:raise ValueError('invalid starts')
    memories=[{p} for p in pos];seen=set(pos);blocked_moves=messages=0;collisions=0;ticks=0
    trace=[]
    def snapshot():
        if include_trace:trace.append({"tick":ticks,"positions":list(pos),"visited":sorted(seen),"messages":messages})
    snapshot()
    for t,online in enumerate(schedule):
        groups=components(pos,online,5) if policy!="independent" else [[i] for i in range(agents)]
        proposals=list(pos)
        for group in groups:
            if len(group)>1:
                merged=set().union(*(memories[i] for i in group))
                for i in group: memories[i].update(merged)
                messages+=len(group)*(len(group)-1)
            reserved=set()
            for i in group:
                prev,dist=paths(pos[i],size,free,set(pos)-{pos[i]})
                candidates=[p for p in dist if p not in memories[i] and p not in reserved]
                if not candidates: candidates=[p for p in dist if p not in memories[i]]
                if not candidates: continue
                goal=min(candidates,key=lambda p:(dist[p],priorities[i][p],p))
                if policy=="coordinated": reserved.add(goal)
                while prev[goal]!=pos[i]: goal=prev[goal]
                proposals[i]=goal
        occupied=set(pos)
        for i in [(t+j)%agents for j in range(agents)]:
            p=proposals[i]
            if p==pos[i]: continue
            if p in occupied: blocked_moves+=1;continue
            occupied.remove(pos[i]);occupied.add(p);pos[i]=p;seen.add(p);memories[i].add(p)
        collisions+=len(pos)-len(set(pos));ticks=t+1
        snapshot()
        if seen==free: break
    result={"coverage":len(seen)/len(free),"targets_found":len(seen&targets),"messages":messages,
            "blocked_moves":blocked_moves,"collision_events":collisions,"ticks":ticks}
    if include_trace:result.update(trace=trace,free_cells=sorted(free),targets=sorted(targets))
    return result

def benchmark(seeds=30,steps=100):
    if seeds<1: raise ValueError("positive seed count required")
    policies=("independent","gossip","coordinated")
    rows=[{"seed":s,"dropout":d,"metrics":{p:trial(s,steps,dropout=d,policy=p) for p in policies}}
          for d in (0.,.4,.8,1.) for s in range(seeds)]
    return {"rows":rows,"summary":{str(d):{p:{m:mean(r["metrics"][p][m] for r in rows if r["dropout"]==d)
        for m in ("coverage","targets_found","messages","blocked_moves","collision_events","ticks")}
        for p in policies} for d in (0.,.4,.8,1.)}}

if __name__=="__main__":
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser(description="Phase 3 stress benchmark")
    p.add_argument("--seeds",type=int,default=30)
    p.add_argument("--steps",type=int,default=100)
    p.add_argument("--output",type=Path,default=Path("results/phase3.json"))
    a=p.parse_args()
    result=benchmark(a.seeds,a.steps)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["summary"],indent=2))
