import argparse
import json
from pathlib import Path
from . import trial

def main():
    parser=argparse.ArgumentParser(description="Multi-agent grid exploration with local visitation memory and intermittent sharing.")
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--steps",type=int,default=100)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    result={"scope":"synthetic CPU-only experiment","seed":args.seed,"steps":args.steps,"metrics":trial(args.seed,args.steps)}
    payload=json.dumps(result,indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(payload,encoding="utf-8")
    print(payload,end="")

if __name__=="__main__":
    main()
