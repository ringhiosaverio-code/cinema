// INCHIOSTRO · the same sixteen pixels, eight and eight, for processors without AVX-512 (AVX2 + FMA). Same names, same results
#pragma once
#include <immintrin.h>
#include <cstdint>
struct w512 { __m256 a, b; }; struct w512i { __m256i a, b; };
#define W1(n, f) static inline w512 n(w512 x) { return {f(x.a), f(x.b)}; }
#define W2(n, f) static inline w512 n(w512 x, w512 y) { return {f(x.a, y.a), f(x.b, y.b)}; }
#define WI(n, f) static inline w512i n(w512i x, w512i y) { return {f(x.a, y.a), f(x.b, y.b)}; }
W2(w_add_ps, _mm256_add_ps) W2(w_sub_ps, _mm256_sub_ps) W2(w_mul_ps, _mm256_mul_ps) W2(w_div_ps, _mm256_div_ps) W2(w_xor_ps, _mm256_xor_ps) W2(w_min_ps, _mm256_min_ps) W2(w_max_ps, _mm256_max_ps) W1(w_sqrt_ps, _mm256_sqrt_ps) W1(w_rsqrt14_ps, _mm256_rsqrt_ps)
WI(w_add_epi32, _mm256_add_epi32) WI(w_sub_epi32, _mm256_sub_epi32) WI(w_mullo_epi32, _mm256_mullo_epi32) WI(w_xor_si512, _mm256_xor_si256) WI(w_and_si512, _mm256_and_si256)
static inline w512 w_set1_ps(float x) { __m256 q = _mm256_set1_ps(x); return {q, q}; }
static inline w512i w_set1_epi32(int x) { __m256i q = _mm256_set1_epi32(x); return {q, q}; }
static inline w512 w_setzero_ps() { return w_set1_ps(0.f); }
static inline w512i w_setzero_si512() { return w_set1_epi32(0); }
static inline w512 w_setr_ps(float a, float b, float c, float d, float e, float f, float g, float h, float i, float j, float k, float l, float m, float n, float o, float p) { return {_mm256_setr_ps(a, b, c, d, e, f, g, h), _mm256_setr_ps(i, j, k, l, m, n, o, p)}; }
static inline w512i w_setr_epi32(int a, int b, int c, int d, int e, int f, int g, int h, int i, int j, int k, int l, int m, int n, int o, int p) { return {_mm256_setr_epi32(a, b, c, d, e, f, g, h), _mm256_setr_epi32(i, j, k, l, m, n, o, p)}; }
static inline w512 w_abs_ps(w512 x) { __m256 s = _mm256_set1_ps(-0.f); return {_mm256_andnot_ps(s, x.a), _mm256_andnot_ps(s, x.b)}; }
static inline w512 w_fmadd_ps(w512 x, w512 y, w512 z) { return {_mm256_fmadd_ps(x.a, y.a, z.a), _mm256_fmadd_ps(x.b, y.b, z.b)}; }
#define w_roundscale_ps(x, m) w_round_<(m)>(x)
template <int R> static inline w512 w_round_(w512 x) { return {_mm256_round_ps(x.a, R), _mm256_round_ps(x.b, R)}; }
#define w_cmp_ps_mask(x, y, c) w_cmp_<c>(x, y)
template <int C> static inline uint16_t w_cmp_(w512 x, w512 y) { return (uint16_t)(_mm256_movemask_ps(_mm256_cmp_ps(x.a, y.a, C)) | (_mm256_movemask_ps(_mm256_cmp_ps(x.b, y.b, C)) << 8)); }
static inline uint16_t w_mm(__m256i a, __m256i b) { return (uint16_t)(_mm256_movemask_ps(_mm256_castsi256_ps(a)) | (_mm256_movemask_ps(_mm256_castsi256_ps(b)) << 8)); }
static inline uint16_t w_cmpeq_epi32_mask(w512i x, w512i y) { return w_mm(_mm256_cmpeq_epi32(x.a, y.a), _mm256_cmpeq_epi32(x.b, y.b)); }
static inline uint16_t w_cmpneq_epi32_mask(w512i x, w512i y) { return (uint16_t)~w_cmpeq_epi32_mask(x, y); }
static inline uint16_t w_test_epi32_mask(w512i x, w512i y) { return w_cmpneq_epi32_mask(w_and_si512(x, y), w_setzero_si512()); }
static inline __m256i w_half(int m) { const __m256i b = _mm256_setr_epi32(1, 2, 4, 8, 16, 32, 64, 128); return _mm256_cmpeq_epi32(_mm256_and_si256(_mm256_set1_epi32(m), b), b); }
static inline w512 w_mask_blend_ps(uint16_t m, w512 x, w512 y) { return {_mm256_blendv_ps(x.a, y.a, _mm256_castsi256_ps(w_half(m & 255))), _mm256_blendv_ps(x.b, y.b, _mm256_castsi256_ps(w_half(m >> 8)))}; }
static inline w512i w_mask_blend_epi32(uint16_t m, w512i x, w512i y) { return {_mm256_blendv_epi8(x.a, y.a, w_half(m & 255)), _mm256_blendv_epi8(x.b, y.b, w_half(m >> 8))}; }
static inline w512 w_mask_max_ps(w512 s, uint16_t m, w512 x, w512 y) { return w_mask_blend_ps(m, s, w_max_ps(x, y)); }
static inline w512i w_srli_epi32(w512i x, int n) { __m128i c = _mm_cvtsi32_si128(n); return {_mm256_srl_epi32(x.a, c), _mm256_srl_epi32(x.b, c)}; }
static inline w512i w_cvttps_epi32(w512 x) { return {_mm256_cvttps_epi32(x.a), _mm256_cvttps_epi32(x.b)}; }
static inline w512 w_cvtepi32_ps(w512i x) { return {_mm256_cvtepi32_ps(x.a), _mm256_cvtepi32_ps(x.b)}; }
static inline w512 w_castsi512_ps(w512i x) { return {_mm256_castsi256_ps(x.a), _mm256_castsi256_ps(x.b)}; }
static inline w512i w_castps_si512(w512 x) { return {_mm256_castps_si256(x.a), _mm256_castps_si256(x.b)}; }
static inline w512 w_loadu_ps(const float* p) { return {_mm256_loadu_ps(p), _mm256_loadu_ps(p + 8)}; }
static inline void w_storeu_ps(float* p, w512 x) { _mm256_storeu_ps(p, x.a); _mm256_storeu_ps(p + 8, x.b); }
static inline w512i w_loadu_si512(const void* q) { const __m256i* p = (const __m256i*)q; return {_mm256_loadu_si256(p), _mm256_loadu_si256(p + 1)}; }
static inline void w_storeu_si512(void* q, w512i x) { __m256i* p = (__m256i*)q; _mm256_storeu_si256(p, x.a); _mm256_storeu_si256(p + 1, x.b); }
static inline w512 w_maskz_loadu_ps(uint16_t m, const float* p) { return {_mm256_maskload_ps(p, w_half(m & 255)), _mm256_maskload_ps(p + 8, w_half(m >> 8))}; }
static inline w512 w_mask_loadu_ps(w512 s, uint16_t m, const float* p) { return w_mask_blend_ps(m, s, w_maskz_loadu_ps(m, p)); }
static inline void w_mask_storeu_ps(float* p, uint16_t m, w512 x) { _mm256_maskstore_ps(p, w_half(m & 255), x.a); _mm256_maskstore_ps(p + 8, w_half(m >> 8), x.b); }
static inline void w_mask_storeu_epi32(int* p, uint16_t m, w512i x) { _mm256_maskstore_epi32(p, w_half(m & 255), x.a); _mm256_maskstore_epi32(p + 8, w_half(m >> 8), x.b); }
#define w_i32gather_ps(i, p, s) w_gat(i, p)
#define w_i32gather_epi32(i, p, s) w_gati(i, p)
#define w_mask_i32gather_ps(z, m, i, p, s) w_gatm(z, m, i, p)
#define w_mask_i32gather_epi32(z, m, i, p, s) w_gatmi(z, m, i, p)
static inline w512 w_gat(w512i i, const float* p) { return {_mm256_i32gather_ps(p, i.a, 4), _mm256_i32gather_ps(p, i.b, 4)}; }
static inline w512i w_gati(w512i i, const int* p) { return {_mm256_i32gather_epi32(p, i.a, 4), _mm256_i32gather_epi32(p, i.b, 4)}; }
static inline w512 w_gatm(w512 z, uint16_t m, w512i i, const float* p) { return {_mm256_mask_i32gather_ps(z.a, p, i.a, _mm256_castsi256_ps(w_half(m & 255)), 4), _mm256_mask_i32gather_ps(z.b, p, i.b, _mm256_castsi256_ps(w_half(m >> 8)), 4)}; }
static inline w512i w_gatmi(w512i z, uint16_t m, w512i i, const int* p) { return {_mm256_mask_i32gather_epi32(z.a, p, i.a, w_half(m & 255), 4), _mm256_mask_i32gather_epi32(z.b, p, i.b, w_half(m >> 8), 4)}; }
static inline float w_red(w512 x, bool mx) { alignas(32) float q[16]; w_storeu_ps(q, x); float r = q[0]; for (int i = 1; i < 16; i++) r = mx ? (q[i] > r ? q[i] : r) : (q[i] < r ? q[i] : r); return r; }
static inline float w_reduce_max_ps(w512 x) { return w_red(x, true); }
static inline float w_reduce_min_ps(w512 x) { return w_red(x, false); }
/** a * 2^b, b whole */
static inline w512 w_scalef_ps(w512 x, w512 e) { auto h = [](__m256 x, __m256 e) { return _mm256_mul_ps(x, _mm256_castsi256_ps(_mm256_slli_epi32(_mm256_add_epi32(_mm256_cvttps_epi32(e), _mm256_set1_epi32(127)), 23))); }; return {h(x.a, e.a), h(x.b, e.b)}; }
static inline w512 w_getexp_ps(w512 x) { auto h = [](__m256 x) { return _mm256_cvtepi32_ps(_mm256_sub_epi32(_mm256_and_si256(_mm256_srli_epi32(_mm256_castps_si256(x), 23), _mm256_set1_epi32(255)), _mm256_set1_epi32(127))); }; return {h(x.a), h(x.b)}; }
#define w_getmant_ps(x, n, s) w_mant(x)
static inline w512 w_mant(w512 x) { auto h = [](__m256 x) { return _mm256_castsi256_ps(_mm256_or_si256(_mm256_and_si256(_mm256_castps_si256(x), _mm256_set1_epi32(0x7FFFFF)), _mm256_set1_epi32(0x3F800000))); }; return {h(x.a), h(x.b)}; }
#define __m512 w512
#define __m512i w512i
#define __mmask16 uint16_t
#define _mm512_abs_ps w_abs_ps
#define _mm512_add_epi32 w_add_epi32
#define _mm512_add_ps w_add_ps
#define _mm512_and_si512 w_and_si512
#define _mm512_castps_si512 w_castps_si512
#define _mm512_castsi512_ps w_castsi512_ps
#define _mm512_cmp_ps_mask w_cmp_ps_mask
#define _mm512_cmpeq_epi32_mask w_cmpeq_epi32_mask
#define _mm512_cmpneq_epi32_mask w_cmpneq_epi32_mask
#define _mm512_cvtepi32_ps w_cvtepi32_ps
#define _mm512_cvttps_epi32 w_cvttps_epi32
#define _mm512_div_ps w_div_ps
#define _mm512_fmadd_ps w_fmadd_ps
#define _mm512_getexp_ps w_getexp_ps
#define _mm512_getmant_ps w_getmant_ps
#define _mm512_i32gather_epi32 w_i32gather_epi32
#define _mm512_i32gather_ps w_i32gather_ps
#define _mm512_loadu_ps w_loadu_ps
#define _mm512_loadu_si512 w_loadu_si512
#define _mm512_mask_blend_epi32 w_mask_blend_epi32
#define _mm512_mask_blend_ps w_mask_blend_ps
#define _mm512_mask_i32gather_epi32 w_mask_i32gather_epi32
#define _mm512_mask_i32gather_ps w_mask_i32gather_ps
#define _mm512_mask_loadu_ps w_mask_loadu_ps
#define _mm512_mask_max_ps w_mask_max_ps
#define _mm512_mask_storeu_epi32 w_mask_storeu_epi32
#define _mm512_mask_storeu_ps w_mask_storeu_ps
#define _mm512_maskz_loadu_ps w_maskz_loadu_ps
#define _mm512_max_ps w_max_ps
#define _mm512_min_ps w_min_ps
#define _mm512_mul_ps w_mul_ps
#define _mm512_mullo_epi32 w_mullo_epi32
#define _mm512_reduce_max_ps w_reduce_max_ps
#define _mm512_reduce_min_ps w_reduce_min_ps
#define _mm512_roundscale_ps w_roundscale_ps
#define _mm512_rsqrt14_ps w_rsqrt14_ps
#define _mm512_scalef_ps w_scalef_ps
#define _mm512_set1_epi32 w_set1_epi32
#define _mm512_set1_ps w_set1_ps
#define _mm512_setr_epi32 w_setr_epi32
#define _mm512_setr_ps w_setr_ps
#define _mm512_setzero_ps w_setzero_ps
#define _mm512_setzero_si512 w_setzero_si512
#define _mm512_sqrt_ps w_sqrt_ps
#define _mm512_srli_epi32 w_srli_epi32
#define _mm512_storeu_ps w_storeu_ps
#define _mm512_storeu_si512 w_storeu_si512
#define _mm512_sub_epi32 w_sub_epi32
#define _mm512_sub_ps w_sub_ps
#define _mm512_test_epi32_mask w_test_epi32_mask
#define _mm512_xor_ps w_xor_ps
#define _mm512_xor_si512 w_xor_si512
