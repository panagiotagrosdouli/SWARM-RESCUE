import random

def neighbors(p,size):
    x,y=p
    return [(a,b) for a,b in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)] if 0<=a<size and 0<=b<size]

def explore(seed=42, steps=100, size=12, agents=4, share=True, dropout=0.4):
    if size<2 or not 1<=agents<=size*size or steps<0 or not 0<=dropout<=1:
        raise ValueError("invalid experiment parameters")
    rng=random.Random(seed)
    positions=[(i%size,i//size) for i in range(agents)]
    memories=[{p} for p in positions]
    visited=set(positions)
    targets=set(rng.sample([(x,y) for x in range(size) for y in range(size)],min(5,size*size)))
    exchanges=revisits=0
    for _ in range(steps):
        links=[rng.random()>=dropout for _ in range(agents)]
        if share:
            connected=[i for i in range(agents) if links[i]]
            if len(connected)>1:
                union=set().union(*(memories[i] for i in connected))
                for i in connected:
                    memories[i].update(union)
                exchanges+=1
        for i,p in enumerate(positions):
            options=neighbors(p,size)
            fresh=[n for n in options if n not in memories[i]]
            n=rng.choice(fresh or options)
            revisits+=n in visited
            positions[i]=n;memories[i].add(n);visited.add(n)
    return {"coverage":len(visited)/(size*size),"unique_cells":len(visited),
            "revisits":revisits,"targets_found":len(visited&targets),"exchanges":exchanges}

def trial(seed=42,steps=100):
    return {"independent":explore(seed,steps,share=False),
            "cooperative":explore(seed,steps,share=True)}
