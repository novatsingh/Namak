"""Summarize raw measurements and reject incomplete or mismatched inputs."""
import csv,statistics,sys
from collections import defaultdict
from pathlib import Path
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
def rows(file):
    with (p/file).open() as fp:return list(csv.DictReader(fp))
def median(records,key):
    return statistics.median(float(r[key]) for r in records)
expected={f:h for h,f in (line.split() for line in (Path(__file__).resolve().parent.parent/'native34/corpus.sha256').read_text().splitlines())}
archive=rows('zip.csv')
assert len(archive)==144
times={}
for mode in ('0','1'):
    byfile=defaultdict(list)
    for r in archive:
        if r['mode']==mode:
            assert r['restored_sha256']==expected[r['file']]
            byfile[r['file'],r['version']].append(r)
    for f in expected:
        assert len({r['zip_sha256'] for v in ('34','37') for r in byfile[f,v]})==1
    for v in ('34','37'):
        groups=[byfile[f,v] for f in expected]
        assert all(sorted(r['round'] for r in g)==['1','2','3'] for g in groups)
        n=sum(int(g[0]['input_bytes']) for g in groups)
        z=sum(int(g[0]['zip_bytes']) for g in groups)
        assert n==211938580
        print('mode',mode,'version',v,'bytes',z,'ratio',round(n/z,4))
        for op in ['encode','decode']:
            t=[median(g,op+'_s') for g in groups]
            times[mode,v,op]=t
            peak=max(int(r[op+'_kib']) for g in groups for r in g)
            print(op,round(n/1e6/sum(t),3),'MB/s',peak,'KiB')
            if v=='37':
                ref=times[mode,'34',op]
                print(round(100*(sum(ref)/sum(t)-1),1),'% improvement, faster on',sum(a<b for a,b in zip(t,ref)),'files')
search=rows('search.csv')
assert len(search)==434
results=defaultdict(list)
for r in search:results[r['pattern'],r['mode'],r['version']].append(r)
for k,g in sorted(results.items()):
    assert len(g)==(7 if k[0]=='tree' else 15)
    print(*k,round(median(g,'elapsed_s')*1000,3),'ms',median(g,'peak_kib'),'KiB')
