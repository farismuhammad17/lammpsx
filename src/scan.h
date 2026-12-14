#ifndef SCAN_H
#define SCAN_H

#include <stdint.h>
#include <string.h>

/*
Two row scanners that must agree byte for byte. The scalar one walks a byte at a time.
The SIMD one turns 64 bytes into separator and newline bitmasks and reads tokens off the
bits; GCC vector extensions give NEON on arm64 and SSE2 on x86-64, so no run-time CPU check.
Both give only where tokens start; the parsers find where they end.
*/

#if defined(__GNUC__) && __BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__
    #define LX_HAVE_SIMD    1
#else
    #define LX_HAVE_SIMD    0
#endif

#define BLOCK           64
#define SCAN_SLACK      8   // Slots past cap the SIMD scanner may write

static inline const char* line_end(const char* p, const char* end) {
    const char* newline = memchr(p, '\n', (size_t) (end - p));
    return newline ? newline : end;
}

static inline int is_ws(char c) {
    return c == ' ' || c == '\t' || c == '\r';
}

static const char* next_token(const char* p, const char* eol, const char** token_end) {
    while (p < eol && is_ws(*p)) p++;
    if (p >= eol) return NULL;

    const char* q = p;
    while (q < eol && !is_ws(*q)) q++;

    *token_end = q;
    return p;
}

/* Walks a frame's atom rows one at a time */
typedef struct {
    const char* p;          // Scalar: next row. SIMD: next block
    const char* end;
    int         simd;

    const char* block;
    uint64_t    starts;     // Not yet handed out
    uint64_t    newlines;   // Rows not yet ended
    int         after_sep;  // Byte before the next block is a separator
    int         padded;     // Last, newline-padded block read
} scanner_t;

/* Returns the row's token count, which can be more than cap */
static int scan_row_scalar(scanner_t* sc, const char** starts, int cap) {
    const char* eol = line_end(sc->p, sc->end);
    const char* token = sc->p;
    const char* token_end;
    int count = 0;

    while ((token = next_token(token, eol, &token_end))) {
        if (count < cap) starts[count] = token;
        count++;
        token = token_end;
    }

    sc->p = eol + 1;
    return count;
}

static inline void classify_scalar(const char* p, uint64_t* sep, uint64_t* newline) {
    uint64_t s = 0, n = 0;
    for (int k = 0; k < BLOCK; k++) {
        uint64_t bit = 1ULL << k;
        if (p[k] == '\n') n |= bit;
        if (p[k] == '\n' || is_ws(p[k])) s |= bit;
    }
    *sep     = s;
    *newline = n;
}

#if LX_HAVE_SIMD

typedef uint8_t v16u_t __attribute__((vector_size(16)));
typedef int8_t  v16s_t __attribute__((vector_size(16)));

/* High bit of every byte, gathered by one multiply per half */
static inline uint64_t movemask(v16s_t m) {
    uint64_t lo, hi;
    memcpy(&lo, &m, 8);
    memcpy(&hi, (const char*) &m + 8, 8);

    lo = ((lo & 0x8080808080808080ULL) * 0x0002040810204081ULL) >> 56;
    hi = ((hi & 0x8080808080808080ULL) * 0x0002040810204081ULL) >> 56;
    return lo | (hi << 8);
}

static inline void classify(const char* p, uint64_t* sep, uint64_t* newline) {
    uint64_t s = 0, n = 0;
    for (int k = 0; k < BLOCK / 16; k++) {
        v16u_t x;
        memcpy(&x, p + 16 * k, 16);

        v16s_t is_newline = (v16s_t) (x == '\n');
        v16s_t is_space   = (v16s_t) ((x == ' ') | (x == '\t') | (x == '\r'));

        n |= movemask(is_newline) << (16 * k);
        s |= movemask(is_newline | is_space) << (16 * k);
    }
    *sep     = s;
    *newline = n;
}

#else

#define classify classify_scalar

#endif

/* Next block's bits; the last block is copied and padded with newlines */
static int next_block(scanner_t* sc) {
    if (sc->padded) return 0;

    uint64_t sep, newline;
    if (sc->end - sc->p >= BLOCK) {
        classify(sc->p, &sep, &newline);
    } else {
        char tail[BLOCK];
        size_t n = (size_t) (sc->end - sc->p);
        memset(tail, '\n', sizeof(tail));
        memcpy(tail, sc->p, n);
        classify(tail, &sep, &newline);
        sc->padded = 1;
    }

    uint64_t sep_before = (sep << 1) | (uint64_t) sc->after_sep;

    sc->block     = sc->p;
    sc->starts    = ~sep & sep_before;
    sc->newlines  = newline;
    sc->after_sep = (int) (sep >> 63);
    sc->p        += BLOCK;
    return 1;
}

