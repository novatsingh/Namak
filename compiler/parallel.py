"""Worker validation and sequential reference semantics."""
import os
from tasks import nodes
from native_io import SCAN_OPS

U='u64'
SIG=dict(cpu_count=((),U),atomic_load=((U,),U),atomic_add=((U,U),U),atomic_swap=((U,U),U))
SAFE={'peek_bits','len','slice','span','textview','min','max','load16le','load24le','find_byte',
      'float','real64','bits64','sqrt64'} | set(SIG) | set(SCAN_OPS)


def validate(funcs, name, seen):
    if name in seen:return
    seen.add(name)
    for node in nodes(funcs[name][2]):
        if node.op=='call':
            fn=node.a[0]
            if fn in funcs:
                validate(funcs,fn,seen)
            elif fn not in SAFE and fn not in funcs.records:
                node.fail('worker cannot call '+fn)
        elif node.op not in ('lit','id','field','at','numeric','neg','!','let','var','set',
                             'if','while','for','return','+','-','*','/','%','&','|','^',
                             '==','!=','<=','>=','<','>','&&','||','checked_add',
                             'checked_mul','checked_sub'):
            node.fail('worker cannot use '+node.op)


def call(vm,name,args):
    if name=='cpu_count':
        n=len(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else os.cpu_count() or 1
        limit=os.getenv('NAMAK_THREADS','')
        if limit.isdecimal() and 0<int(limit)<n:n=int(limit)
        return min(n,64)
    i=args[0]
    if i>=64:raise ValueError('atomic slot out of range')
    old=vm.atomics[i]
    if name=='atomic_swap':vm.atomics[i]=args[1]
    if name=='atomic_add':vm.atomics[i]=(old+args[1])&((1<<64)-1)
    return old
