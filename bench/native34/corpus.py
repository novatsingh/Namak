"""Reproduce cli_gen_log from anomalyco/blood v0.0.30, apps/bdev/bench/cli/corpus.blood."""
import hashlib
from pathlib import Path
def make(path):
    words="alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu".split()
    a,b=7,11
    with path.open("wb") as out:
        for i in range(500000):
            a,b=(a*251+11)%32749,(b*241+7)%32719
            r=a*32719+b
            level=("ERROR","WARN","DEBUG")[r%20] if r%20<3 else "INFO"
            out.write((f"2026-12-10T12:{i//60%60:02}:{i%60:02}Z level={level} svc=svc-{r%32:02} host=node-{r%128:03} req={i:07} ms={r%900+1:03} trace={r:08x} msg={words[r%12]}"+(" NEEDLE_A" if i%997==0 else "")+"\n").encode())
    print(path,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=="__main__": make(Path("log50m.txt"))