/*
The starts in bits go to starts[count...], in order. With room, they go 8 at a time, with
no test per token, writing up to 7 slots past the last; starts holds cap + SCAN_SLACK.
*/
static inline int take_starts(const char* block, uint64_t bits, const char** starts, int count,
                              int cap) {
    int n = __builtin_popcountll(bits);

    if (__builtin_expect(count + n <= cap, 1)) {
        const char** out = starts + count;
        for (int i = 0; i < n; i += 8) {
            for (int j = 0; j < 8; j++) {
                // The top bit makes ctz defined once bits runs out; those slots are spare
                out[i + j] = block + __builtin_ctzll(bits | (1ULL << 63));
                bits &= bits - 1;
            }
        }
    } else {
        for (int t = count; bits; t++, bits &= bits - 1) {
            if (t < cap) starts[t] = block + __builtin_ctzll(bits);
        }
    }
    return count + n;
}

/* A row's starts go out a block at a time: those before its newline, or the whole block */
static int scan_row_simd(scanner_t* sc, const char** starts, int cap) {
    int count = 0;

    while (1) {
        const char* block = sc->block;
        uint64_t bits     = sc->starts;
        uint64_t newlines = sc->newlines;

        if (newlines) {
            uint64_t before = (newlines & (0 - newlines)) - 1;
            sc->starts   = bits & ~before;
            sc->newlines = newlines & (newlines - 1);
            return take_starts(block, bits & before, starts, count, cap);
        }

        sc->starts = 0;
        count = take_starts(block, bits, starts, count, cap);
        if (!next_block(sc)) return count;
    }
}

/* Skips n lines; found says how many there were */
static const char* skip_lines_scalar(const char* p, const char* end, int64_t n, int64_t* found) {
    int64_t k = 0;
    while (k < n && p < end) {
        const char* newline = memchr(p, '\n', (size_t) (end - p));
        if (!newline) break;
        p = newline + 1;
        k++;
    }
    *found = k;
    return p;
}

#if LX_HAVE_SIMD

static inline uint64_t newline_bits(const char* p) {
    uint64_t n = 0;
    for (int k = 0; k < BLOCK / 16; k++) {
        v16u_t x;
        memcpy(&x, p + 16 * k, 16);
        n |= movemask((v16s_t) (x == '\n')) << (16 * k);
    }
    return n;
}

/* Whole blocks counted by popcount; only the block with the n-th newline is searched */
static const char* skip_lines_simd(const char* p, const char* end, int64_t n, int64_t* found) {
    const char* after_last = p;
    int64_t k = 0;

    while (k < n && end - p >= BLOCK) {
        uint64_t bits = newline_bits(p);
        int64_t count = __builtin_popcountll(bits);

        if (k + count < n) {
            if (count) after_last = p + BLOCK - __builtin_clzll(bits);
            k += count;
            p += BLOCK;
            continue;
        }

        for (int64_t skip = n - k - 1; skip > 0; skip--) bits &= bits - 1;
        *found = n;
        return p + __builtin_ctzll(bits) + 1;
    }

    int64_t rest = 0;
    const char* q = (k < n) ? skip_lines_scalar(p, end, n - k, &rest) : p;
    *found = k + rest;
    return rest ? q : after_last;
}

#endif

static int simd_enabled = LX_HAVE_SIMD;

static void scanner_init(scanner_t* sc, const char* p, const char* end) {
    memset(sc, 0, sizeof(*sc));
    sc->p         = p;
    sc->end       = end;
    sc->simd      = simd_enabled;
    sc->after_sep = 1;
}

static inline const char* skip_lines(const char* p, const char* end, int64_t n, int64_t* found) {
#if LX_HAVE_SIMD
    if (simd_enabled) return skip_lines_simd(p, end, n, found);
#endif
    return skip_lines_scalar(p, end, n, found);
}

static inline int scan_row(scanner_t* sc, const char** starts, int cap) {
#if LX_HAVE_SIMD
    if (sc->simd) return scan_row_simd(sc, starts, cap);
#endif
    return scan_row_scalar(sc, starts, cap);
}

#endif
