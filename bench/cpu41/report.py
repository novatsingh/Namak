"""Validate complete, balanced samples and write charts plus a summary CSV."""
from collections import defaultdict
import csv
from html import escape
import json
from pathlib import Path
import statistics as st
import sys

folder = Path(sys.argv[1])
info = json.loads((folder/'metadata.json').read_text())
names = ['0.38','0.39','0.40','0.41','Rust','C++','Zig','Go','Blood']
cases = [('lines-regular','Newlines','Repeated'), ('lines-varied','Newlines','Varied'),
         ('words-regular','Words','Repeated'), ('words-varied','Words','Varied'),
         ('delimiters','Two counts','Commas + LF'), ('primes','Primes','< 200,000')]
targets = ['portable','x86-64-v3']
rows = defaultdict(list)
with (folder/'samples.csv').open() as f:
    for r in csv.DictReader(f):
        rows[r['target'],r['case'],r['implementation']].append(r)
if len(rows) != len(names)*len(cases)*2:
    raise ValueError("missing or unexpected cases")

def label(name):
    return 'Namak '+name if name.startswith('0.') else name

def chart(target, medians):
    ink, muted, teal, coral = '#13243C','#495D73','#006857','#AA421D'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1680 1190" width="1680" height="1190">',
           f'<title>{target} median process time on one Linux logical CPU</title>',
           '<desc>Lower values are faster. Teal dots show the lowest median in each column.</desc>',
           '<g font-family="Inter, Arial, sans-serif">']
    def rect(x,y,w,h,fill):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')
    def text(x,y,value,size,color=ink,bold=False,anchor='start'):
        weight=700 if bold else 400
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')
    rect(0,0,1680,1190,'white')
    rect(0,0,1680,10,teal)
    text(50,70,'NAMAK   /   CPU BENCHMARKS',28,teal,True)
    text(1625,70,'AMD EPYC 9V74    /    LINUX    /    1 LOGICAL CPU',26,muted,True,'end')
    text(47,153,'Portable builds' if target=='portable' else 'Matched x86-64-v3 builds',65,ink,True)
    text(50,207,'Median of 18 runs in milliseconds, including startup. Lower is faster.',32,muted)
    rect(50,244,1580,2,ink)
    text(50,324,'Implementation',27,ink,True)
    for j,(case,head,detail) in enumerate(cases):
        x=392+222*j
        text(x,290,head,29,ink,True,'middle')
        text(x,328,detail,25,muted,False,'middle')
    for i,name in enumerate(names):
        top=350+i*74
        if i==3:
            rect(33,top,1614,74,'#FFF0E8')
        rect(50,top,1580,1,muted if i==4 else '#D7DEE7')
        text(50,top+48,label(name),31,coral if i==3 else ink,True)
        for j,(case,_,_) in enumerate(cases):
            x=392+222*j
            series=medians[case]
            val=series[name]
            win=val==min(series.values())
            color=teal if win else (coral if i==3 else ink)
            text(x,top+41,f'{val:.2f}',34,color,win or i==3,'middle')
            if win:
                svg.append(f'<circle cx="{x-78}" cy="{top+30}" r="7" fill="{teal}"/>')
            rect(x-83,top+54,166,6,'#E1E7ED')
            rect(x-83,top+54,round(166*val/max(series.values()),2),6,color if win or i==3 else '#869DB5')
    rect(50,1016,1580,2,ink)
    svg.append(f'<circle cx="60" cy="1061" r="8" fill="{teal}"/>')
    text(80,1070,'Lowest median',25,teal,True)
    text(325,1070,'Each column starts at zero and has its own scale. Small gaps can be noise.',25,muted)
    text(50,1115,'64 MiB cached files. Word totals include lines and bytes. Paired counts cover commas and LF. Primes use trial division.',25,muted)
    text(50,1160,'github.com/novatsingh/Namak/tree/main/bench/cpu41',25,ink,True)
    (folder/(target+'.svg')).write_text('\n'.join(svg+['</g></svg>'])+'\n')

with (folder/'summary.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['target','case','implementation','median_ms','q1_ms','q3_ms','median_peak_KiB','executable_bytes'])
    for target in targets:
        medians=defaultdict(dict)
        for case,_,_ in cases:
            for name in names:
                group=rows[target,case,name]
                if (sorted(int(s['round']) for s in group)!=list(range(18)) or
                    sorted(int(s['position']) for s in group)!=sorted(list(range(9))*2)):
                    raise ValueError((target,case,name,'unbalanced or incomplete'))
                times=[float(s['ms']) for s in group]
                if min(times)<=0:
                    raise ValueError('non-positive duration')
                q1,median,q3=st.quantiles(times,method='inclusive')
                rss=st.median(int(s['peak_KiB']) for s in group)
                binary=name+case.split('-')[0] if name.startswith('0.') else name
                size=info['binaries'][target].get(binary, [''])[0]
                medians[case][name]=median
                writer.writerow([target,case,label(name),*[f'{n:.5f}' for n in [median,q1,q3]],rss,size])
            print(target,case,' '.join(f'{k} {v:.2f}' for k,v in medians[case].items()))
        chart(target,medians)
