"""Print aggregate and per-file metrics, verifying the structure of a complete run."""
import csv, statistics, sys
from pathlib import Path
from collections import defaultdict

source=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('results.csv')
groups=defaultdict(list)
with source.open() as fp:
    for row in csv.DictReader(fp):
        groups[row['workload'],row['version'],row['file']].append(row)
def med(key,col):
    return statistics.median(float(r[col]) for r in groups[key])
assert sum(map(len,groups.values()))==625
for kind in ['compress0','extract0','compress1','extract1']:
    for v in ['31','34']:
        keys=[k for k in groups if k[:2]==(kind,v)]
        assert len(keys)==12 and all(len(groups[k])==3 for k in keys)
        n=sum(med(k,'bytes') for k in keys)
        assert n==211938580
        z=sum(med(k,'result_bytes') for k in keys)
        wall=sum(med(k,'elapsed_s') for k in keys)
        peak=max(int(r['peak_kib']) for k in keys for r in groups[k])
        print(kind,v,int(z),'bytes',round(n/z,4),'ratio',round(n/wall/1e6,2),'MB/s',peak,'KiB max')
for k in sorted(groups):
    if k[0].startswith(('compress','extract')):continue
    print(*k,round(med(k,'elapsed_s')*1000,3),'ms',med(k,'peak_kib'),'KiB median')
print('Default per-file medians. Times in milliseconds, memory in KiB.')
print('| File | ZIP bytes | Encode 31 | Encode 34 | Decode 31 | Decode 34 | Encode RSS 31 | Encode RSS 34 |')
print('|---|---:|---:|---:|---:|---:|---:|---:|')
for f in sorted(k[2] for k in groups if k[:2]==('compress0','31')):
    for mode in ('0','1'):
        assert len({r['result_bytes'] for v in ('31','34') for r in groups['compress'+mode,v,f]})==1
    times=[round(med((op+'0',v,f),'elapsed_s')*1000,2) for op in ('compress','extract') for v in ('31','34')]
    memory=[int(med(('compress0',v,f),'peak_kib')) for v in ('31','34')]
    print('| '+' | '.join(map(str,[f,int(med(('compress0','31',f),'result_bytes')),*times,*memory]))+' |')
