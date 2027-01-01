// Direct AVX2 control for byte scans. Use the same file mapping as main.cpp.
#include <bit>
#include <immintrin.h>
#define main reference_main
#include "main.cpp"
#undef main

static inline unsigned mask(__m256i bytes, char value) {
    return _mm256_movemask_epi8(_mm256_cmpeq_epi8(bytes, _mm256_set1_epi8(value)));
}

template<bool words, bool paired>
static void scan(const unsigned char* data, U size) {
    U lf = 0, other = 0, i = 0;
    unsigned gap = 1;
    for (; i + 32 <= size; i += 32) {
        auto block = _mm256_loadu_si256(reinterpret_cast<const __m256i*>(data + i));
        lf += std::popcount(mask(block, 10));
        if constexpr (paired) other += std::popcount(mask(block, 44));
        if constexpr (words) {
            // Unsigned (byte - 9) <= 4 matches bytes 9 through 13 inclusive.
            auto delta = _mm256_sub_epi8(block, _mm256_set1_epi8(9));
            unsigned ws = mask(_mm256_subs_epu8(delta, _mm256_set1_epi8(4)), 0) | mask(block, 32);
            other += std::popcount(~ws & ((ws << 1) | gap));
            gap = ws >> 31;
        }
    }
    for (; i < size; ++i) {
        const auto ch = data[i];
        lf += ch == 10;
        if constexpr (paired) other += ch == 44;
        if constexpr (words) {
            bool ws = (ch >= 9 && ch <= 13) || ch == 32;
            other += !ws && gap;
            gap = ws;
        }
    }
    if constexpr (words) std::printf("%lu %lu %lu\n", lf, other, size);
    else if constexpr (paired) std::printf("%lu %lu\n", other, lf);
    else std::printf("%lu\n", lf);
}

int main(int argc, char** argv) {
    if (argc != 3) return 1;
    std::string_view task(argv[1]);
    if (task == "primes") return reference_main(argc, argv);
    int fd = open(argv[2], O_RDONLY);
    struct stat st{};
    if (fd < 0 || fstat(fd, &st) || st.st_size <= 0) return 1;
    auto n = static_cast<U>(st.st_size);
    auto data = static_cast<unsigned char*>(mmap(nullptr, n, PROT_READ, MAP_PRIVATE, fd, 0));
    if (data == MAP_FAILED) return 1;
    if (task == "lines") scan<false, false>(data, n);
    else if (task == "words") scan<true, false>(data, n);
    else if (task == "delimiters") scan<false, true>(data, n);
    else return 1;
    return munmap(data, n) || close(fd);
}
