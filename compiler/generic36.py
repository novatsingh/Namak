"""Specialize explicitly typed generic functions before ordinary type and effect checks."""
import re

IDENT=re.compile(r'[a-zA-Z_]\w*\Z',re.ASCII)
PREFIX='_namak_g36_'
MAX_INSTANCES=512
MAX_TOKENS=500000


def expand(stream, error, reserved):
    templates={}
    instances={}
    types={'u8','u16','u32','u64','i8','i16','i32','i64','f32','f64','bool','str','bytes','array','bytebuf','farray'}
    names=set()
    active=set()
    expanded=0

    def fail(tok,reason):
        raise error(f'{tok[1]}:{tok[2]}: {reason}')

    def parameters(seq,index):
        result=[]
        while True:
            index+=1
            if index>=len(seq) or not IDENT.fullmatch(seq[index][0]):
                fail(seq[index-1],'expected generic type name')
            result.append(seq[index])
            index+=1
            if index>=len(seq):fail(seq[-1],'unterminated type parameters')
            if seq[index][0]==']':return result,index+1
            if seq[index][0]!=',':fail(seq[index],'expected comma or ] in type parameters')

    def specialize(seq,queue):
        nonlocal expanded
        out=[]
        i=0
        while i<len(seq):
            tok=seq[i]
            name=tok[0]
            if name not in templates or i+1==len(seq) or seq[i+1][0]!='[':
                out.append(tok)
                i+=1
                continue
            # An ordinary local indexing expression may share a helper's name.
            end=i+2
            while end<len(seq) and (IDENT.fullmatch(seq[end][0]) or seq[end][0]==','):end+=1
            if end+1>=len(seq) or seq[end][0]!=']' or seq[end+1][0]!='(':
                out.append(tok)
                i+=1
                continue
            actual,i=parameters(seq,i+1)
            params,body=templates[name]
            if len(actual)!=len(params):fail(tok,'wrong generic type argument count')
            for arg in actual:
                if arg[0] not in types:fail(arg,'unknown generic type '+arg[0])
            key=(name,tuple(v[0] for v in actual))
            if name in active:fail(tok,'recursive generic instantiation')
            if key not in instances:
                if len(instances)>=MAX_INSTANCES or len(active)>=64:
                    fail(tok,'generic specialization limit')
                expanded+=len(body)
                if expanded>MAX_TOKENS:fail(tok,'generic expansion limit')
                active.add(name)
                symbol=PREFIX+str(len(instances))
                instances[key]=symbol
                env=dict(zip(params,key[1]))
                concrete=[(env.get(v,v),line,col) for v,line,col in body]
                concrete[1]=(symbol,*body[1][1:])
                queue.extend(specialize(concrete,queue))
                active.remove(name)
            out.append((instances[key],*tok[1:]))
        return out

    block=[]
    level=0
    for tok in stream:
        word=tok[0]
        if word=='<end>':
            yield from block
            yield tok
            return
        if word.startswith(PREFIX):fail(tok,'reserved generic symbol')
        block.append(tok)
        if word=='{':level+=1
        if word!='}':continue
        level-=1
        if level:continue
        if len(block)>2 and block[0][0]=='fn':
            name=block[1][0]
            if name in names:fail(block[1],'duplicate function '+name)
            names.add(name)
            if block[2][0]=='[':
                if name in reserved or not IDENT.fullmatch(name):fail(block[1],'invalid generic function name')
                labels,end=parameters(block,2)
                params=[p[0] for p in labels]
                if len(set(params))!=len(params):fail(block[2],'duplicate type parameter')
                for p in labels:
                    if p[0] in reserved|types|names:fail(p,'invalid type parameter')
                if end>=len(block) or block[end][0]!='(':fail(block[1],'expected generic function signature')
                templates[name]=(params,block[:2]+block[end:])
                block=[]
                continue
            queue=[]
            result=specialize(block,queue) if templates else block
            yield from queue
            yield from result
        else:
            start=1 if block[0][0]=='packed' else 0
            if len(block)>start+1 and block[start][0]=='struct':
                name=block[start+1][0]
                if name in templates:fail(block[start+1],'duplicate type or function')
                types.add(name)
            yield from block
        block=[]
