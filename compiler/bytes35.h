/* Byte spans never require alignment, padding or out-of-range speculative loads. */
#if !defined(NAMAK_SCALAR_BYTES) && defined(__SSE2__)
#include <immintrin.h>
#define NAMAK_SSE2_BYTES 1
#endif
static inline const unsigned char *n35_span(D d,U start,U count){
    if(start>d.n || count>d.n-start)fail("invalid byte span");
    return count?d.p+start:(const unsigned char*)"";
}
static inline U fn_load32le(D d,U start){
    const unsigned char *p=n35_span(d,start,4);
    uint32_t x; memcpy(&x,p,4);
#if defined(__BYTE_ORDER__) && __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
    x=__builtin_bswap32(x);
#endif
    return x;
}
static inline U fn_load64le(D d,U start){
    const unsigned char *p=n35_span(d,start,8);
    U x; memcpy(&x,p,8);
#if defined(__BYTE_ORDER__) && __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
    x=__builtin_bswap64(x);
#endif
    return x;
}
static inline U fn_trailing_zeros(U v){return v?(U)__builtin_ctzll(v):64;}
static inline U fn_popcount64(U v){return __builtin_popcountll(v);}
static inline U fn_byte_mask(D data,U start,U value){
    if(start>data.n || value>255)fail("invalid byte mask");
    U n=least(64,data.n-start),i=0,result=0;
    const unsigned char *p=n35_span(data,start,n);
#ifdef NAMAK_SSE2_BYTES
#if defined(__AVX512BW__)
    if(n==64)return _mm512_cmpeq_epi8_mask(_mm512_loadu_si512(p),_mm512_set1_epi8((char)value));
#endif
#if defined(__AVX2__)
    for(;i+32<=n;i+=32){
        __m256i a=_mm256_loadu_si256((const __m256i*)(p+i));
        uint32_t m=(uint32_t)_mm256_movemask_epi8(_mm256_cmpeq_epi8(a,_mm256_set1_epi8((char)value)));
        result|=(U)m<<i;
    }
#endif
    for(;i+16<=n;i+=16){
        __m128i a=_mm_loadu_si128((const __m128i*)(p+i));
        result|=(U)_mm_movemask_epi8(_mm_cmpeq_epi8(a,_mm_set1_epi8((char)value)))<<i;
    }
#endif
    for(;i<n;i++)result|=(U)(p[i]==value)<<i;
    return result;
}
static inline U fn_prefix_len(D a,U start,D b,U other,U n){
    const unsigned char *x=n35_span(a,start,n),*y=n35_span(b,other,n);
    U i=0;
#ifdef NAMAK_SSE2_BYTES
#if defined(__AVX2__)
    for(;i+32<=n;i+=32){
        __m256i u=_mm256_loadu_si256((const __m256i*)(x+i));
        __m256i v=_mm256_loadu_si256((const __m256i*)(y+i));
        uint32_t diff=~(uint32_t)_mm256_movemask_epi8(_mm256_cmpeq_epi8(u,v));
        if(diff)return i+__builtin_ctz(diff);
    }
#endif
    for(;i+16<=n;i+=16){
        __m128i u=_mm_loadu_si128((const __m128i*)(x+i));
        __m128i v=_mm_loadu_si128((const __m128i*)(y+i));
        unsigned diff=0xffffu^(unsigned)_mm_movemask_epi8(_mm_cmpeq_epi8(u,v));
        if(diff)return i+__builtin_ctz(diff);
    }
#endif
    for(;i+8<=n;i+=8){
        U u,v;memcpy(&u,x+i,8);memcpy(&v,y+i,8);
        if(u!=v){
#if defined(__BYTE_ORDER__) && __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
            return i+__builtin_clzll(u^v)/8;
#else
            return i+__builtin_ctzll(u^v)/8;
#endif
        }
    }
    while(i<n && x[i]==y[i])i++;
    return i;
}
