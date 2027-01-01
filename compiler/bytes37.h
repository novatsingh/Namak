/* LSB-first lookahead. High bits beyond the input are defined as zero.
   The caller must validate its final consumed bit position separately. */
static inline U fn_peek_bits(D d,U offset,U width){
    if(width>24)fail("lookahead exceeds 24 bits");
    U at=offset>>3;
    if(at>=d.n || !width)return 0;
    U word;
    if(d.n-at>=4)word=fn_load32le(d,at);
    else{
        word=d.p[at];
        if(d.n-at>1)word|=(U)d.p[at+1]<<8;
        if(d.n-at>2)word|=(U)d.p[at+2]<<16;
    }
    return (word>>(offset&7))&((UINT64_C(1)<<width)-1);
}
static inline U fn_buf_copy(ByteBuf out,U dst,D src,U start,U n){
    const unsigned char *from=n35_span(src,start,n);
    if(dst>out.n || n>out.n-dst)fail("invalid copy destination");
    if(n)memmove(out.p+dst,from,n);
    return n;
}
/* Expand a previously written pattern. Unlike memmove, output produced by
   this call is itself input once we cross the length of the initial period. */
static inline U fn_buf_repeat(ByteBuf out,U pos,U distance,U n){
    if(!distance||distance>pos||pos>out.n||n>out.n-pos)fail("invalid repeat span");
    if(!n)return 0;
    unsigned char *dst=out.p+pos;
    if(distance==1){memset(dst,*(dst-1),n);return n;}
    if(n<=distance){
        memcpy(dst,dst-distance,n);
        return n;
    }
    memcpy(dst,dst-distance,distance);
    for(U done=distance;done<n;){
        U add=least(done,n-done);
        memcpy(dst+done,dst,add);
        done+=add;
    }
    return n;
}
