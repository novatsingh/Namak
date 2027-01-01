#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fcntl.h>
#include <string_view>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

using U = std::uint64_t;

static bool prime(U n) {
    for (U d = 2; d <= n / d; ++d)
        if (n % d == 0) return false;
    return n >= 2;
}

int main(int argc, char** argv) {
    if (argc != 3) return 1;
    const std::string_view task(argv[1]);
    if (task == "primes") {
        const U end = std::strtoull(argv[2], nullptr, 10);
        U total = 0;
        for (U i = 0; i < end; ++i) total += prime(i);
        std::printf("%lu\n", total);
        return 0;
    }
    const int fd = open(argv[2], O_RDONLY);
    struct stat st{};
    if (fd < 0 || fstat(fd, &st) || st.st_size <= 0) return 1;
    const auto n = static_cast<U>(st.st_size);
    auto data = static_cast<unsigned char*>(mmap(nullptr, n, PROT_READ, MAP_PRIVATE, fd, 0));
    if (data == MAP_FAILED) return 1;
    if (task == "delimiters") {
        U commas = 0, lines = 0;
        for (U i = 0; i < n; ++i) {
            commas += (data[i] == ',');
            lines += (data[i] == '\n');
        }
        std::printf("%lu %lu\n", commas, lines);
    } else if (task == "lines") {
        std::printf("%ld\n", std::count(data, data + n, '\n'));
    } else {
        U lines = 0, words = 0;
        bool gap = true;
        for (U i = 0; i < n; ++i) {
            const auto c = data[i];
            lines += (c == 10);
            const bool ws = (c >= 9 && c <= 13) || c == 32;
            words += (!ws && gap);
            gap = ws;
        }
        std::printf("%lu %lu %lu\n", lines, words, n);
    }
    return munmap(data, n) || close(fd);
}
