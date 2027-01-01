"""Narrow scalars. Explicit integer casts keep the low bits, including in strict mode."""
import math
import struct

C = {t:('u' if t[0]=='u' else '')+'int'+t[1:]+'_t'
     for t in ('u8','u16','u32','i8','i16','i32','i64')}
C['f32']='float'
NUM = set(C) | {'u64','f64'}
SHIFT = {'shl','shr','rotl','rotr'}


def size(fields):
    return sum(1 if t=='bool' else int(t[1:])//8 for t in fields.values())


def calc(x, op, checked, a, b=None):
    t=x.t
    if t.startswith('f'):
        if op=='/' and not b:x.fail('division by zero')
        v={'cast':lambda:a,'+':lambda:a+b,'-':lambda:a-b,'*':lambda:a*b,
           '/':lambda:a/b,'minus':lambda:-a}[op]()
        if t=='f32':
            try:v=struct.unpack('f',struct.pack('f',v))[0]
            except OverflowError:x.fail('nonfinite result')
        if not math.isfinite(v):x.fail('nonfinite result')
        return v
    bits=int(t[1:])
    mask=(1<<bits)-1
    signed=t[0]=='i'
    low=-(1<<(bits-1)) if signed else 0
    if op in SHIFT:
        if b>=bits:x.fail('shift out of range')
        if op=='shl':v=a<<b
        if op=='shr':v=a>>b
        if op=='rotl':v=(a<<b)|(a>>(bits-b))
        if op=='rotr':v=(a>>b)|(a<<(bits-b))
    elif op in ('/','%'):
        if b==0:x.fail('division by zero')
        if signed and a==low and b==-1:x.fail('signed division overflow')
        q=abs(a)//abs(b)
        if (a<0)!=(b<0):q=-q
        v=q if op=='/' else a-q*b
    else:
        v={'cast':lambda:a,'+':lambda:a+b,'-':lambda:a-b,'*':lambda:a*b,
           '&':lambda:a&b,'|':lambda:a|b,'^':lambda:a^b,'minus':lambda:-a}[op]()
        if checked and op in ('+','-','*','minus') and not low<=v<=low+mask:
            x.fail('integer overflow')
    return ((v-low)&mask)+low


def emit(e,x,ctype):
    op,checked,*params=x.a
    a,*rest=[e.expr(p) for p in params]
    t=x.t
    c=ctype(t)
    b=rest[0] if rest else None
    if t.startswith('f'):
        if op=='/':e.write(f'if({b}==0)fail("division by zero");')
        rhs=a if op=='cast' else '-'+a if op=='minus' else f'{a} {op} {b}'
        out=e.local(t,rhs)
        e.write(f'if(!isfinite({out}))fail("nonfinite result");')
        return out
    if op=='cast':return e.local(t,f'({c}){a}')
    if op in SHIFT:
        bits=int(t[1:])
        e.write(f'if({b}>={bits})fail("shift out of range");')
        direction='<<' if op in ('shl','rotl') else '>>'
        rhs=f'((U){a} {direction} ({b}&{bits-1}))'
        if op.startswith('rot'):
            other='>>' if direction=='<<' else '<<'
            rhs+=f' | ((U){a} {other} (({bits}-{b})&{bits-1}))'
        return e.local(t,f'({c})({rhs})')
    if op in ('/','%'):
        e.write(f'if(!{b})fail("division by zero");')
        if t.startswith('i'):
            e.write(f'if({a}==INT{t[1:]}_MIN && {b}==-1)fail("signed division overflow");')
        return e.local(t,f'{a} {op} {b}')
    if op=='minus':a,b,op='0',a,'-'
    if checked and op in ('+','-','*'):
        out=e.local(t,'0')
        fn={'+':'add','-':'sub','*':'mul'}[op]
        e.write(f'if(__builtin_{fn}_overflow({a},{b},&{out}))fail("integer overflow");')
        return out
    return e.local(t,f'({c})((U){a} {op} (U){b})')
